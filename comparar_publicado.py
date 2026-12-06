"""Compara o modelo com os dados publicados de solos brasileiros (dados_publicados/).

Para cada ensaio publicado com e0 e Sr, sorteia solos sintéticos VIZINHOS (e0 ± 0,12, Sr ± 12 pontos e, quando há,
finos ± 20 pontos) e calcula o CP verdadeiro deles na mesma tensão de inundação. O ensaio publicado é comparado com
a faixa 10–90% dos vizinhos. Também compara as curvas CP × σ de Petrolina e a razão σyn/σys.

Uso: python comparar_publicado.py [--n-pool 40000] [--saida saida]
Saídas: saida/figuras/P1_publicado_x_modelo.png, P2_curvas_cp_sigma.png, saida/calibracao.md
"""
import argparse
import os

import numpy as np
import pandas as pd

from edo_sim.indices import sortear_solo
from edo_sim.amostra import cp_real
from edo_sim.modelo import cp_verdadeiro
from edo_sim import estilo
import matplotlib.pyplot as plt

PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados_publicados")
FONTE_COR = {"RL2004": "#1566D1", "UFRB2020": "#f47230", "BOS2017": "#00a888", "PAD2014": "#d28e05",
             "SIL2006": "#e24d8b", "PIR2017": "#008a17", "OG2025": "#7b5cd6", "BR2013": "#8a8a8a",
             "SEH2022": "#2b2b2b", "FAL2026": "#a0522d", "PET": "#555555"}


def pool_solos(n, semente=11):
    rng = np.random.default_rng(semente)
    solos = [sortear_solo(rng) for _ in range(n)]
    tab = pd.DataFrame(dict(e0=[s.e0 for s in solos], Sr=[100 * s.Sr for s in solos],
                            finos=[s.finos for s in solos], cen=[s.cenario for s in solos]))
    return solos, tab


