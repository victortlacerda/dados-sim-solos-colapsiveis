"""Critérios de colapsibilidade aplicados às medidas (verdadeiras ou de ensaio).

- Jennings & Knight (1975): CP = Δe_c/(1 + e0), ensaio simples inundado em 200 kPa.
      0–1%  sem problema | 1–5% problema moderado | 5–10% problemático | 10–20% problema severo | > 20% muito severo
- Vargas (1978): coeficiente de colapso estrutural i = Δe_c/(1 + ei), ei = vazios logo antes da inundação,
      na tensão de interesse; i > 2% → solo colapsível.
- ASTM D5333 (índice de colapso Ie a 200 kPa, mesma conta do CP):
      0 nenhum | 0,1–2 leve | 2,1–6 moderado | 6,1–10 moderadamente severo | > 10 severo
- Gibbs & Bara (1962), triagem por índices: R = w_sat/LL, com w_sat = e0/Gs (umidade se saturado);
      R > 1 → estrutura aberta o bastante para colapsar.
"""
import numpy as np

JK_LIMITES = [1.0, 5.0, 10.0, 20.0]
JK_NOMES = ["sem problema", "problema moderado", "problemático", "problema severo", "problema muito severo"]

ASTM_LIMITES = [0.1, 2.05, 6.05, 10.05]
ASTM_NOMES = ["nenhum", "leve", "moderado", "moderadamente severo", "severo"]

VARGAS_LIMITE = 2.0


def classe_jk(cp):
    """Índice 0–4 da classe de Jennings & Knight (CP em %; CP < 0 = expansão, cai em 'sem problema')."""
    return np.digitize(np.asarray(cp, float), JK_LIMITES, right=True)


def classe_astm(ie):
    return np.digitize(np.asarray(ie, float), ASTM_LIMITES, right=False)


def vargas_colapsivel(i):
    return np.asarray(i, float) > VARGAS_LIMITE


def gibbs_R(e0, Gs, LL):
    return (np.asarray(e0) / np.asarray(Gs)) / (np.asarray(LL) / 100)


def gibbs_gd_limite(LL, Gs=2.70, gw=9.81):
    """γd abaixo do qual o solo é colapsível por Gibbs (w_sat = LL): γd = Gs·γw/(1 + Gs·LL)."""
    return Gs * gw / (1 + Gs * np.asarray(LL) / 100)


def cp_interp(sig, cp, alvo):
    """Interpola CP (ou i) em log σ, como se faz com os estágios do duplo."""
    return float(np.interp(np.log10(alvo), np.log10(sig), cp))
