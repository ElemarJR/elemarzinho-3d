// Cenas de referência a 24 fps. A transformação de cada membro é resolvida em
// espaço de mundo e gravada no espaço local dos mesmos 54 ossos do jogo.
import { marcador } from './marcador-e2.mjs';
import { Vector3, Quaternion, Matrix4, Euler } from 'three';
import { readFileSync } from 'node:fs';
import { expressoesE2 } from '../fight/expressoes.js';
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
  const caneta = marcador(doc, bones.RightHand);
  let gripAngle, localCaneta, rotCaneta, escala;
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
    const off = vec(-0.028766, 0.083456, 0.013072);
    const local = vec(0.16465, -0.21053, -0.71551);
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
    escala = [1, size, 1];
  }
  function left(end, dir, pole) {
    arm('Left', end, pole);
    const axis = vec(...rest.LeftHandMiddle1.v).applyQuaternion(rest.LeftHand.world);
    turn('LeftHand', unit(axis, dir));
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
    gripAngle = { 181: 7, 199: 7, 703: 74, 589: -103 }[frame] ?? 0;
    const down = vec(0, -1, 0);
    if (frame === 181 || frame === 199) {
      torso([0, 0.238, 0], rot(0.781, -0.033), rot(frame === 181 ? 0.13 : 0.187, 0.125), rot(0.43));
      aim('RightUpLeg', 'RightLeg', vec(-0.213, 0.047, 0.211));
      aim('RightLeg', 'RightFoot', vec(-0.307, 0.424, -0.157));
      turn('RightFoot', rot(0.88, -0.34, -0.12));
      leg('Left', vec(0.238, 0.078, 0.297), vec(0.32, 0.93, 1), rot(0, 0.16));
      pen(
        vec(-0.127, 0.357, 0.492),
        vec(-1, -0.48, 0.16),
        vec(0.78, -1, 0.34),
        vec(-1, -0.68, -0.32),
        0.112,
        1.41,
        true,
      );
      arm('Left', vec(0.218, 0.489, 0.461), vec(1, 0.09, -0.73));
      orient('LeftHand', basis(vec(-0.61, -1, 0.34), vec(-0.17, 0.1, -1)));
    } else if (frame === 703) {
      torso([0, 0.623, 0.016], rot(0.075, -0.09), rot(0.208, 0.047, -0.082));
      leg('Right', vec(-0.203, 0.078, -0.035), vec(-0.18, 0, 1), rot(0, 0.09));
      leg('Left', vec(0.186, 0.078, 0.02), vec(0.26, 0, 1), rot(0, 0.22));
      pen(
        vec(-0.111, 1.058, 0.333),
        vec(1, -0.851, -0.125),
        vec(0.32, 0.08, 0.785),
        vec(-1, -0.06, -0.1),
        -0.085,
        1.311,
        true,
      );
      arm('Left', vec(0.242, 0.919, 0.295), vec(1, -0.37, 0));
      orient('LeftHand', basis(vec(-0.74, -0.59, 0.17), vec(0.01, -0.21, -1)));
    } else if (frame === 589) {
      torso([0, 0.755, 0], rot(0.24, 0, -0.249), rot(0.184, 0.045, -0.348), rot(0.2));
      leg('Right', vec(-0.108, 0.464, -0.37), vec(-0.14, -0.8, 1), rot(1.1, -0.1));
      leg('Left', vec(0.021, 0.395, -0.274), vec(0.1, -1, 1), rot(0.88, 0.15));
      bones.RightForeArm.setTranslation([0, 0.338, 0]);
      bones.RightHand.setTranslation([0, 0.311, 0]);
      pen(vec(-0.495, 1.867, 0.034), vec(-0.79, -0.69, -0.1), vec(0.14, 1, 0.22), vec(-1, -0.46, 0.05));
      left(vec(0.621, 1.156, 0.272), vec(0.89, 0.69, 0.17), down);
    } else {
      torso([0, 0.476, 0], rot(0.49, 0.814), rot(-0.072, -0.498), rot(0.23));
      leg('Right', vec(-0.115, 0.078, -0.356), vec(-0.3, 0, 1), rot(0, -0.28));
      leg('Left', vec(0.134, 0.078, 0.342), vec(0.32, 0, 1), rot(0, 0.16));
      bones.RightForeArm.setTranslation([0, 0.367, 0]);
      bones.RightHand.setTranslation([0, 0.298, 0]);
      pen(
        vec(-0.183, 1.495, 0.879),
        vec(-0.04, -0.77, 0.65),
        vec(-0.25, 0.63, 0.87),
        vec(-0.6, -1, 0.57),
        0,
        1,
        true,
      );
      arm('Left', vec(0.131, 0.799, -0.313), vec(1, -0.74, -1));
      orient('LeftHand', basis(vec(-0.93, -0.23, -0.087), vec(0.42, -0.38, 0.81)));
    }
    if (frame === 589 || frame === 315) {
      for (const [k, o] of Object.entries(bones)) {
        if (!/^LeftHand(Index|Middle|Ring|Pinky)[123]$/.test(k)) continue;
        const q = new Quaternion().fromArray(o.getRotation());
        o.setRotation(new Quaternion().slerp(q, k.endsWith('3') ? 1.49 : 1.28).toArray());
      }
      if (frame === 589) orient('LeftHand', basis(vec(0.89, 0.68, 0.15), vec(-0.17, 0.82, -0.6)));
    }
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
        (frame === 589 && side === 'Right' ? 0.28 : 0.69) * Math.atan2(Math.sin(angle), Math.cos(angle)),
      );
      fore.setRotation(new Quaternion().fromArray(fore.getRotation()).multiply(roll).toArray());
      hand.setRotation(roll.invert().multiply(local).toArray());
    }
    const look =
      frame === 589 ? 0.337 : frame === 703 ? 0.27 : frame === 199 ? -0.052 : frame === 181 ? -0.03 : 0;
    for (const eye of ['RightEye', 'LeftEye'])
      bones[eye].setRotation(
        rot(look, frame === 589 ? 0.265 : frame === 703 ? -0.012 : 0)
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
    for (const n of ['RightShoulder', 'RightArm', 'RightForeArm', 'RightHand'])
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
          names.map((n) => expressoesE2[expr][n.replace(/(Left|Right)$/, '')] ?? 0),
        );
    }
  }
  for (const [k, o] of Object.entries(bones)) o.setTranslation(rest[k].v).setRotation(rest[k].q);
}