def vizinhos(row, solos, tab, kmax=300):
    m = (tab.e0.sub(row.e0).abs() <= 0.12) & (tab.Sr.sub(row.Sr_pct).abs() <= 12)
    if not np.isnan(row.finos_pct):
        m &= tab.finos.sub(row.finos_pct).abs() <= 20
    idx = np.flatnonzero(m.values)[:kmax]
    return [solos[i] for i in idx]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n-pool", type=int, default=40000)
    ap.add_argument("--saida", default="saida")
    a = ap.parse_args()
    estilo.aplicar()
    os.makedirs(os.path.join(a.saida, "figuras"), exist_ok=True)
    pub = pd.read_csv(os.path.join(PUB, "colapso_publicado.csv"), sep=";", decimal=",")
    esc = pd.read_csv(os.path.join(PUB, "escoamento_publicado.csv"), sep=";", decimal=",")
    solos, tab = pool_solos(a.n_pool)

    # ---------------- comparação ponto a ponto
    linhas = []
    comp = pub.dropna(subset=["e0", "Sr_pct", "CP_pct", "sig_i_kPa"])
    for _, r in comp.iterrows():
        viz = vizinhos(r, solos, tab)
        if len(viz) < 15:
            linhas.append(dict(r, n_viz=len(viz), p10=np.nan, p50=np.nan, p90=np.nan, pctil=np.nan, situacao="sem vizinhos"))
            continue
        cps = np.array([cp_real(s, float(r.sig_i_kPa))[0] for s in viz])
        p10, p50, p90 = np.percentile(cps, [10, 50, 90])
        pct = 100 * (cps < r.CP_pct).mean()
        sit = "dentro" if p10 <= r.CP_pct <= p90 else ("acima" if r.CP_pct > p90 else "abaixo")
        linhas.append(dict(r, n_viz=len(viz), p10=p10, p50=p50, p90=p90, pctil=pct, situacao=sit))
    cmp_ = pd.DataFrame(linhas)
    cmp_.to_csv(os.path.join(a.saida, "comparacao_publicado.csv"), sep=";", decimal=",", index=False, float_format="%.4g")

    # ---------------- P1: publicado × faixa dos vizinhos
    ok = cmp_.dropna(subset=["p50"]).sort_values(["fonte", "sig_i_kPa"]).reset_index(drop=True)
    fig, ax = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw=dict(width_ratios=[1.6, 1]))
    x = np.arange(len(ok))
    ax[0].vlines(x, ok.p10, ok.p90, color="#c9d8ee", lw=5, label="modelo: faixa 10–90% dos vizinhos")
    ax[0].plot(x, ok.p50, "_", color=estilo.AZUL, ms=9, mew=2, label="modelo: mediana")
    for f, g in ok.groupby("fonte"):
        ax[0].scatter(g.index, g.CP_pct, s=22, color=FONTE_COR.get(f, "k"), zorder=3, label=f"publicado — {f}")
    ax[0].set_xticks([]); ax[0].set_ylabel("CP (%)"); ax[0].set_xlabel("ensaios publicados (agrupados por fonte e tensão)")
    ax[0].set_title(f"(a) publicado × modelo (vizinhos em e0, Sr e finos); dentro da faixa: "
                    f"{100 * (ok.situacao == 'dentro').mean():.0f}%")
    ax[0].legend(fontsize=6.8, ncol=2, loc="upper left")
    sint = pd.DataFrame(dict(Sr=tab.Sr, cp=[cp_verdadeiro(200.0, s) for s in solos[:6000]] + [np.nan] * (len(solos) - 6000)))
    ax[1].scatter(sint.Sr, sint.cp, s=3, alpha=0.15, color="#9bb7e0", lw=0, label="modelo (CP a 200 kPa)")
    p200 = pub[(pub.sig_i_kPa == 200) & pub.Sr_pct.notna()]
    for f, g in p200.groupby("fonte"):
        ax[1].scatter(g.Sr_pct, g.CP_pct, s=30, color=FONTE_COR.get(f, "k"), zorder=3, label=f)
    ax[1].set_xlabel("Sr (%)"); ax[1].set_ylabel("CP a 200 kPa (%)"); ax[1].set_xlim(0, 100)
    ax[1].set_title("(b) CP a 200 kPa × grau de saturação"); ax[1].legend(fontsize=7, markerscale=1.5)
    fig.tight_layout(); fig.savefig(os.path.join(a.saida, "figuras", "P1_publicado_x_modelo.png")); plt.close(fig)

    # ---------------- P2: curvas CP × σ (Petrolina) contra o envelope do modelo
    sg = np.logspace(1, np.log10(1300), 40)
    por = [s for s in solos[:4000] if s.cenario != "compacto" and s.Sr < 0.35]
    curvas = np.array([cp_verdadeiro(sg, s) for s in por])
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.fill_between(sg, *np.percentile(curvas, [10, 90], axis=0), color="#c9d8ee", label="modelo, solos porosos com Sr < 35%: 10–90%")
    ax.plot(sg, np.median(curvas, axis=0), color=estilo.AZUL, label="modelo: mediana")
    pet = pub[pub.fonte == "PET"]
    for (ens, am), g in pet.groupby(["ensaio", "amostra"]):
        ax.plot(g.sig_i_kPa, g.CP_pct, "o-" if ens == "duplo" else "s--", ms=3.5, lw=1,
                color=estilo.LARANJA if ens == "duplo" else estilo.TINTA, alpha=0.85,
                label=f"Petrolina {ens}" if am == "AM-01" else None)
    ax.axhline(0, color=estilo.CINZA, lw=0.7)
    ax.set_xscale("log"); ax.set_xlabel("tensão de inundação (kPa)"); ax.set_ylabel("CP (%)")
    ax.set_title("Petrolina (semiárido): CP cresce até 640–1240 kPa e é negativo em tensão baixa")
    ax.legend(fontsize=7.5)
    fig.tight_layout(); fig.savefig(os.path.join(a.saida, "figuras", "P2_curvas_cp_sigma.png")); plt.close(fig)

    # ---------------- resumo
    R = ["# Calibração contra dados publicados\n",
         f"{len(pub)} ensaios publicados ({pub.fonte.nunique()} fontes); {len(comp)} com e0, Sr e tensão; "
         f"{len(ok)} com vizinhos suficientes no modelo (≥ 15).\n",
         "\n## Onde o publicado cai na faixa 10–90% dos vizinhos sintéticos\n"]
    t = ok.groupby("fonte").agg(ensaios=("CP_pct", "size"), dentro=("situacao", lambda s: (s == "dentro").mean() * 100),
                                acima=("situacao", lambda s: (s == "acima").mean() * 100),
                                abaixo=("situacao", lambda s: (s == "abaixo").mean() * 100),
                                CP_pub_med=("CP_pct", "median"), CP_mod_med=("p50", "median")).round(1)
    t.loc["TOTAL"] = [len(ok), 100 * (ok.situacao == "dentro").mean(), 100 * (ok.situacao == "acima").mean(),
                      100 * (ok.situacao == "abaixo").mean(), ok.CP_pct.median(), ok.p50.median()]
    R.append(t.round(1).to_markdown() + "\n")
    sv = cmp_[cmp_.situacao == "sem vizinhos"]
    if len(sv):
        R.append(f"\nSem vizinhos no modelo (fora das faixas sorteadas): {len(sv)} ensaios — "
                 + ", ".join(sorted(set(f"{r.fonte} (e0 {r.e0:.2f}, Sr {r.Sr_pct:.0f}%)" for _, r in sv.iterrows()))) + "\n")
    rb = esc[esc.fonte == "SIL2006"].set_index("condicao").sig_esc_kPa
    R.append("\n## Escoamento natural / inundado\n\n"
             f"- Brasília (Silva 2006): {rb.iloc[0]:.0f}/{rb.iloc[1]:.0f} = {rb.iloc[0] / rb.iloc[1]:.1f} com Sr ≈ 38%.\n"
             "- Bauru (Castro 2016): 40 kPa (s = 0) → 170 kPa (s = 200 kPa) → 175 kPa (s = 400 kPa): razão ≈ 4,3.\n")
    mod = pd.Series([s.sy_n / s.sy_s for s in solos if s.cenario != "compacto" and 0.3 < s.Sr < 0.45])
    R.append(f"- Modelo, solos porosos com Sr 30–45%: razão mediana {mod.median():.1f} (10–90%: "
             f"{mod.quantile(.1):.1f}–{mod.quantile(.9):.1f}).\n")
    open(os.path.join(a.saida, "calibracao.md"), "w", encoding="utf-8").write("\n".join(R))
    print("\n".join(R))


if __name__ == "__main__":
    main()
