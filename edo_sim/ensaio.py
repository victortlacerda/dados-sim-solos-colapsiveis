"""Do solo verdadeiro ao ensaio de laboratório: corpos de prova, prensa, leituras e erros.

Cada amostra (bloco indeformado) gera:

- ENSAIO DUPLO (Jennings & Knight 1957): dois corpos de prova "gêmeos". Um é carregado na umidade natural;
  o outro é inundado na tensão de assentamento e carregado inundado. CP(σ) = (e_nat − e_inund)/(1 + e0).
- ENSAIOS SIMPLES: corpo de prova carregado na umidade natural até σi, inundado (leituras no tempo até 24 h)
  e depois carregado inundado até o fim. Sempre há um em 200 kPa (Jennings & Knight 1975 / ASTM D5333);
  em parte das amostras há outro na tensão de projeto e outros em tensões avulsas.

O que separa o "medido" do "verdadeiro":

| efeito                         | como entra                                                          |
|--------------------------------|---------------------------------------------------------------------|
| heterogeneidade entre gêmeos   | e0 e tensões de escoamento diferentes em cada corpo de prova        |
| amolgamento (bloco + moldagem) | σy menores e joelho mais arredondado (r maior) → menos colapso      |
| e0 medido                      | e0 = Gs(1+w)γw/γ − 1 com erros em Gs, w e γ                         |
| atrito lateral no anel         | o solo recebe σ(1 − f)                                              |
| deflexão do equipamento        | parte não corrigida da calibração (pode ser positiva ou negativa)   |
| assentamento do topo           | encosto inicial do cabeçote/pedras porosas                          |
| saturação incompleta           | fração do colapso que não acontece na inundação                     |
| leitura                        | ruído e resolução do extensômetro (0,01 mm analógico; 0,001 digital)|
"""
from dataclasses import dataclass

import numpy as np

from .modelo import Solo, e_natural, e_inundada, e_simples, GAMMA_W

SERIES = {"A": [12.5, 25, 50, 100, 200, 400, 800, 1600],
          "B": [10, 20, 40, 80, 160, 320, 640, 1280]}
SIG_ASSENT = 5.0                        # kPa
TEMPOS_MIN = np.array([0.1, 0.25, 0.5, 1, 2, 4, 8, 15, 30, 60, 120, 240, 480, 1440])
EXTRAS = [25, 50, 100, 400, 800]


@dataclass
class Equip:
    H0: float          # mm
    diam: float        # mm
    res: float         # resolução do extensômetro (mm)
    ruido: float       # desvio da leitura (mm)
    defl: float        # deflexão do equipamento em 100 kPa (mm)
    defl_resid: float  # fração da deflexão que fica sem correção (−0,2 a 0,5)
    assent: float      # assentamento inicial do topo (mm)
    atrito: float      # fração da tensão perdida por atrito lateral


def sortear_equip(rng):
    digital = rng.random() < 0.5
    H0, diam = [(20.0, 50.0), (20.0, 71.4), (25.4, 63.5)][rng.integers(3)]
    return Equip(H0=H0, diam=diam,
                 res=0.001 if digital else 0.01,
                 ruido=rng.uniform(0.001, 0.003) if digital else rng.uniform(0.003, 0.006),
                 defl=rng.uniform(0.01, 0.05),
                 defl_resid=rng.uniform(-0.2, 0.5),
                 assent=rng.uniform(0.0, 0.06),
                 atrito=rng.uniform(0.0, 0.08))


def corpo_de_prova(solo: Solo, rng, amolg, hetero):
    """Corpo de prova moldado do bloco: variabilidade natural + amolgamento."""
    a = float(np.clip(amolg + rng.normal(0, 0.04), 0, 0.8))
    # o amolgamento quebra primeiro as ligações frágeis (pontes de argila, meniscos): σyn cai mais que σys,
    # e a amostragem comprime um pouco o bloco (e0 menor)
    sy_s = solo.sy_s * (1 - 0.25 * a) * rng.lognormal(0, 0.06)
    sy_n = max(solo.sy_n * (1 - 0.55 * a) * rng.lognormal(0, 0.06), sy_s * 1.02)
    e0 = solo.e0 * (1 - 0.03 * a) + rng.normal(0, hetero)
    return solo.copia(e0=e0, sy_s=sy_s, sy_n=sy_n,
                      r_s=solo.r_s + 0.30 * a, r_n=solo.r_n + 0.30 * a), a


def e0_medido(cp: Solo, rng):
    Gs = cp.Gs + rng.normal(0, 0.015)
    w = cp.w * (1 + rng.normal(0, 0.02)) + rng.normal(0, 0.002)
    g = cp.gnat * (1 + rng.normal(0, 0.006))
    return Gs * (1 + w) * GAMMA_W / g - 1


