"""Fotografa a F300 no navegador e grava as imagens do site.

python3 fotos.py            (na pasta modelo/fight/f300, com Playwright e Pillow)
"""

import base64
import functools
import http.server
import io
import threading
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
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
    # ícone: o rosto sobre o azul da marca, com cantos redondos
    topo, base = np.array([39, 93, 255]), np.array([4, 20, 86])
    t = np.linspace(0, 1, 512)[:, None, None]
    im = Image.fromarray(np.broadcast_to(topo * (1 - t) + base * t, (512, 512, 3)).astype("uint8")).convert("RGBA")
    im.alpha_composite(c.foto(512, rosto=True, cy=-0.02, meia=0.41))
    m = Image.new("L", (1024, 1024))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 1023, 1023), 240, 255)
    im.putalpha(m.resize((512, 512), Image.LANCZOS))
    im.resize((256, 256), Image.LANCZOS).save(SAIDA / "icone.png")
    # páginas de comparação
    fundo = lambda f: (lambda b: (b.alpha_composite(f), b.convert("RGB"))[1])(Image.new("RGBA", f.size, (236, 239, 250, 255)))
    for a, g in (("0", 0), ("35", 32.3), ("90", 90)):
        fundo(c.foto(960, rosto=True, g=g, cy=-0.02, meia=0.47)).save(RAIZ / f"comparar/f300-{a}.png")
    W = Image.new("RGB", (1600, 1200))
    for k in range(12):
        W.paste(fundo(c.foto(400, rosto=True, g=30 * k, cy=-0.02, meia=0.41)), (k % 4 * 400, k // 4 * 400))
    W.save(RAIZ / "comparar/giro300.webp", quality=88)
    W = Image.new("RGB", (1560, 1040))
    for k, e in enumerate(("neutra", "sorriso", "susto", "esforco", "fala", "piscar")):
        W.paste(fundo(c.foto(520, rosto=True, expr=e, cy=-0.02, meia=0.41)), (k % 3 * 520, k // 3 * 520))
    W.save(RAIZ / "comparar/expressoes300.webp", quality=88)
    c.fim()
