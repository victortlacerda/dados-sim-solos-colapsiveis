"""Curvas e × log σv verdadeiras de um solo colapsível.

Três níveis de estrutura, um apoiado no outro:

1. Linha de compressão intrínseca (ICL) de Burland (1990): o solo reconstituído, que depende só do LL.
2. Curva INUNDADA (saturada): estrutura que sobrevive à água (arranjo, cimentação estável). Elástica até a
   tensão de escoamento saturada σys e depois converge para a ICL com a desestruturação.
3. Curva na UMIDADE NATURAL: a sucção e as pontes de argila/óxidos dão uma tensão de escoamento maior,
   σyn > σys. Depois de σyn a curva converge para a curva inundada.

O colapso é a distância vertical entre as curvas 3 e 2. Ele é pequeno em tensão baixa (as duas são
elásticas), cresce até perto de σyn e volta a cair em tensão alta (as curvas se encontram): é o "pico de colapso".

Forma de cada nível (x = tensão, e_ref = curva de baixo):

    e(σ) = e_el(σ) − G(σ)·[1 − D(σ)]
    e_el = e0 − Cr·log10(σ/1 kPa)                          trecho elástico
    G    = max(e_el − e_ref, 0)                            excesso de vazios sobre a curva de baixo
    D    = exp(−b·r·ln[1 + (σ/σy)^(1/r)])                  fração de estrutura que resta
                                                           (≈ 1 antes de σy e ≈ (σy/σ)^b depois)

r controla o arredondamento do joelho (amolgamento aumenta r) e b a velocidade de desestruturação.
"""
from dataclasses import dataclass, replace, asdict

import numpy as np

GAMMA_W = 9.81


# ------------------------------------------------------------------ linha intrínseca de Burland (1990)
def burland_e100_cc(eL):
    """e*100 e C*c de Burland (1990) a partir do índice de vazios no limite de liquidez eL = Gs·LL."""
    e100 = 0.109 + 0.679 * eL - 0.089 * eL**2 + 0.016 * eL**3
    cc = 0.256 * eL - 0.04
    return e100, cc


def e_icl(sig, eL):
    """Índice de vazios na ICL: Iv = 2,45 − 1,285x + 0,015x³, x = log10 σ'v (kPa); e = e*100 + Iv·C*c."""
    x = np.log10(np.maximum(sig, 1.0))
    iv = 2.45 - 1.285 * x + 0.015 * x**3
    e100, cc = burland_e100_cc(eL)
    return e100 + iv * cc


# ------------------------------------------------------------------ parâmetros de um solo (ou corpo de prova)
@dataclass
class Solo:
    cenario: str
    Gs: float
    finos: float          # % passando na #200
    LL: float             # %
    IP: float             # % (0 = NP)
    e0: float             # índice de vazios inicial (amostra indeformada)
    Sr: float             # grau de saturação inicial (0–1)
    cim: float            # índice de cimentação (0–1)
    z: float              # profundidade da amostra (m)
    Cr_s: float           # índice de recompressão inundado
    Cr_n: float           # índice de recompressão natural
    sy_s: float           # tensão de escoamento inundada (kPa)
    sy_n: float           # tensão de escoamento natural (kPa)
    b_s: float
    r_s: float
    b_n: float
    r_n: float
    dexp: float           # expansão por inundação em tensão baixa (Δe ≥ 0)
    k_cam: float          # dependência do caminho: colapso no simples / colapso no duplo
    sig_proj: float       # tensão vertical de projeto no nível da amostra (σv0 + Δσ), kPa

    # ---- derivados
    @property
    def w(self):
        return self.Sr * self.e0 / self.Gs

    @property
    def gd(self):
        return self.Gs * GAMMA_W / (1 + self.e0)

    @property
    def gnat(self):
        return self.gd * (1 + self.w)

    @property
    def sv0(self):
        return self.gnat * self.z

    @property
    def eL(self):
        return self.Gs * self.LL / 100

    def copia(self, **kw):
        return replace(self, **kw)

    def dict(self):
        d = asdict(self)
        d.update(w=self.w, gd=self.gd, gnat=self.gnat, sv0=self.sv0, eL=self.eL)
        return d


