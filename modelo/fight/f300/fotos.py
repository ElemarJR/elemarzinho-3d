"""Fotografa a F300 no navegador e grava as imagens do site.

python3 fotos.py            (na pasta modelo/fight/f300, com Playwright e Pillow)
"""

import base64
import functools
import http.server
import io
import threading
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[3]
SAIDA = RAIZ / "assets/versoes/f300"


class Camera:
    def __init__(s):
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(RAIZ))
        h.log_message = lambda *a: None
        http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
        s.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
        threading.Thread(target=s.srv.serve_forever, daemon=True).start()
        s.pw = sync_playwright().start()
        s.nav = s.pw.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        s.pag = s.nav.new_page()
        s.pag.goto(f"http://127.0.0.1:{s.srv.server_port}/modelo/fight/f300/fotos.html")
        s.pag.wait_for_function("window.pronto", timeout=180000)

    def foto(s, w, h=None, escala=2, **o):
        h = h or w
        u = s.pag.evaluate("o => foto(o)", dict(w=w * escala, h=h * escala, **o))
        return Image.open(io.BytesIO(base64.b64decode(u.split(",")[1]))).convert("RGBA").resize((w, h), Image.LANCZOS)

    def fim(s):
        s.nav.close()
        s.pw.stop()
        s.srv.shutdown()


if __name__ == "__main__":
    SAIDA.mkdir(parents=True, exist_ok=True)
    c = Camera()
    for n, nome in {181: "susto", 199: "sorriso", 315: "impacto", 589: "mergulho", 703: "fecho"}.items():
        c.foto(1440, pose=n).save(SAIDA / f"{nome}.webp", quality=90)
        c.foto(896, pose=n, rosto=True).save(SAIDA / f"rosto-{nome}.webp", quality=90)
    c.foto(1380, mov="Guarda", g=-18, cy=0.937, meia=1.006).save(SAIDA / "capa.webp", quality=90)
    c.foto(768, cy=0.965, meia=1.06).save(SAIDA / "frente.webp", quality=90)
    c.foto(760, rosto=True, g=-16, cy=-0.045, meia=0.49).save(SAIDA / "rosto.webp", quality=90)
    c.foto(512, rosto=True, cy=-0.02, meia=0.41).save(SAIDA / "icone-base.png")
    for a, g in (("0", 0), ("35", 32.3), ("90", 90)):
        c.foto(960, rosto=True, g=g, cy=-0.02, meia=0.47).save(SAIDA / f"comparar-{a}.png")
    c.foto(1680, 1900, escala=1, mov="Guarda", g=52, expr="esforco", cy=1.1286, meia=0.8414).save(SAIDA / "duelo-base.png")
    c.fim()
