// Cenas de referência a 24 fps. A transformação de cada membro é resolvida em
// espaço de mundo e gravada no espaço local dos mesmos 54 ossos do jogo.
import { marcador } from '../marcador-e2.mjs';
import { Vector3, Quaternion, Matrix4, Euler } from 'three';
import { readFileSync } from 'node:fs';
import { expressoesE3 } from './expressoes.mjs';
const vec = (...x) => new Vector3(...x);
const rot = (x = 0, y = 0, z = 0) => new Quaternion().setFromEuler(new Euler(x, y, z, 'YXZ'));
const unit = (a, b) => new Quaternion().setFromUnitVectors(a.clone().normalize(), b.clone().normalize());
function basis(dir, pole) {
  const y = dir.clone().normalize(),
    z = vec().crossVectors(pole, y).normalize(),
    x = vec().crossVectors(y, z);
  return new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(x, y, z));
}
export function poses(doc) {
  const root = doc.getRoot(),
    joints = root.listSkins()[0].listJoints();
  const bones = Object.fromEntries(joints.map((o) => [o.getName().split(':').pop(), o]));
  const caneta = marcador(doc, bones.RightHand).setName('CanetaE3');
  caneta.getMesh().setName('Marcador E3');
  // No fecho o marcador está tampado dos dois lados. A segunda tampa
  // acompanha o eixo do marcador e só aparece no quadro 703.
  const casca = caneta
    .getMesh()
    .listPrimitives()
    .find((p) => p.getMaterial().getName() === 'Tampa');
  const tampa = doc
    .createNode('TampaFecho')
    .setMesh(doc.createMesh('TampaFecho').addPrimitive(casca.clone()))
    .setTranslation([0, 0.084, 0])
    .setRotation(rot(Math.PI).toArray())
    .setScale([0, 0, 0]);
  caneta.addChild(tampa);
  let tilt, gripAngle, localCaneta, rotCaneta, escala;
  const rest = Object.fromEntries(
    Object.entries(bones).map(([k, o]) => [
      k,
      {
        q: o.getRotation().slice(),
        v: o.getTranslation().slice(),
        world: new Quaternion().fromArray(o.getWorldRotation()),
      },
    ]),
  );
  const grip = JSON.parse(readFileSync('modelo/fight/montagem/luta.json')).movimentos.Guarda.ossos;
  const pos = (k) => vec(...bones[k].getWorldTranslation());
  const orient = (k, q) =>
    bones[k].setRotation(
      new Quaternion()
        .fromArray(bones[k].getParentNode().getWorldRotation())
        .invert()
        .multiply(q)
        .normalize()
        .toArray(),
    );
  const turn = (k, q) => orient(k, q.clone().multiply(rest[k].world));
  function aim(k, t, target) {
    const d = pos(k);
    const axis = vec(...rest[t].v).applyQuaternion(rest[k].world);
    turn(k, unit(axis, target.clone().sub(d)));
  }
  function ik(a, b, c, end, pole) {
    const p = pos(a),
      u = end.clone().sub(p),
      l = vec(...bones[b].getTranslation()).length(),
      m = vec(...bones[c].getTranslation()).length();
    const dist = Math.max(0.085, Math.min(l + m - 0.001, u.length()));
    u.normalize();
    const h = (dist * dist + l * l - m * m) / (2 * dist);
    const v = pole.clone().addScaledVector(u, -pole.dot(u)).normalize();
    const elbow = p.addScaledVector(u, h).addScaledVector(v, Math.sqrt(Math.max(0, l * l - h * h)));
    aim(a, b, elbow);
    aim(b, c, end);
  }
  let frameId;
  // Cotovelo observado no quadro. Usa o plano da câmera e mantém a profundidade do braço.
  const cotovelos = {
    181: { Right: [-1, 253, 207, 417, 144, 298, 0.036], Left: [-1, 253, 207, 417, 285, 275, 0.156] },
    199: { Right: [-1, 253, 207, 417, 144, 298, 0.036], Left: [-1, 253, 207, 417, 285, 275, 0.156] },
    315: { Right: [-79, 244, 232, 497, 353, 236, 0.063], Left: [-79, 244, 232, 497, 211, 282, -0.109] },
    589: { Left: [-34, 155, 235, 332, 310, 169, -0.099], Right: [-34, 155, 235, 332, 177, 131, 0.036] },
    703: { Right: [-12, 198, 242, 433, 192, 252, 0.039], Left: [-12, 198, 242, 433, 309, 252, -0.075] },
  };
  function arm(s, p) {
    const alvo = cotovelos[frameId][s];
    const [angle, scale, cx, cy, u, v, depth] = alvo;
    const arm = s + 'Arm',
      fore = s + 'ForeArm',
      hand = s + 'Hand',
      a = pos(arm);
    const forward = vec(Math.sin((angle * Math.PI) / 180), 0, Math.cos((angle * Math.PI) / 180));
    const right = vec(forward.z, 0, -forward.x);
    const b = right.multiplyScalar((u - cx) / scale).add(vec(0, (cy - v) / scale, 0));
    b.addScaledVector(forward, a.clone().lerp(p, 0.5).dot(forward) + depth);
    bones[fore].setTranslation([0, a.distanceTo(b), 0]);
    bones[hand].setTranslation([0, b.distanceTo(p), 0]);
    aim(arm, fore, b);
    if (frameId === 315 && s === 'Right') {
      const q = new Quaternion().fromArray(bones[arm].getRotation()).multiply(rot(0, -0.255, 0));
      bones[arm].setRotation(q.toArray());
    }
    if (frameId === 315 && s === 'Left') {
      const q = new Quaternion().fromArray(bones[arm].getRotation()).multiply(rot(0, -0.74, 0));
      bones[arm].setRotation(q.toArray());
    }
    // Acompanha o giro do úmero antes de dobrar o antebraço.
    const initial = vec(...rest[hand].v).applyQuaternion(
      new Quaternion().fromArray(bones[fore].getWorldRotation()),
    );
    orient(
      fore,
      unit(initial, p.clone().sub(b)).multiply(new Quaternion().fromArray(bones[fore].getWorldRotation())),
    );
  }
  function leg(s, p, pole, q) {
    ik(s + 'UpLeg', s + 'Leg', s + 'Foot', p, pole);
    turn(s + 'Foot', q);
  }
  function pen(center, shaft, wrist, dist = 0, size = 1, flip = false) {
    const off = vec(-0.043, 0.089, 0.013);
    const local = vec(0.172, -tilt, -1);
    const q = basis(shaft, wrist).multiply(basis(local, off).invert());
    const roll = (gripAngle * (flip ? -1 : 1) * Math.PI) / 180;
    q.premultiply(new Quaternion().setFromAxisAngle(shaft.clone().normalize(), roll));
    arm('Right', center.clone().sub(off.applyQuaternion(q)));
    orient('RightHand', q);
    const axis = shaft
      .clone()
      .normalize()
      .multiplyScalar(flip ? -1 : 1);
    localCaneta = off
      .applyQuaternion(q.clone().invert())
      .addScaledVector(axis.clone().applyQuaternion(q.clone().invert()), dist)
      .toArray();
    rotCaneta = q
      .clone()
      .invert()
      .multiply(unit(vec(0, 1, 0), axis))
      .toArray();
    const largura = frameId === 703 ? 0.925 : 0.886;
    escala = [largura, size, largura];
  }
  // Para cada falange, encontre o segmento que contorna a seção circular do marcador.
  function fechar(side, raio = 0.0436) {
    const sign = side === 'Right' ? 1 : -1;
    const hand = side + 'Hand',
      centro = vec(-0.043 * sign, 0.089, 0.013),
      eixo = vec(-0.172 * sign, side === 'Right' ? tilt : 0.289, 1).normalize();
    const global = new Quaternion().fromArray(bones[hand].getWorldRotation());
    const local = (k) => pos(k).sub(pos(hand)).applyQuaternion(global.clone().invert());
    function bend(k, dir) {
      const restQ = rest[hand].world.clone().invert().multiply(rest[k].world);
      const axis = vec(0, 1, 0).applyQuaternion(restQ);
      orient(k, global.clone().multiply(unit(axis, dir)).multiply(restQ));
    }
    for (const finger of ['Index', 'Middle', 'Ring', 'Pinky']) {
      const prefix = hand + finger;
      for (let j = 1; j <= 3; j++) {
        const joint = prefix + j;
        const base = local(joint).sub(centro);
        const radial = base.addScaledVector(eixo, -base.dot(eixo));
        const l = j === 3 ? 0.024 : vec(...rest[prefix + (j + 1)].v).length();
        const folga =
          frameId === 703 && side === 'Right'
            ? { Index: 0.012, Middle: 0.0035, Ring: -0.001, Pinky: -0.0025 }[finger]
            : 0;
        const d = radial.length(),
          r = raio + folga - (finger === 'Pinky' ? 0.004 : 0) - (j === 3 ? 0.002 : 0);
        const c = Math.min(1, Math.max(-1, (r * r - d * d - l * l) / (2 * l * d)));
        const flexion = radial.normalize().applyAxisAngle(eixo, sign * Math.acos(c));
        if (frameId === 703 && side === 'Right' && finger === 'Index')
          flexion.addScaledVector(eixo, j === 1 ? 0.156 : 0.058);
        bend(joint, flexion);
      }
    }
    const thumb = hand + 'Thumb';
    const fecharPolegar = side === 'Right' && frameId === 589;
    bend(thumb + 1, fecharPolegar ? vec(-0.65, 0.392, 0.66) : vec(-0.78 * sign, 0.24, 0.67));
    bend(thumb + 2, fecharPolegar ? vec(-0.729, 0.567, 0.15) : vec(-0.81 * sign, 0.44, 0.17));
    bend(thumb + 3, vec(-0.35 * sign, 0.88, -0.29));
  }
  function apoiar() {
    const q = new Quaternion().fromArray(bones.RightHand.getWorldRotation());
    const center = pos('RightHand').add(vec(...localCaneta).applyQuaternion(q));
    const axis = vec(0, 1, 0).applyQuaternion(new Quaternion().fromArray(rotCaneta)).applyQuaternion(q);

    const grip = center.addScaledVector(axis, 0.214);
    const shaft = axis.clone().negate();
    const off = vec(0.043, 0.089, 0.013);
    const hand = basis(shaft, vec(-0.66, -0.72, 0.42)).multiply(basis(vec(0.172, 0.289, 1), off).invert());
    const twist = -2;
    hand.premultiply(new Quaternion().setFromAxisAngle(shaft, Math.PI / 180));
    arm('Left', grip.sub(off.applyQuaternion(hand)));
    orient('LeftHand', hand);
    fechar('Left');
  }

  const make = (type, data) =>
    doc.createAccessor().setBuffer(root.listBuffers()[0]).setType(type).setArray(Float32Array.from(data));
  const time = make('SCALAR', [0, 1]);
  for (const [frame, expr] of [
    [181, 'susto'],
    [199, 'sorriso'],
    [315, 'esforco'],
    [589, 'ataque'],
    [703, 'repouso'],
  ]) {
    for (const [k, o] of Object.entries(bones)) {
      const finger = /Hand.+\d/.test(k);
      o.setTranslation(rest[k].v).setRotation(
        finger && grip[o.getName()]
          ? new Quaternion().fromArray(grip[o.getName()][0]).normalize().toArray()
          : rest[k].q,
      );
    }
    const torso = (hips, q, h, neck = rot()) => {
      bones.Hips.setTranslation(hips);
      turn('Spine', q);
      turn('Neck', neck);
      turn('Head', h);
    };
    tilt = frame === 703 ? -0.289 : 0.289;
    gripAngle = { 181: -2, 199: -2, 703: -67, 589: -34 }[frame] ?? 0;
    // Ajustes de encaixe em metros, convertidos ao referencial do osso pai.
    function offset(j, x, y, z) {
      const parent = new Quaternion().fromArray(bones[j].getParentNode().getWorldRotation());
      bones[j].setTranslation(
        vec(...rest[j].v)
          .add(vec(x, y, z).applyQuaternion(parent.invert()))
          .toArray(),
      );
    }
    frameId = frame;

    if (frame === 181 || frame === 199) {
      torso([0, 0.314, 0], rot(0.841, 0.047), rot(frame === 181 ? 0.041 : 0.08, 0.082, 0.024), rot(0.46));
      offset('RightArm', -0.02, -0.034, 0.016);
      offset('LeftArm', 0.004, -0.039, 0.017);
      aim('RightUpLeg', 'RightLeg', vec(-0.16, 0.061, 0.203));
      aim('RightLeg', 'RightFoot', vec(-0.179, 0.179, -0.114));
      turn('RightFoot', rot(2.439, -0.061, -0.155));
      leg('Left', vec(0.174, 0.078, 0.215), vec(0.064, 0.93, 0.06), rot(0, 0.18));
      pen(vec(-0.078, 0.362, 0.45), vec(-1, -0.48, 0.16), vec(0.888, -1, 0.627), 0.053, 0.965, true);
      arm('Left', vec(0.244, 0.499, 0.366));
      orient('LeftHand', basis(vec(-0.603, -0.72, 0.465), vec(-0.35, -0.13, -1)));
    } else if (frame === 703) {
      torso([0, 0.623, 0.016], rot(0.115, -0.051), rot(0.245, -0.074, -0.097));
      offset('RightArm', -0.009, -0.017, 0);
      offset('LeftArm', 0.014, -0.069, 0);
      leg('Right', vec(-0.134, 0.078, -0.021), vec(-0.18, 0, 1), rot(0, -0.103));
      leg('Left', vec(0.174, 0.078, 0.02), vec(0.233, 0, 1), rot(0, 0.409));
      pen(vec(-0.085, 0.975, 0.334), vec(1, -0.716, 0.315), vec(0.93, 0.91, 1.082), 0.117, 1.244, false);
    } else if (frame === 589) {
      turn('Hips', rot(0.31, 0.179, -0.411));
      torso([0, 0.755, 0], rot(0.221, -0.174, -0.354), rot(0.089, 0.043, -0.337), rot(0.146, 0, -0.152));
      offset('LeftArm', 0.008, -0.036, 0.021);
      offset('RightArm', -0.055, -0.057, 0.023);
      leg('Right', vec(0.041, 0.637, -0.435), vec(0.513, -0.358, 0.848), rot(1.18, -1.448, 0.48));
      leg('Left', vec(-0.078, 0.488, -0.118), vec(-0.611, -0.82, 0.722), rot(1.432, -0.071, 0.103));
      pen(vec(-0.619, 1.609, 0.071), vec(-0.928, -0.658, -0.062), vec(0.14, 1, 0.22), -0.008, 1.044);
      arm('Left', vec(0.613, 1.055, 0.273));
    } else {
      turn('Hips', rot(0.359, -0.014));
      torso([0, 0.477, -0.032], rot(0.504, 0.595), rot(-0.023, -0.518, -0.122), rot(0.18));
      offset('RightArm', -0.086, 0.029, -0.006);
      offset('LeftArm', 0.017, -0.033, 0.042);
      bones.LeftLeg.setTranslation(
        vec(...rest.LeftLeg.v)
          .multiplyScalar(1.198)
          .toArray(),
      );
      bones.RightLeg.setTranslation(
        vec(...rest.RightLeg.v)
          .multiplyScalar(1.17)
          .toArray(),
      );
      leg('Right', vec(-0.124, 0.134, -0.477), vec(-0.3, 0, 1), rot(0.309, -0.19));
      leg('Left', vec(0.108, 0.078, 0.189), vec(0.169, 0.41, 1), rot(0, 0.554));
      pen(vec(-0.267, 1.391, 0.794), vec(-0.04, -0.788, 0.625), vec(-0.21, 0.66, 0.83), 0.001, 1.201, true);
      arm('Left', vec(0.193, 0.797, -0.232));
      orient(
        'LeftHand',
        rot(0, 0, 0.79).multiply(
          basis(vec(-0.824, -0.561, 0.355), vec(0.7, -0.48, -0.53)).multiply(rot(0, -3.24, 0)),
        ),
      );
    }
    if (frame === 199 || frame === 181) {
      for (const [k, o] of Object.entries(bones)) {
        if (!/^LeftHand(Index|Middle|Ring|Pinky)[123]$/.test(k)) continue;
        const bend = k.endsWith('1') ? 0.55 : k.endsWith('2') ? 0.52 : 0.5;
        o.setRotation(new Quaternion().slerp(new Quaternion().fromArray(o.getRotation()), bend).toArray());
      }
    }
    if (frame === 589 || frame === 315) {
      for (const [k, o] of Object.entries(bones)) {
        if (!/^LeftHand(Index|Middle|Ring|Pinky)[123]$/.test(k)) continue;
        const q = new Quaternion().fromArray(o.getRotation());
        o.setRotation(
          new Quaternion()
            .slerp(
              q,
              frame === 315
                ? k.endsWith('3')
                  ? 1.48
                  : k.endsWith('2')
                    ? 1.57
                    : 1.51 + (k.includes('Index') ? -0.212 : k.includes('Pinky') ? 0.156 : 0)
                : k.endsWith('3')
                  ? 1.49
                  : 1.32,
            )
            .toArray(),
        );
      }
      if (frame === 589)
        orient('LeftHand', basis(vec(0.898, 0.921, 0.288), vec(-0.17, 0.82, -0.6)).multiply(rot(0, -0.544, 0)));
    }
    fechar('Right');
    if (frame === 703) apoiar();
    // Distribui a torção ao redor do eixo do antebraço. A mão mantém
    // a posição e a orientação globais determinadas pela caneta.
    for (const side of ['Right', 'Left']) {
      const hand = bones[side + 'Hand'],
        fore = bones[side + 'ForeArm'];
      const local = new Quaternion().fromArray(hand.getRotation());
      const axis = vec(...hand.getTranslation()).normalize();
      const angle = 2 * Math.atan2(vec(local.x, local.y, local.z).dot(axis), local.w);
      const roll = new Quaternion().setFromAxisAngle(
        axis,
        (frame === 589
          ? side === 'Right'
            ? 0.274
            : 0.31
          : side === 'Left' && frame < 200
            ? 0.31
            : frame === 315
              ? side === 'Left'
                ? 0.286
                : 0.279
              : 0.58) * Math.atan2(Math.sin(angle), Math.cos(angle)),
      );
      fore.setRotation(new Quaternion().fromArray(fore.getRotation()).multiply(roll).toArray());
      hand.setRotation(roll.invert().multiply(local).toArray());
    }
    const shift =
      frame === 181 || frame === 199
        ? vec(0.005, -0.127, 0.048)
        : frame === 589
          ? vec(-0.135, -0.091, -0.155)
          : frame === 703
            ? vec(0.038, -0.049, 0.019)
            : vec(0.103, -0.011, 0.009);
    bones.Head.setTranslation(
      vec(...rest.Head.v)
        .add(
          shift.applyQuaternion(
            new Quaternion().fromArray(bones.Head.getParentNode().getWorldRotation()).invert(),
          ),
        )
        .toArray(),
    );
    const look =
      frame === 589 ? 0.123 : frame === 703 ? 0.436 : frame === 199 ? -0.134 : frame === 181 ? -0.115 : 0.155;
    for (const eye of ['RightEye', 'LeftEye'])
      bones[eye].setRotation(
        rot(look, frame === 589 ? 0.401 : frame === 703 ? -0.068 : frame === 315 ? 0.409 : 0.02)
          .multiply(new Quaternion().fromArray(rest[eye].q))
          .toArray(),
      );
    const clip = doc.createAnimation('Video' + frame);
    function key(node, path, type, v) {
      const sm = doc
        .createAnimationSampler()
        .setInput(time)
        .setOutput(make(type, [...v, ...v]));
      clip
        .addSampler(sm)
        .addChannel(doc.createAnimationChannel().setTargetNode(node).setTargetPath(path).setSampler(sm));
    }
    for (const n of [
      'Head',
      'LeftArm',
      'LeftLeg',
      'RightLeg',
      'LeftHand',
      'LeftForeArm',
      'RightShoulder',
      'RightArm',
      'RightForeArm',
      'RightHand',
    ])
      key(bones[n], 'translation', 'VEC3', bones[n].getTranslation());
    key(caneta, 'translation', 'VEC3', localCaneta);
    key(caneta, 'rotation', 'VEC4', rotCaneta);
    key(caneta, 'scale', 'VEC3', escala);
    key(tampa, 'scale', 'VEC3', frame === 703 ? [1.09, 1.741, 1.09] : [0, 0, 0]);
    for (const j of joints) key(j, 'rotation', 'VEC4', j.getRotation());
    key(bones.Hips, 'translation', 'VEC3', bones.Hips.getTranslation());
    for (const o of root.listNodes()) {
      const names = o.getMesh()?.getExtras().targetNames;
      if (names?.length)
        key(
          o,
          'weights',
          'SCALAR',
          names.map((n) => expressoesE3[expr][n.replace(/(Left|Right)$/, '')] ?? 0),
        );
    }
  }
  for (const [k, o] of Object.entries(bones)) o.setTranslation(rest[k].v).setRotation(rest[k].q);
}
