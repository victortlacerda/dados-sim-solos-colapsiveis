"""Gera UMA amostra e desenha o ensaio duplo, os simples e o potencial de colapso.

Uso: python exemplo.py --id 10 [--semente 2026] [--sem-ruido] [--cenario argila_porosa]
Saída: saida/exemplo_amostra.png e saida/exemplo_estagios.csv
"""
import argparse
import os

import numpy as np
import pandas as pd

from edo_sim.amostra import gerar_amostra
from edo_sim.modelo import e_natural, e_inundada, e_icl, cp_verdadeiro
from edo_sim.criterios import JK_NOMES, JK_LIMITES, VARGAS_LIMITE
from edo_sim.ensaio import TEMPOS_MIN
from edo_sim import estilo
import matplotlib.pyplot as plt


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", type=int, default=10)
    ap.add_argument("--semente", type=int, default=2026)
    ap.add_argument("--sem-ruido", action="store_true", help="ensaio ideal (sem erros), para conferir o modelo")
    ap.add_argument("--cenario", default=None)
    ap.add_argument("--saida", default="saida")
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    estilo.aplicar()

    am = gerar_amostra(a.semente, a.id, ruido=not a.sem_ruido, cenario=a.cenario)
    s, L, dup = am["solo"], am["linha"], am["duplo"]

    print(f"\nAmostra {a.id} — cenário {s.cenario}, profundidade {s.z:.1f} m")
    print(f"  Gs {s.Gs:.2f} | finos {s.finos:.0f}% | LL {s.LL:.0f}% | IP {s.IP:.0f}% | e0 {s.e0:.3f} "
          f"| w {100 * s.w:.1f}% | Sr {100 * s.Sr:.0f}% | γd {s.gd:.1f} kN/m³ | σv0 {s.sv0:.0f} kPa | σproj {s.sig_proj:.0f} kPa")
    print(f"  escoamento verdadeiro: natural {L['sig_esc_nat_v']:.0f} kPa | inundado {L['sig_esc_inund_v']:.0f} kPa")
    print(f"  CP a 200 kPa  verdade {L['cp200_v']:.2f}% ({JK_NOMES[L['jk_v']]}) | simples {L['cp200_simp']:.2f}% "
          f"| duplo corrigido {L['cp200_dup_corr']:.2f}% | duplo sem correção {L['cp200_dup_bruto']:.2f}%")
    print(f"  pico de colapso: {L['cp_max_v']:.2f}% em {L['sig_pico_v']:.0f} kPa (verdade) | "
          f"{L['cp_max_dup']:.2f}% em {L['sig_pico_dup']:.0f} kPa (duplo)")
    print(f"  Vargas na tensão de projeto: i = {L['i_proj_v']:.2f}% (verdade) / {L['i_proj_dup']:.2f}% (duplo) "
          f"→ {'COLAPSÍVEL' if L['vargas_proj_v'] else 'não colapsível'} (limite {VARGAS_LIMITE:.0f}%)")
    print(f"  Gibbs R = {L['gibbs_R']:.2f} ({'colapsível' if L['gibbs_R'] > 1 else 'não colapsível'})")
    print("\n  Ensaios simples:")
    print(pd.DataFrame(am["tab_simples"])[["sig_i", "cp_med", "cp_v", "i_med", "i_v", "vargas_med"]]
          .round(2).to_string(index=False))

    fig, ax = plt.subplots(1, 3, figsize=(14, 4.6), gridspec_kw=dict(width_ratios=[1.25, 1.1, 0.9]))
    sf = np.logspace(0.5, np.log10(2000), 300)

    # (a) e × log σ
    x = ax[0]
    x.plot(sf, e_icl(sf, s.eL), ":", color=estilo.CINZA, lw=1.1, label="ICL de Burland (reconstituído)")
    x.plot(sf, e_natural(sf, s), color=estilo.AZUL, lw=0.9, alpha=0.45)
    x.plot(sf, e_inundada(sf, s), color=estilo.LARANJA, lw=0.9, alpha=0.45)
    x.plot(dup["sig"], dup["N"]["e"], "o-", color=estilo.AZUL, label="duplo — umidade natural")
    x.plot(dup["sig"], dup["I"]["e"] + L["corr_gemeos"], "s-", color=estilo.LARANJA, label="duplo — inundado (corrigido)")
    for k, sm in enumerate(am["simples"]):
        sg, e = sm["sig"], sm["e"]
        ki = sm["k_i"]
        x.plot(sg[: ki + 1], np.r_[e[:ki], sm["e_antes"]], "--", color=estilo.AQUA, lw=1.0)
        x.plot([sm["sig_i"], sm["sig_i"]], [sm["e_antes"], sm["e_depois"]], color=estilo.AQUA, lw=2.2,
               label="simples — colapso na inundação" if k == 0 else None)
        x.plot(sg[ki:], e[ki:], "--", color=estilo.AQUA, lw=1.0)
    x.set_xscale("log"); x.set_xlabel("tensão vertical σv (kPa)"); x.set_ylabel("índice de vazios e")
    x.set_title("(a) curvas e × log σ  (linhas finas = verdade in situ)")
    x.legend(fontsize=7.5, loc="lower left")

    # (b) CP × σ
    x = ax[1]
    for j, (lo, hi) in enumerate(zip([0] + JK_LIMITES, JK_LIMITES + [40])):
        x.axhspan(lo, hi, color=estilo.AZUL, alpha=0.03 + 0.035 * j, lw=0)
    x.axhline(VARGAS_LIMITE, color=estilo.LARANJA, lw=0.8, ls=":")
    x.plot(sf, cp_verdadeiro(sf, s), color=estilo.TINTA, lw=1.0, label="verdade (diferença das curvas)")
    k = dup["sig"] > 5
    cpd = 100 * (dup["N"]["e"] - (dup["I"]["e"] + L["corr_gemeos"])) / (1 + L["e0_med"])
    x.plot(dup["sig"][k], cpd[k], "o-", color=estilo.AZUL, label="duplo (corrigido)")
    ts = pd.DataFrame(am["tab_simples"])
    x.plot(ts.sig_i, ts.cp_med, "D", color=estilo.AQUA, ms=7, label="simples (medido)")
    x.plot(ts.sig_i, ts.cp_v, "x", color=estilo.TINTA, ms=7, label="simples (verdade in situ)")
    x.axvline(s.sig_proj, color=estilo.CINZA, lw=0.8, ls="--")
    x.text(s.sig_proj, 0.3, " σ projeto", fontsize=7, color=estilo.CINZA)
    x.set_xscale("log"); x.set_xlabel("tensão vertical σv (kPa)"); x.set_ylabel("CP = Δe/(1+e0)  (%)")
    top = max(6.0, 1.25 * max(cpd[k].max(), ts.cp_med.max(), L["cp_max_v"]))
    x.set_ylim(min(-0.5, cpd[k].min() - 0.3), top)
    for lo, nome in zip([0] + JK_LIMITES, JK_NOMES):
        if lo + 0.2 < top:
            x.text(1.01, lo + 0.15, nome, fontsize=6.5, color="#555",
                   transform=x.get_yaxis_transform())
    x.set_title("(b) CP × σ: faixas de Jennings & Knight; pontilhado = 2% (Vargas)")
    x.legend(fontsize=7.5, loc="upper left")

    # (c) tempo na inundação (simples a 200 kPa)
    x = ax[2]
    sm = am["simples"][0]
    x.plot(TEMPOS_MIN, sm["d_t"], "o-", color=estilo.AQUA, ms=4, label="após inundar")
    x.axhline(sm["L"].eq.H0 * (sm["L"].e0m - sm["e_antes"]) / (1 + sm["L"].e0m),
              color=estilo.AZUL, ls="--", lw=1, label="fim do estágio natural (antes de inundar)")
    x.legend(fontsize=7.5, loc="lower left")
    x.set_xscale("log"); x.invert_yaxis()
    x.set_xlabel("tempo após a inundação (min)"); x.set_ylabel("deslocamento acumulado (mm)")
    x.set_title(f"(c) simples em {sm['sig_i']:g} kPa: leitura × tempo")
    fig.suptitle(f"Amostra {a.id} — {s.cenario.replace('_', ' ')} | e0 = {s.e0:.2f}, Sr = {100 * s.Sr:.0f}%, "
                 f"LL = {s.LL:.0f}% | CP200 = {L['cp200_v']:.1f}% ({JK_NOMES[L['jk_v']]})", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(os.path.join(a.saida, "exemplo_amostra.png"))
    pd.DataFrame(am["leituras"]).to_csv(os.path.join(a.saida, "exemplo_estagios.csv"), sep=";", decimal=",",
                                        index=False, float_format="%.5g")
    print(f"\nFigura: {a.saida}/exemplo_amostra.png | estágios: {a.saida}/exemplo_estagios.csv")


if __name__ == "__main__":
    main()
