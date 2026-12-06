"""Análises do banco: figuras F1–F7 em saida/figuras/ e tabelas em saida/resumo.md.

Uso: python analisar.py [--saida saida] [--sem-ml]
"""
import argparse
import os

import numpy as np
import pandas as pd

from edo_sim.banco import carregar
from edo_sim.criterios import JK_NOMES, JK_LIMITES, VARGAS_LIMITE, gibbs_gd_limite
from edo_sim import estilo
import matplotlib.pyplot as plt

CEN_ORD = ["areia_argilosa_porosa", "argila_porosa", "silte_residual", "semiarido_arenoso", "compacto"]
CEN_ROT = {"areia_argilosa_porosa": "areia argilosa porosa", "argila_porosa": "argila porosa",
           "silte_residual": "silte residual",
           "semiarido_arenoso": "semiárido arenoso", "compacto": "compacto (controle)"}
JK_CURTO = ["sem probl.", "moderado", "problemát.", "severo", "muito sev."]


def stats(med, ver):
    err = med - ver
    rel = err / np.maximum(np.abs(ver), 0.5)
    return dict(vies=err.mean(), rmse=np.sqrt((err**2).mean()), mae=err.abs().mean(),
                dentro_20pct=100 * (rel.abs() <= 0.2).mean(), r=np.corrcoef(med, ver)[0, 1])


