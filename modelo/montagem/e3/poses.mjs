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
  function arm(s, p, pole) {
    ik(s + 'Arm', s + 'ForeArm', s + 'Hand', p, pole);
  }
  function leg(s, p, pole, q) {
    ik(s + 'UpLeg', s + 'Leg', s + 'Foot', p, pole);
    turn(s + 'Foot', q);
  }
  function pen(center, shaft, wrist, pole, dist = 0, size = 1, flip = false) {
    const off = vec(-0.043, 0.089, 0.013);
    const local = vec(0.172, -tilt, -1);
    const q = basis(shaft, wrist).multiply(basis(local, off).invert());
    const roll = (gripAngle * (flip ? -1 : 1) * Math.PI) / 180;
    q.premultiply(new Quaternion().setFromAxisAngle(shaft.clone().normalize(), roll));
    arm('Right', center.clone().sub(off.applyQuaternion(q)), pole);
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
    escala = [0.852, size, 0.852];
  }
  // Para cada falange, encontre o segmento que contorna a seção circular do marcador.
  function fechar(side, raio = 0.0445) {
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
        const d = radial.length(),
          r = raio - (finger === 'Pinky' ? 0.004 : 0) - (j === 3 ? 0.002 : 0);
        const c = Math.min(1, Math.max(-1, (r * r - d * d - l * l) / (2 * l * d)));
        bend(joint, radial.normalize().applyAxisAngle(eixo, sign * Math.acos(c)));
      }
    }
    const thumb = hand + 'Thumb';
    bend(thumb + 1, vec(-0.78 * sign, 0.24, 0.67));
    bend(thumb + 2, vec(-0.81 * sign, 0.44, 0.17));
    bend(thumb + 3, vec(-0.35 * sign, 0.88, -0.29));
  }
  function apoiar() {
    const q = new Quaternion().fromArray(bones.RightHand.getWorldRotation());
    const center = pos('RightHand').add(vec(...localCaneta).applyQuaternion(q));
    const axis = vec(0, 1, 0).applyQuaternion(new Quaternion().fromArray(rotCaneta)).applyQuaternion(q);

    const grip = center.addScaledVector(axis, -0.151);
    const shaft = axis;
    const off = vec(0.043, 0.089, 0.013);
    const hand = basis(shaft, vec(-0.66, -0.72, 0.42)).multiply(basis(vec(0.172, 0.289, 1), off).invert());
    const twist = 1;
    hand.premultiply(new Quaternion().setFromAxisAngle(shaft, (twist * Math.PI) / 180));
    arm('Left', grip.sub(off.applyQuaternion(hand)), vec(1, -0.325, -0.21));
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
    gripAngle = { 181: -2, 199: -2, 703: 21, 589: -103 }[frame] ?? 0;
    // Ajustes de encaixe em metros, convertidos ao referencial do osso pai.
    function offset(j, x, y, z) {
      const parent = new Quaternion().fromArray(bones[j].getParentNode().getWorldRotation());
      bones[j].setTranslation(
        vec(...rest[j].v)
          .add(vec(x, y, z).applyQuaternion(parent.invert()))
          .toArray(),
      );
    }
    const down = vec(0, -1, 0);
    if (frame === 181 || frame === 199) {
      torso([0, 0.304, 0], rot(0.841, 0.047), rot(frame === 181 ? 0.024 : 0.067, 0.159, 0.043), rot(0.46));
      offset('RightArm', -0.001, -0.034, 0.009);
      offset('LeftArm', 0.004, -0.039, 0.017);
      aim('RightUpLeg', 'RightLeg', vec(-0.16, 0.068, 0.198));
      aim('RightLeg', 'RightFoot', vec(-0.179, 0.179, -0.114));
      turn('RightFoot', rot(2.439, -0.19, -0.155));
      leg('Left', vec(0.181, 0.078, 0.215), vec(0.064, 0.93, 0.06), rot(0, 0.18));
      pen(
        vec(-0.076, 0.353, 0.472),
        vec(-1, -0.48, 0.16),
        vec(0.876, -1, 0.72),
        vec(-0.542, -0.394, -0.523),
        0.067,
        1.123,
        true,
      );
      bones.LeftForeArm.setTranslation([0, 0.217, 0]);
      bones.LeftHand.setTranslation([0, 0.158, 0]);
      arm('Left', vec(0.221, 0.447, 0.374), vec(0.399, -0.671, 0.632));
      orient('LeftHand', basis(vec(-0.603, -0.78, 0.395), vec(-0.35, -0.13, -1)));
    } else if (frame === 703) {
      torso([0, 0.623, 0.016], rot(0.115, -0.051), rot(0.255, 0.135, -0.085));
      offset('RightArm', -0.009, -0.017, 0);
      offset('LeftArm', 0.014, -0.069, 0);
      leg('Right', vec(-0.159, 0.078, -0.036), vec(-0.18, 0, 1), rot(0, 0.09));
      leg('Left', vec(0.174, 0.078, 0.02), vec(0.233, 0, 1), rot(0, 0.388));
      pen(
        vec(-0.045, 1.027, 0.319),
        vec(1, -0.79, 0.129),
        vec(0.93, 0.91, 1.082),
        vec(-1, -0.411, -0.342),
        -0.092,
        1.265,
        true,
      );
    } else if (frame === 589) {
      torso([0, 0.755, 0], rot(0.184, 0, -0.142), rot(0.151, 0.106, -0.356), rot(0.146, 0, -0.152));
      offset('LeftArm', 0.048, -0.054, 0.017);
      offset('RightArm', -0.007, -0.051, 0.01);
      leg('Right', vec(0.027, 0.545, -0.44), vec(-0.14, -0.8, 1), rot(1.156, -1.673));
      leg('Left', vec(-0.041, 0.456, -0.169), vec(0.1, -1, 1), rot(1.315, -1.633));
      bones.RightForeArm.setTranslation([0, 0.375, 0]);
      bones.RightHand.setTranslation([0, 0.375, 0]);
      pen(
        vec(-0.611, 1.63, 0.038),
        vec(-0.79, -0.69, -0.1),
        vec(0.14, 1, 0.22),
        vec(-1, -0.46, 0.05),
        0,
        1.093,
      );
      arm('Left', vec(0.717, 1.047, 0.282), down);
    } else {
      torso([0, 0.434, 0], rot(0.558, 0.689), rot(0.026, -0.503, -0.117), rot(0.15));
      offset('RightArm', -0.016, 0.028, 0.045);
      offset('LeftArm', 0.012, -0.028, -0.045);
      bones.LeftLeg.setTranslation(
        vec(...rest.LeftLeg.v)
          .multiplyScalar(1.14)
          .toArray(),
      );
      leg('Right', vec(-0.101, 0.106, -0.433), vec(-0.3, 0, 1), rot(0.186, -0.28));
      leg('Left', vec(0.123, 0.078, 0.333), vec(0.175, 0.17, 1), rot(0, 0.554));
      bones.RightForeArm.setTranslation([0, 0.401, 0]);
      bones.RightHand.setTranslation([0, 0.402, 0]);
      pen(
        vec(-0.165, 1.409, 0.956),
        vec(-0.04, -0.77, 0.65),
        vec(-0.25, 0.63, 0.87),
        vec(-0.6, -1, 0.57),
        0.001,
        1.177,
        true,
      );
      arm('Left', vec(0.307, 0.71, -0.264), vec(0.845, 0.253, -0.734));
      orient('LeftHand', basis(vec(-0.82, -0.64, 0.067), vec(0.7, -0.48, -0.53)).multiply(rot(0, -2.07, 0)));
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
        o.setRotation(new Quaternion().slerp(q, k.endsWith('3') ? 1.49 : 1.28).toArray());
      }
      if (frame === 589) orient('LeftHand', basis(vec(0.764, 0.8, 0.113), vec(-0.17, 0.82, -0.6)));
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
        (frame === 589 ? (side === 'Right' ? 0.28 : 0.12) : side === 'Left' && frame < 200 ? 0.31 : 0.62) *
          Math.atan2(Math.sin(angle), Math.cos(angle)),
      );
      fore.setRotation(new Quaternion().fromArray(fore.getRotation()).multiply(roll).toArray());
      hand.setRotation(roll.invert().multiply(local).toArray());
    }
    const shift =
      frame === 181 || frame === 199
        ? vec(0.014, -0.121, 0.063)
        : frame === 589
          ? vec(-0.035, -0.095, -0.021)
          : frame === 703
            ? vec(0.026, -0.026, 0.018)
            : vec(0.009, 0.027, 0.072);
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
      frame === 589 ? 0.462 : frame === 703 ? 0.407 : frame === 199 ? -0.052 : frame === 181 ? -0.03 : 0.237;
    for (const eye of ['RightEye', 'LeftEye'])
      bones[eye].setRotation(
        rot(look, frame === 589 ? 0.183 : frame === 703 ? -0.183 : frame === 315 ? 0.315 : 0.02)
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
