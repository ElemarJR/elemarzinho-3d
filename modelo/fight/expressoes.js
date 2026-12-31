// Pesos completos. A troca de expressão também repõe os canais não usados.
export const expressoesE2 = {
  sorriso: {
    mouthSmile: 1,
    mouthUpperUp: 0.88,
    mouthLowerDown: 0.58,
    browDown: 1,
    eyeSquint: 0.98,
    jawOpen: 0.08,
  },
  susto: {
    eyeWide: 0.57,
    browOuterUp: 0.7,
    browInnerUp: 0.64,
    mouthFrown: 0.596,
    jawOpen: 0.068,
    mouthFunnel: 0.39,
  },
  ataque: { mouthSmile: 1, mouthUpperUp: 1, mouthLowerDown: 1, browDown: 0.98, eyeWide: 0.88, jawOpen: 0.14 },
  esforco: {
    browDown: 1,
    mouthSmile: 0.22,
    mouthFrown: 0.87,
    mouthUpperUp: 2.08,
    mouthLowerDown: 2.1,
    jawOpen: 0.16,
    eyeWide: 0.9,
  },
  repouso: { browInnerUp: 0.53, browOuterUp: 0.45, mouthSmile: 0.35, eyeSquint: 1.05, eyeBlink: 0.399 },
};
export function expressaoE2(rostos, nome) {
  const alvo = expressoesE2[nome];
  if (!alvo) return;
  for (const o of rostos)
    for (const [n, i] of Object.entries(o.morphTargetDictionary)) {
      o.morphTargetInfluences[i] = alvo[n.replace(/Left$|Right$/, '')] ?? 0;
    }
}
