"""Gera uma amostra completa: solo verdadeiro, ensaio duplo, ensaios simples, rótulos e medidas."""
import numpy as np

from .indices import sortear_solo
from .modelo import (e_natural, e_inundada, e_simples, cp_verdadeiro, i_vargas_verdadeiro,
                     pico_colapso, tensao_escoamento)
from .ensaio import SERIES, EXTRAS, TEMPOS_MIN, sortear_equip, ensaio_duplo, ensaio_simples
from .criterios import classe_jk, classe_astm, vargas_colapsivel, gibbs_R, cp_interp


def rng_amostra(semente, id_):
    return np.random.default_rng(np.random.SeedSequence([semente, id_]))


def cp_real(solo, sig_i):
    """Colapso REAL se o solo in situ, carregado a sig_i na umidade natural, for inundado (caminho do simples,
    sem amolgamento, sem erros de ensaio). É o rótulo principal."""
    _, ea, ed = e_simples(np.array([sig_i]), solo, sig_i, 0.0)
    return 100 * (ea - ed) / (1 + solo.e0), 100 * (ea - ed) / (1 + ea)


def gerar_amostra(semente, id_, ruido=True, cenario=None):
    rng = rng_amostra(semente, id_)
    solo = sortear_solo(rng, cenario)
    eq = sortear_equip(rng)
    serie_nome = "A" if rng.random() < 0.6 else "B"
    serie = SERIES[serie_nome]
    amolg = float(np.clip(rng.beta(1.5, 7.0), 0, 0.7)) if ruido else 0.0
    hetero = rng.uniform(0.008, 0.035)

    dup = ensaio_duplo(solo, serie, eq, rng, amolg, hetero, ruido)

    # tensões dos ensaios simples
    sigs = [200.0]
    if rng.random() < 0.6:
        sigs.append(float(round(solo.sig_proj)))
    for s in EXTRAS:
        if rng.random() < 0.25 and s not in sigs:
            sigs.append(float(s))
    simples = [ensaio_simples(solo, serie, s, eq, rng, amolg, hetero, ruido) for s in sigs]

    # ---------------- rótulos verdadeiros (solo in situ)
    sig_pico, cp_max = pico_colapso(solo)
    cp200_v, i200_v = cp_real(solo, 200.0)
    cpP_v, iP_v = cp_real(solo, solo.sig_proj)
    fino = np.logspace(0, np.log10(3200), 600)
    lab = dict(
        cp200_v=cp200_v, i200_v=i200_v,
        cp200_dup_v=float(cp_verdadeiro(200.0, solo)),           # hipótese do duplo, sem erros
        cp_proj_v=cpP_v, i_proj_v=iP_v,
        cp_max_v=cp_max, sig_pico_v=sig_pico,
        jk_v=int(classe_jk(cp200_v)), astm_v=int(classe_astm(cp200_v)),
        vargas200_v=bool(vargas_colapsivel(i200_v)), vargas_proj_v=bool(vargas_colapsivel(iP_v)),
        sig_esc_nat_v=tensao_escoamento(fino, e_natural(fino, solo)),
        sig_esc_inund_v=tensao_escoamento(fino, e_inundada(fino, solo)),
    )

    # ---------------- medidas do duplo
    sig = dup["sig"]
    eN, eI = dup["N"]["e"], dup["I"]["e"]
    e0N = dup["N"]["L"].e0m
    desloc = eN[0] - dup["I"]["e_pre"]                           # correção dos gêmeos no assentamento
    cp_bruto = 100 * (eN - eI) / (1 + e0N)
    cp_corr = 100 * (eN - (eI + desloc)) / (1 + e0N)
    i_corr = 100 * (eN - (eI + desloc)) / (1 + eN)
    k = sig > 5.0
    med = dict(
        e0_med=e0N, e0_med_inund=dup["I"]["L"].e0m, corr_gemeos=desloc,
        cp200_dup_bruto=cp_interp(sig[k], cp_bruto[k], 200), cp200_dup_corr=cp_interp(sig[k], cp_corr[k], 200),
        i_proj_dup=cp_interp(sig[k], i_corr[k], solo.sig_proj),
        cp_max_dup=float(cp_corr[k].max()), sig_pico_dup=float(sig[k][np.argmax(cp_corr[k])]),
    )
    med["jk_dup"] = int(classe_jk(med["cp200_dup_corr"]))
    med["vargas_proj_dup"] = bool(vargas_colapsivel(med["i_proj_dup"]))

    s200 = simples[0]
    cp200_s = 100 * (s200["e_antes"] - s200["e_depois"]) / (1 + s200["L"].e0m)
    i200_s = 100 * (s200["e_antes"] - s200["e_depois"]) / (1 + s200["e_antes"])
    med.update(cp200_simp=cp200_s, i200_simp=i200_s, jk_simp=int(classe_jk(cp200_s)),
               astm_simp=int(classe_astm(cp200_s)), vargas200_simp=bool(vargas_colapsivel(i200_s)))

    linha = dict(id=id_, serie=serie_nome, amolg=amolg, hetero=hetero, **{f"eq_{k}": v for k, v in vars(eq).items()},
                 **solo.dict(), gibbs_R=float(gibbs_R(solo.e0, solo.Gs, solo.LL)), **lab, **med)

    # ---------------- tabela de ensaios simples (um por linha)
    tab_s = []
    for s in simples:
        cp_m = 100 * (s["e_antes"] - s["e_depois"]) / (1 + s["L"].e0m)
        i_m = 100 * (s["e_antes"] - s["e_depois"]) / (1 + s["e_antes"])
        cpv, iv = cp_real(solo, s["sig_i"])
        tab_s.append(dict(id=id_, sig_i=s["sig_i"], de_proj=bool(abs(s["sig_i"] - round(solo.sig_proj)) < 0.5),
                          cp_med=cp_m, i_med=i_m, cp_v=cpv, i_v=iv,
                          cp_dup_v=float(cp_verdadeiro(s["sig_i"], solo)),
                          cp_dup_med=cp_interp(sig[k], cp_corr[k], s["sig_i"]),
                          vargas_med=bool(vargas_colapsivel(i_m)), vargas_v=bool(vargas_colapsivel(iv)),
                          amolg_cp=s["amolg"], sat_inc=s["sat_inc"]))

    # ---------------- leituras (formato longo, como sai do laboratório)
    leit = []

    def _add(ens, sigs, d, e, ev, cond):
        for j, (a, b, c, v, cd) in enumerate(zip(sigs, d, e, ev, cond)):
            leit.append(dict(id=id_, ensaio=ens, estagio=j, sig_kPa=a, condicao=cd, leitura_mm=b, e_med=c,
                             e_verd_cp=v))

    n = len(sig)
    _add("duplo_natural", sig, dup["N"]["d"], eN, dup["N"]["e_verd"], ["natural"] * n)
    _add("duplo_inundado", sig, dup["I"]["d"], eI, dup["I"]["e_verd"], ["inundado"] * n)
    tempo = []
    for s in simples:
        nome = f"simples_{s['sig_i']:g}"
        cond = ["natural" if j < s["k_i"] else "inundado" for j in range(len(s["sig"]))]
        _add(nome, s["sig"], s["d"], s["e"], s["e_verd"], cond)
        for t, dd, ee in zip(TEMPOS_MIN, s["d_t"], s["e_t"]):
            tempo.append(dict(id=id_, ensaio=nome, sig_kPa=s["sig_i"], t_min=t, leitura_mm=dd, e_med=ee))

    return dict(solo=solo, eq=eq, duplo=dup, simples=simples, linha=linha, tab_simples=tab_s,
                leituras=leit, tempo=tempo)