class Leitor:
    """Converte o índice de vazios verdadeiro do corpo de prova em leitura do extensômetro e de volta em e."""

    def __init__(self, cp: Solo, eq: Equip, rng, ruido=True):
        self.cp, self.eq, self.rng, self.ruido = cp, eq, rng, ruido
        self.e0m = e0_medido(cp, rng) if ruido else cp.e0

    def leitura(self, sig, e_verd):
        eq, cp = self.eq, self.cp
        sig = np.asarray(sig, float)
        d = eq.H0 * (cp.e0 - np.asarray(e_verd)) / (1 + cp.e0)
        if self.ruido:
            d = d + eq.defl * (sig / 100) ** 0.6 * eq.defl_resid + eq.assent * (1 - np.exp(-sig / 20))
            d = d + self.rng.normal(0, eq.ruido, np.shape(d))
            d = np.round(d / eq.res) * eq.res
        return d

    def e(self, d):
        return self.e0m - (1 + self.e0m) * np.asarray(d) / self.eq.H0


def _sig_ef(sig, eq, ruido):
    return np.asarray(sig, float) * (1 - (eq.atrito if ruido else 0.0))


def ensaio_duplo(solo: Solo, serie, eq, rng, amolg, hetero, ruido=True):
    sig = np.array([SIG_ASSENT] + list(serie))
    sat_inc = rng.uniform(0, 0.08) if ruido else 0.0
    # natural
    cpN, aN = corpo_de_prova(solo, rng, amolg, hetero) if ruido else (solo, 0.0)
    LN = Leitor(cpN, eq, rng, ruido)
    eN_v = e_natural(_sig_ef(sig, eq, ruido), cpN)
    dN = LN.leitura(sig, eN_v)
    # inundado na tensão de assentamento
    cpI, aI = corpo_de_prova(solo, rng, amolg, hetero) if ruido else (solo, 0.0)
    LI = Leitor(cpI, eq, rng, ruido)
    se = _sig_ef(sig, eq, ruido)
    eI_v = e_inundada(se, cpI) + sat_inc * (e_natural(se, cpI) - e_inundada(se, cpI))
    eI_pre = e_natural(_sig_ef(SIG_ASSENT, eq, ruido), cpI)        # antes de inundar, no assentamento
    dI = LI.leitura(sig, eI_v)
    dI_pre = float(LI.leitura([SIG_ASSENT], [eI_pre])[0])
    return dict(sig=sig, N=dict(cp=cpN, amolg=aN, L=LN, e_verd=eN_v, d=dN, e=LN.e(dN)),
                I=dict(cp=cpI, amolg=aI, L=LI, e_verd=eI_v, d=dI, e=LI.e(dI), e_pre=float(LI.e(dI_pre)),
                       sat_inc=sat_inc))


def ensaio_simples(solo: Solo, serie, sig_i, eq, rng, amolg, hetero, ruido=True):
    antes = [s for s in serie if s < sig_i - 1e-9]
    depois = [s for s in serie if s > sig_i + 1e-9]
    sig = np.array([SIG_ASSENT] + antes + [sig_i] + depois)
    k_i = len(antes) + 1                                          # índice do estágio de inundação
    sat_inc = rng.uniform(0, 0.08) if ruido else 0.0
    cp, a = corpo_de_prova(solo, rng, amolg, hetero) if ruido else (solo, 0.0)
    L = Leitor(cp, eq, rng, ruido)
    si = _sig_ef(sig_i, eq, ruido)
    e_v, e_antes_v, e_depois_v = e_simples(_sig_ef(sig, eq, ruido), cp, si, sat_inc)

    # leituras no tempo durante a inundação (colapso rápido + parcela lenta)
    tau = rng.uniform(0.3, 5.0) if ruido else 1.0
    lent = rng.uniform(0.03, 0.12) if ruido else 0.05
    f = (1 - lent) * (1 - np.exp(-(TEMPOS_MIN / tau) ** 0.7)) + lent * np.log10(1 + TEMPOS_MIN) / np.log10(1441)
    f = f / f[-1]
    e_t_v = e_antes_v - (e_antes_v - e_depois_v) * f
    d_t = L.leitura(np.full_like(TEMPOS_MIN, sig_i), e_t_v)

    d = L.leitura(sig, e_v)
    d_antes = float(d[k_i])                                       # fim do estágio natural em σi (antes de inundar)
    d[k_i] = d_t[-1]                                              # fim do estágio = 24 h após inundar
    e = L.e(d)
    e_antes = float(L.e(d_antes))
    return dict(sig=sig, k_i=k_i, sig_i=sig_i, cp=cp, amolg=a, L=L, e_verd=e_v, d=d, e=e,
                e_antes=e_antes, e_depois=float(e[k_i]), d_t=d_t, e_t=L.e(d_t), sat_inc=sat_inc,
                e_antes_v=float(e_antes_v), e_depois_v=float(e_depois_v))