def _smax(g, eps=0.002):
    """max(g, 0) suave (evita quina na derivada)."""
    return 0.5 * (g + np.sqrt(g * g + eps * eps))


def _estrutura(sig, sy, b, r):
    """D(σ): fração de estrutura que resta."""
    u = np.log(np.maximum(sig, 1e-6) / sy)
    sp = r * np.logaddexp(0.0, u / r)          # softplus: ≈ max(u, 0)
    return np.exp(-b * sp)


def e_inundada(sig, s: Solo):
    sig = np.asarray(sig, float)
    e_el = s.e0 + s.dexp - s.Cr_s * np.log10(np.maximum(sig, 1.0))
    G = _smax(e_el - e_icl(sig, s.eL))
    return e_el - G * (1 - _estrutura(sig, s.sy_s, s.b_s, s.r_s))


def e_natural(sig, s: Solo):
    sig = np.asarray(sig, float)
    e_el = s.e0 - s.Cr_n * np.log10(np.maximum(sig, 1.0))
    G = _smax(e_el - e_inundada(sig, s))
    return e_el - G * (1 - _estrutura(sig, s.sy_n, s.b_n, s.r_n))


def e_simples(sig, s: Solo, sig_i, molhagem_incompleta=0.0):
    """Ensaio simples: carrega na umidade natural até sig_i, inunda e continua carregando inundado.

    Depois da inundação o corpo de prova fica na curva inundada mais um resíduo
    δ = e_nat(σi) − e_inund(σi) − Δe_simples, que some com o carregamento (≈ (σi/σ)^b_s).
    k_cam = 1 reproduz a hipótese de Jennings & Knight (o colapso não depende do caminho).
    molhagem_incompleta (0–1) = fração do colapso que não acontece por saturação incompleta.
    """
    sig = np.asarray(sig, float)
    en, ei = e_natural(sig_i, s), e_inundada(sig_i, s)
    dc = s.k_cam * (en - ei) * (1 - molhagem_incompleta)
    e_depois = en - dc
    delta = e_depois - ei
    out = np.where(sig <= sig_i, e_natural(sig, s),
                   e_inundada(sig, s) + delta * (sig_i / np.maximum(sig, sig_i)) ** max(s.b_s, 0.3))
    return out, en, e_depois


# ------------------------------------------------------------------ medidas de colapso sobre as curvas verdadeiras
def cp_verdadeiro(sig, s: Solo):
    """CP de Jennings & Knight (Δe/(1+e0)) em %, pela diferença entre as curvas (hipótese do duplo)."""
    return 100 * (e_natural(sig, s) - e_inundada(sig, s)) / (1 + s.e0)


def i_vargas_verdadeiro(sig, s: Solo):
    """Coeficiente de colapso estrutural de Vargas i = Δe/(1+ei), ei = vazios logo antes de inundar, em %."""
    en = e_natural(sig, s)
    return 100 * (en - e_inundada(sig, s)) / (1 + en)


def pico_colapso(s: Solo, smin=5.0, smax=3200.0, n=400):
    sig = np.logspace(np.log10(smin), np.log10(smax), n)
    cp = cp_verdadeiro(sig, s)
    k = int(np.argmax(cp))
    return float(sig[k]), float(cp[k])


def tensao_escoamento(sig, e):
    """Tensão de pré-adensamento (escoamento) pelo ponto de máxima curvatura de e × log σ (malha fina)."""
    x = np.log10(sig)
    d1 = np.gradient(e, x)
    d2 = np.gradient(d1, x)
    k = np.abs(d2) / (1 + d1**2) ** 1.5
    return float(sig[int(np.argmax(k))])
