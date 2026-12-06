"""Sorteio dos índices físicos e dos parâmetros de compressibilidade de cada amostra.

Quatro cenários inspirados em solos brasileiros (as faixas são de ordem de grandeza, não de um sítio):

- areia_argilosa_porosa   arenitos Bauru/Botucatu (interior de SP, Triângulo Mineiro): poucos finos, LL baixo,
                          e0 alto para um solo arenoso e Sr baixo. Os mais colapsíveis.
- argila_porosa           argila porosa vermelha laterítica (Brasília, Londrina): muitos finos, LL alto,
                          e0 muito alto, cimentação por óxidos de Fe/Al.
- silte_residual          solos residuais/coluvionares siltosos, porosidade intermediária.
- semiarido_arenoso       solos arenosos do semiárido (Petrolina e BANDASE): Sr muito baixo (média ≈ 18%),
                          e0 0,5–1,0; colapso crescendo até tensões altas e expansão em tensão baixa.
- compacto                controle: solos mais densos ou mais úmidos (e0 baixo, Sr alto), quase sem colapso.
"""
import numpy as np

from .modelo import Solo, GAMMA_W

CENARIOS = {
    #                   peso, finos(%),    e0,          Sr (beta a,b),  cimentação
    "areia_argilosa_porosa": (0.25, (15, 60), (0.60, 1.15), (3.0, 5.5), (0.0, 0.35)),
    "argila_porosa":         (0.25, (45, 95), (1.05, 2.30), (5.0, 5.0), (0.0, 0.60)),
    "silte_residual":        (0.20, (40, 80), (0.80, 1.45), (4.5, 4.5), (0.0, 0.45)),
    "semiarido_arenoso":     (0.15, (15, 50), (0.50, 1.05), (1.6, 7.0), (0.0, 0.30)),
    "compacto":              (0.15, (5, 90), (0.40, 0.80), (6.0, 3.0), (0.0, 0.15)),
}


def limites(cen, finos, rng):
    """LL e IP coerentes com o teor de finos; solos lateríticos tendem a ficar abaixo da linha A (ML/MH)."""
    if cen in ("areia_argilosa_porosa", "semiarido_arenoso"):
        LL = 15 + 0.33 * finos + rng.normal(0, 2.5)
        IP = (0.73 * (LL - 20)) * rng.uniform(0.7, 1.4) + rng.normal(0, 1.5)
    elif cen == "argila_porosa":
        LL = 28 + 0.36 * finos + rng.normal(0, 5)
        IP = 0.73 * (LL - 20) * rng.uniform(0.45, 0.90)
    elif cen == "silte_residual":
        LL = 18 + 0.35 * finos + rng.normal(0, 4)
        IP = 0.73 * (LL - 20) * rng.uniform(0.45, 0.95)
    else:
        LL = 15 + 0.38 * finos + rng.normal(0, 4)
        IP = 0.73 * (LL - 20) * rng.uniform(0.6, 1.3)
    LL = float(np.clip(LL, 16, 90))
    IP = float(np.clip(IP, 0, LL - 8))
    if IP < 3:
        IP = 0.0                                   # NP
    return LL, IP


def sortear_solo(rng, cenario=None):
    nomes = list(CENARIOS)
    if cenario is None:
        pesos = np.array([CENARIOS[c][0] for c in nomes])
        cenario = nomes[rng.choice(len(nomes), p=pesos / pesos.sum())]
    _, fr, er, (sa, sb), cr = CENARIOS[cenario]

    finos = rng.uniform(*fr)
    LL, IP = limites(cenario, finos, rng)
    Gs = rng.uniform(2.62, 2.72) if cenario != "argila_porosa" else rng.uniform(2.68, 3.05)   # 3,0 em Londrina
    e0 = rng.uniform(*er)
    Sr = float(np.clip(rng.beta(sa, sb), 0.02, 0.97))      # semiárido: Sr de 1,4% a 55% (BANDASE)
    cim = rng.uniform(*cr)
    z = rng.uniform(0.5, 8.0)

    # tensões de campo
    gd = Gs * GAMMA_W / (1 + e0)
    gnat = gd * (1 + Sr * e0 / Gs)
    sv0 = gnat * z

    # tensão de escoamento INUNDADA: história de tensões + cimentação que resiste à água
    # Brasília inundada: σ'pa = 33 kPa e OCR = 1,04 (Silva 2006) → pouca cimentação sobrevive à água
    ocr = float(np.clip(rng.lognormal(np.log(1.25), 0.30), 1.0, 3.0))
    sy_s = max(8.0, sv0 * ocr * (1 + 1.0 * cim))

    # tensão de escoamento NATURAL: a sucção (maior com Sr baixo e mais finos) e as pontes cimentantes
    # calibrado em Brasília (Silva 2006: 160/33 kPa com Sr ≈ 38%) e Bauru (Castro 2016: 40 → 170 kPa com s = 200 kPa)
    A = 10.0 * (0.3 + finos / 100) * rng.lognormal(0, 0.35)
    fator = (1 + A * (1 - Sr) ** 2) * (1 + 1.5 * cim)
    sy_n = float(np.clip(sy_s * fator, sy_s * 1.05, 2500))

    # compressibilidade
    eL = Gs * LL / 100
    # areias recomprimem pouco: Cr cresce com os finos e com eL
    Cr_s = float(np.clip(rng.uniform(0.004, 0.012) + 0.02 * finos / 100 + 0.02 * max(eL - 0.6, 0), 0.004, 0.08))
    Cr_n = Cr_s * (1 - (1 - Sr) * rng.uniform(0.2, 0.7))     # mais rígido quanto mais seco
    # Bahia (UFRB 2020): o corpo de prova inundado deforma 17–36% até 1280 kPa → desestruturação mais rápida
    b_s, r_s = rng.uniform(0.40, 1.50), rng.uniform(0.15, 0.35)
    b_n, r_n = rng.uniform(1.0, 3.0), rng.uniform(0.08, 0.25)

    # expansão na inundação em tensão baixa (argilas mais ativas e secas)
    dexp = 0.0
    if IP > 18 and Sr < 0.65 and rng.random() < 0.5:
        dexp = rng.uniform(0, 0.02) * min(1.0, (IP - 18) / 20)
    if cenario == "semiarido_arenoso" and rng.random() < 0.5:
        dexp = rng.uniform(0, 0.06)                # Petrolina: CP de −0,2% a −4,3% em 10 kPa

    # caminho: colapso no ensaio simples / colapso previsto pelo duplo (hipótese do gerador, ver README)
    k_cam = float(np.clip(rng.normal(1.0, 0.08), 0.75, 1.20))

    # tensão de projeto: σv0 + acréscimo de uma sapata rasa (decai com a profundidade)
    q = rng.uniform(60, 300)
    B = rng.uniform(1.0, 3.0)
    infl = 1 / (1 + (z / B) ** 2)
    sig_proj = sv0 + q * infl

    return Solo(cenario, Gs, finos, LL, IP, e0, Sr, cim, z, Cr_s, Cr_n, sy_s, sy_n,
                b_s, r_s, b_n, r_n, dexp, k_cam, sig_proj)