def matriz(ax, real, pred, titulo, n=5, nomes=JK_CURTO):
    m = pd.crosstab(pd.Categorical(real, range(n)), pd.Categorical(pred, range(n)), dropna=False).values
    mn = m / np.maximum(m.sum(1, keepdims=True), 1)
    ax.imshow(mn, cmap=estilo.SEQ_AZUL, vmin=0, vmax=1)
    for i in range(n):
        for j in range(n):
            if m[i, j]:
                ax.text(j, i, f"{100 * mn[i, j]:.0f}%\n({m[i, j]})", ha="center", va="center", fontsize=6.8,
                        color="white" if mn[i, j] > 0.55 else estilo.TINTA)
    ax.set_xticks(range(n), nomes, rotation=30, ha="right"); ax.set_yticks(range(n), nomes)
    ax.set_xlabel("classe pelo ensaio"); ax.set_ylabel("classe verdadeira"); ax.grid(False)
    ac = 100 * np.trace(m) / m.sum()
    ax.set_title(f"{titulo}\nacerto {ac:.1f}%")
    return ac


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--saida", default="saida")
    ap.add_argument("--sem-ml", action="store_true")
    a = ap.parse_args()
    estilo.aplicar()
    fig_dir = os.path.join(a.saida, "figuras"); os.makedirs(fig_dir, exist_ok=True)
    T = carregar(a.saida, ["amostras", "ensaios_simples", "tempo_inundacao"])
    am, es = T["amostras"], T["ensaios_simples"]
    R = ["# Resumo das análises — edométrico duplo e simples sintéticos\n",
         f"{len(am)} amostras, {len(es)} ensaios simples, semente {am.semente.iloc[0]}.\n"]

    # ---------------- F1: distribuição do CP verdadeiro
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    bins = np.linspace(-0.5, 22, 46)
    for c in CEN_ORD:
        ax[0].hist(am.loc[am.cenario == c, "cp200_v"], bins=bins, histtype="step", lw=1.6,
                   color=estilo.CEN_CORES[c], label=CEN_ROT[c])
    for l in JK_LIMITES:
        ax[0].axvline(l, color=estilo.CINZA, lw=0.7, ls=":")
    ax[0].set_xlabel("CP verdadeiro a 200 kPa (%)"); ax[0].set_ylabel("amostras"); ax[0].legend(fontsize=7.5)
    ax[0].set_title("(a) CP a 200 kPa por cenário (pontilhado = limites de J&K)")
    tab = pd.crosstab(am.cenario, am.jk_v).reindex(CEN_ORD).fillna(0)
    tab = tab.reindex(columns=range(5), fill_value=0)
    frac = tab.div(tab.sum(axis=1), axis=0)
    left = np.zeros(len(frac))
    tons = plt.get_cmap(estilo.SEQ_AZUL)(np.linspace(0.2, 0.95, 5))
    for k in range(5):
        ax[1].barh([CEN_ROT[c] for c in CEN_ORD], frac[k], left=left, color=tons[k], edgecolor="white",
                   lw=1.5, label=JK_NOMES[k])
        left += frac[k].values
    ax[1].invert_yaxis(); ax[1].set_xlabel("fração das amostras")
    ax[1].legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.45, -0.16), ncol=3)
    ax[1].set_title("(b) classe de Jennings & Knight verdadeira"); ax[1].grid(axis="y", visible=False)
    fig.tight_layout(); fig.savefig(os.path.join(fig_dir, "F1_distribuicao_cp.png")); plt.close(fig)

    R.append("\n## Distribuição verdadeira (CP a 200 kPa, caminho do ensaio simples, solo in situ)\n")
    d = am.groupby("cenario")[["cp200_v", "cp_max_v", "sig_pico_v", "sy_n", "sy_s"]] \
        .median().reindex(CEN_ORD).round(1)
    d.columns = ["CP200 mediano (%)", "CP máx mediano (%)", "σ do pico (kPa)", "σyn natural (kPa, parâmetro)", "σys inundado (kPa, parâmetro)"]
    R.append(d.to_markdown() + "\n")
    cont = am.jk_v.value_counts().reindex(range(5), fill_value=0)
    R.append("\n" + pd.DataFrame({"classe J&K": JK_NOMES, "amostras": cont.values,
                                  "%": (100 * cont.values / len(am)).round(1)}).to_markdown(index=False) + "\n")

    # ---------------- F2: medido × verdade
    pares = [("cp200_simp", "simples a 200 kPa"), ("cp200_dup_corr", "duplo, gêmeos corrigidos"),
             ("cp200_dup_bruto", "duplo, sem correção")]
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.2), sharex=True, sharey=True)
    linhas = []
    for x, (col, nome) in zip(ax, pares):
        st = stats(am[col], am.cp200_v)
        linhas.append(dict(medida=nome, **{k: round(v, 3) for k, v in st.items()}))
        x.scatter(am.cp200_v, am[col], s=4, alpha=0.35, color=estilo.AZUL, lw=0)
        x.plot([-1, 25], [-1, 25], color=estilo.TINTA, lw=0.8)
        x.set_title(f"{nome}\nviés {st['vies']:+.2f} | RMSE {st['rmse']:.2f} pontos de %")
        x.set_xlabel("CP verdadeiro a 200 kPa (%)")
    ax[0].set_ylabel("CP medido (%)"); ax[0].set_xlim(-1, 22); ax[0].set_ylim(-1, 22)
    fig.tight_layout(); fig.savefig(os.path.join(fig_dir, "F2_medido_x_verdade.png")); plt.close(fig)
    R.append("\n## CP a 200 kPa: ensaio × verdade (pontos de %)\n")
    R.append(pd.DataFrame(linhas).rename(columns={"vies": "viés", "dentro_20pct": "% dentro de ±20%"})
             .to_markdown(index=False) + "\n")
    R.append("\nObs.: 'dentro de ±20%' usa |erro| ≤ 0,2·max(|CP|, 0,5).\n")

    # ---------------- F3: matrizes de confusão J&K
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.6))
    ac_s = matriz(ax[0], am.jk_v, am.jk_simp, "Jennings & Knight — ensaio simples")
    ac_d = matriz(ax[1], am.jk_v, am.jk_dup, "Jennings & Knight — duplo (interpolado em 200 kPa)")
    fig.tight_layout(); fig.savefig(os.path.join(fig_dir, "F3_confusao_jk.png")); plt.close(fig)
    sub = (am.jk_simp < am.jk_v).mean() * 100
    sob = (am.jk_simp > am.jk_v).mean() * 100
    R.append(f"\n## Classe de Jennings & Knight\n\nAcerto: simples {ac_s:.1f}%, duplo {ac_d:.1f}%. "
             f"No simples, {sub:.1f}% das amostras caem numa classe abaixo da verdadeira (contra a segurança) "
             f"e {sob:.1f}% numa acima.\n")

    # ---------------- F4: pico de colapso
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for c in CEN_ORD:
        m = am.cenario == c
        ax[0].scatter(am.sig_esc_nat_v[m], am.sig_pico_v[m], s=5, alpha=0.4, lw=0, color=estilo.CEN_CORES[c],
                      label=CEN_ROT[c])
    ax[0].plot([10, 3000], [10, 3000], color=estilo.TINTA, lw=0.8)
    ax[0].set_xscale("log"); ax[0].set_yscale("log")
    ax[0].set_xlabel("tensão de escoamento na umidade natural (kPa)"); ax[0].set_ylabel("tensão do pico de CP (kPa)")
    ax[0].set_title("(a) o pico de colapso acompanha o escoamento natural"); ax[0].legend(fontsize=7.5, markerscale=2)
    ax[1].scatter(am.sig_pico_v, am.sig_pico_dup, s=5, alpha=0.4, lw=0, color=estilo.AZUL)
    ax[1].plot([10, 3000], [10, 3000], color=estilo.TINTA, lw=0.8)
    ax[1].set_xscale("log"); ax[1].set_yscale("log")
    ax[1].set_xlabel("σ do pico verdadeiro (kPa)"); ax[1].set_ylabel("σ do pico no duplo (estágio de máximo) (kPa)")
    ax[1].set_title("(b) pico achado pelo duplo (limitado aos estágios)")
    fig.tight_layout(); fig.savefig(os.path.join(fig_dir, "F4_pico_colapso.png")); plt.close(fig)
    rpk = np.log10(am.sig_pico_dup / am.sig_pico_v)
    R.append(f"\n## Pico de colapso\n\nσ do pico / σy natural (mediana): "
             f"{(am.sig_pico_v / am.sig_esc_nat_v).median():.2f}. "
             f"O duplo acha o pico dentro de um fator 1,5 em {100 * (rpk.abs() <= np.log10(1.5)).mean():.0f}% "
             f"das amostras; CP máx do duplo / verdadeiro (mediana) = {(am.cp_max_dup / am.cp_max_v).median():.2f}.\n")

    # ---------------- F5: Vargas × tensão de inundação
    es["faixa"] = pd.cut(es.sig_i, [0, 37, 75, 150, 300, 600, 1e4],
                         labels=["≤ 37", "38–75", "76–150", "151–300", "301–600", "> 600"])
    g = es.groupby("faixa", observed=True).agg(n=("i_med", "size"), verd=("vargas_v", "mean"), med=("vargas_med", "mean"),
                                               conc=("vargas_v", lambda s: 0))
    g["conc"] = es.groupby("faixa", observed=True).apply(lambda d: (d.vargas_v == d.vargas_med).mean(),
                                                        include_groups=False)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    xx = np.arange(len(g))
    ax[0].bar(xx - 0.2, 100 * g.verd, 0.38, color=estilo.TINTA, label="verdade in situ")
    ax[0].bar(xx + 0.2, 100 * g.med, 0.38, color=estilo.AZUL, label="ensaio simples")
    ax[0].set_xticks(xx, g.index.astype(str)); ax[0].set_xlabel("tensão de inundação σi (kPa)")
    ax[0].set_ylabel("% colapsível por Vargas (i > 2%)"); ax[0].legend(fontsize=8)
    ax[0].set_title("(a) quanto do banco é colapsível depende de σi"); ax[0].grid(axis="x", visible=False)
    ax[1].scatter(es.i_v, es.i_med, s=4, alpha=0.3, lw=0, color=estilo.AZUL)
    ax[1].axvline(VARGAS_LIMITE, color=estilo.LARANJA, lw=0.8, ls=":"); ax[1].axhline(VARGAS_LIMITE, color=estilo.LARANJA, lw=0.8, ls=":")
    ax[1].plot([-1, 25], [-1, 25], color=estilo.TINTA, lw=0.8); ax[1].set_xlim(-0.5, 12); ax[1].set_ylim(-0.5, 12)
    fp = ((es.i_med > 2) & (es.i_v <= 2)).mean() * 100
    fn = ((es.i_med <= 2) & (es.i_v > 2)).mean() * 100
    ax[1].set_title(f"(b) i de Vargas, todos os simples\nfalso positivo {fp:.1f}% | falso negativo {fn:.1f}%")
    ax[1].set_xlabel("i verdadeiro (%)"); ax[1].set_ylabel("i medido (%)")
    fig.tight_layout(); fig.savefig(os.path.join(fig_dir, "F5_vargas.png")); plt.close(fig)
    gg = g.copy(); gg[["verd", "med", "conc"]] = (100 * gg[["verd", "med", "conc"]]).round(1)
    gg.columns = ["ensaios", "% colapsível (verdade)", "% colapsível (ensaio)", "% concordância"]
    R.append("\n## Critério de Vargas por faixa de tensão de inundação\n\n" + gg.to_markdown() + "\n")
    R.append(f"\nFalso positivo {fp:.1f}% e falso negativo {fn:.1f}% (todos os {len(es)} simples). "
             f"Na tensão de projeto, o duplo concorda com a verdade em "
             f"{100 * (am.vargas_proj_dup == am.vargas_proj_v).mean():.1f}% das amostras.\n")

    # ---------------- F6: triagem por índices (Gibbs) e classificador
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.3))
    tons = plt.get_cmap(estilo.SEQ_AZUL)(np.linspace(0.25, 0.95, 5))
    for k in range(5):
        m = am.jk_v == k
        ax[0].scatter(am.LL[m], am.gd[m], s=5, alpha=0.6, lw=0, color=tons[k], label=JK_NOMES[k])
    LLs = np.linspace(15, 90, 100)
    ax[0].plot(LLs, gibbs_gd_limite(LLs, 2.70), color=estilo.LARANJA, lw=1.6, label="Gibbs: w_sat = LL (Gs = 2,70)")
    ax[0].set_xlabel("LL (%)"); ax[0].set_ylabel("γd (kN/m³)"); ax[0].legend(fontsize=7, markerscale=2)
    ax[0].set_title("(a) plano de Gibbs colorido pela classe J&K verdadeira")
    alvo = am.cp200_v > 2.0
    gibbs = am.gibbs_R > 1
    res = [dict(metodo="Gibbs (R > 1)", **_metr(alvo, gibbs))]
    if not a.sem_ml:
        from sklearn.ensemble import HistGradientBoostingClassifier
        X = am[["gd", "e0", "w", "Sr", "LL", "IP", "finos", "Gs", "z"]].copy()
        X["gibbs_R"] = am.gibbs_R
        tr = am.divisao == "treino"; te = am.divisao == "teste"
        clf = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.06, random_state=0).fit(X[tr], alvo[tr])
        p = clf.predict(X[te])
        res = [dict(metodo="Gibbs (R > 1)", **_metr(alvo[te], gibbs[te])),
               dict(metodo="classificador (índices físicos)", **_metr(alvo[te], pd.Series(p, index=X[te].index)))]
        ax[1].scatter(am.gibbs_R, am.cp200_v, s=4, alpha=0.3, lw=0, color=estilo.AZUL)
        ax[1].axvline(1, color=estilo.LARANJA, lw=0.8); ax[1].axhline(2, color=estilo.CINZA, lw=0.8, ls=":")
        ax[1].set_xlabel("R de Gibbs = w_sat/LL"); ax[1].set_ylabel("CP verdadeiro a 200 kPa (%)")
        ax[1].set_title("(b) Gibbs separa mal: CP depende também de Sr e da cimentação")
    fig.tight_layout(); fig.savefig(os.path.join(fig_dir, "F6_triagem_indices.png")); plt.close(fig)
    R.append("\n## Triagem por índices físicos (alvo: CP verdadeiro a 200 kPa > 2%)\n\n"
             + pd.DataFrame(res).round(1).to_markdown(index=False) + "\n")

    # ---------------- F7: fontes de erro do ensaio
    fig, ax = plt.subplots(1, 3, figsize=(13, 4))
    e_b = am.cp200_dup_bruto - am.cp200_v; e_c = am.cp200_dup_corr - am.cp200_v
    b = np.linspace(-6, 6, 61)
    ax[0].hist(e_b, bins=b, histtype="step", lw=1.6, color=estilo.LARANJA, label=f"sem correção (DP {e_b.std():.2f})")
    ax[0].hist(e_c, bins=b, histtype="step", lw=1.6, color=estilo.AZUL, label=f"gêmeos corrigidos (DP {e_c.std():.2f})")
    ax[0].set_xlabel("erro do CP do duplo a 200 kPa (pontos de %)"); ax[0].legend(fontsize=7.5)
    ax[0].set_title("(a) correção dos gêmeos no assentamento")
    e_s = am.cp200_simp - am.cp200_v
    ax[1].scatter(am.amolg, am.cp_max_dup / am.cp_max_v, s=4, alpha=0.3, lw=0, color=estilo.AZUL)
    qb = pd.cut(am.amolg, np.linspace(0, 0.6, 7))
    md = (am.cp_max_dup / am.cp_max_v).groupby(qb, observed=True).median()
    ax[1].plot([iv.mid for iv in md.index], md.values, "o-", color=estilo.TINTA, lw=1.6, label="mediana")
    ax[1].axhline(1, color=estilo.CINZA, lw=0.8)
    ax[1].set_ylim(0.3, 1.4); ax[1].set_xlabel("grau de amolgamento do bloco"); ax[1].legend(fontsize=7.5)
    ax[1].set_ylabel("CP máx do duplo / CP máx verdadeiro"); ax[1].set_title("(b) amolgamento reduz o pico de colapso")
    ax[2].scatter(am.cp200_dup_corr, am.cp200_simp, s=4, alpha=0.3, lw=0, color=estilo.AZUL)
    ax[2].plot([-1, 25], [-1, 25], color=estilo.TINTA, lw=0.8); ax[2].set_xlim(-1, 20); ax[2].set_ylim(-1, 20)
    rz = (am.cp200_simp / am.cp200_dup_corr.where(am.cp200_dup_corr > 1)).median()
    ax[2].set_xlabel("CP a 200 kPa — duplo corrigido (%)"); ax[2].set_ylabel("CP a 200 kPa — simples (%)")
    ax[2].set_title(f"(c) simples × duplo, ambos medidos\nrazão mediana {rz:.2f} (CP do duplo > 1%)")
    fig.tight_layout(); fig.savefig(os.path.join(fig_dir, "F7_fontes_de_erro.png")); plt.close(fig)
    q = pd.qcut(am.amolg, 4, labels=["1º quartil", "2º", "3º", "4º (mais amolgado)"])
    er = e_s / am.cp200_v.clip(lower=0.5)
    tq = pd.DataFrame({
        "amolgamento médio": am.amolg.groupby(q, observed=True).mean().round(2),
        "CP máx duplo/verdade": (am.cp_max_dup / am.cp_max_v).groupby(q, observed=True).median().round(2),
        "erro CP200 simples, pico < 200 kPa (%)": (100 * er[am.sig_pico_v < 200]).groupby(q, observed=True).median().round(1),
        "erro CP200 simples, pico ≥ 200 kPa (%)": (100 * er[am.sig_pico_v >= 200]).groupby(q, observed=True).median().round(1)})
    R.append("\n## Fontes de erro\n\n"
             f"- Duplo sem correção dos gêmeos: DP do erro {e_b.std():.2f}; com correção: {e_c.std():.2f} pontos de %.\n"
             "- Amolgamento: reduz o pico de colapso e o desloca para tensões menores. Por isso, em 200 kPa, ele "
             "subestima muito o CP quando o pico verdadeiro está abaixo de 200 kPa e quase não erra (ou superestima "
             "um pouco) quando o pico está acima.\n\n" + tq.to_markdown() + "\n")

    with open(os.path.join(a.saida, "resumo.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(R))
    print("\n".join(R))
    print(f"\nFiguras em {fig_dir}/ e tabelas em {a.saida}/resumo.md")


def _metr(y, p):
    y, p = np.asarray(y, bool), np.asarray(p, bool)
    tp, tn = (y & p).sum(), (~y & ~p).sum()
    fp, fn = (~y & p).sum(), (y & ~p).sum()
    return dict(acerto=100 * (tp + tn) / len(y), sensibilidade=100 * tp / max(tp + fn, 1),
                especificidade=100 * tn / max(tn + fp, 1), falso_positivo=100 * fp / len(y),
                falso_negativo=100 * fn / len(y))


if __name__ == "__main__":
    main()
