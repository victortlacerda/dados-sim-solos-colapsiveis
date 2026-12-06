"""Verificações físicas e de consistência do gerador (python -m pytest testes -q)."""
import numpy as np
import pytest

from edo_sim.indices import sortear_solo, CENARIOS
from edo_sim.modelo import (e_natural, e_inundada, e_simples, e_icl, burland_e100_cc, cp_verdadeiro,
                            pico_colapso)
from edo_sim.criterios import classe_jk, classe_astm, vargas_colapsivel, gibbs_R, gibbs_gd_limite
from edo_sim.amostra import gerar_amostra, cp_real

SIG = np.logspace(0.3, np.log10(3200), 400)


def solos(n=300):
    return [sortear_solo(np.random.default_rng(i)) for i in range(n)]


def test_burland_valores_publicados():
    # Iv = 0 em 100 kPa e Iv = −1 em 1000 kPa (definição do índice de vazios)
    e100, cc = burland_e100_cc(1.5)
    assert e_icl(100, 1.5) == pytest.approx(e100, abs=2e-3)
    assert e_icl(1000, 1.5) == pytest.approx(e100 - cc, abs=2e-3)


def test_curvas_monotonicas():
    for s in solos():
        assert np.all(np.diff(e_natural(SIG, s)) <= 1e-9)
        assert np.all(np.diff(e_inundada(SIG, s)) <= 1e-9)


def test_inundada_abaixo_da_natural_acima_de_poucos_kPa():
    for s in solos():
        if s.dexp == 0:
            # tolerância de 1,5e-3 em e (< 0,1% de CP): efeito do max suave usado para evitar quina na curva
            assert np.all(e_inundada(SIG[SIG > 10], s) <= e_natural(SIG[SIG > 10], s) + 1.5e-3)


def test_pico_de_colapso_e_convergencia():
    """O CP sobe, tem um máximo e cai: em tensão muito alta as curvas se aproximam."""
    for s in solos():
        sp, cpm = pico_colapso(s)
        if cpm > 2 and sp < 600:
            assert cp_verdadeiro(20 * sp, s) < 0.7 * cpm
            assert cp_verdadeiro(sp / 20, s) < 0.7 * cpm


def test_seco_e_poroso_colapsa_mais():
    from edo_sim.modelo import Solo
    s = sortear_solo(np.random.default_rng(5), "areia_argilosa_porosa")
    seco = s.copia(Sr=0.2, sy_n=s.sy_s * 4)
    umido = s.copia(Sr=0.9, sy_n=s.sy_s * 1.2)
    assert cp_verdadeiro(200, seco) > cp_verdadeiro(200, umido)


def test_simples_igual_duplo_com_k1():
    """Com k_cam = 1 e saturação completa, o colapso do simples é a distância entre as curvas (J&K)."""
    for s in solos(50):
        s1 = s.copia(k_cam=1.0)
        cp_s, _ = cp_real(s1, 200.0)
        assert cp_s == pytest.approx(float(cp_verdadeiro(200.0, s1)), abs=1e-9)


def test_simples_continua_e_converge():
    s = sortear_solo(np.random.default_rng(11), "argila_porosa")
    e, ea, ed = e_simples(SIG, s, 200.0)
    alto = SIG > 3000
    assert np.allclose(e[alto], e_inundada(SIG[alto], s), atol=0.02)
    assert ea >= ed


def test_classes_jennings_knight_e_astm():
    assert list(classe_jk([0.5, 1.0, 3, 5.0, 7, 10.0, 15, 20.0, 25])) == [0, 0, 1, 1, 2, 2, 3, 3, 4]
    assert list(classe_astm([0.0, 1.5, 4, 8, 12])) == [0, 1, 2, 3, 4]
    assert list(vargas_colapsivel([1.9, 2.0, 2.1])) == [False, False, True]


def test_gibbs():
    # w_sat = e0/Gs = LL → R = 1 e γd no limite
    Gs, LL = 2.7, 40.0
    e0 = Gs * LL / 100
    assert gibbs_R(e0, Gs, LL) == pytest.approx(1.0)
    assert gibbs_gd_limite(LL, Gs) == pytest.approx(Gs * 9.81 / (1 + e0))


def test_ensaio_sem_ruido_reproduz_verdade():
    for i in range(30):
        a = gerar_amostra(2026, i, ruido=False)
        L = a["linha"]
        assert L["cp200_simp"] == pytest.approx(L["cp200_v"], abs=1e-6)
        s = a["solo"]
        assert np.allclose(a["duplo"]["N"]["e"], e_natural(a["duplo"]["sig"], s), atol=1e-9)
        assert np.allclose(a["duplo"]["I"]["e"], e_inundada(a["duplo"]["sig"], s), atol=1e-9)


def test_reprodutivel():
    a, b = gerar_amostra(7, 3), gerar_amostra(7, 3)
    assert a["linha"]["cp200_simp"] == b["linha"]["cp200_simp"]


def test_indices_coerentes():
    for s in solos():
        assert 0 < s.Sr <= 1 and s.e0 > 0.3 and s.IP <= s.LL
        assert s.sy_n > s.sy_s
        assert s.w == pytest.approx(s.Sr * s.e0 / s.Gs)
    assert sum(c[0] for c in CENARIOS.values()) == pytest.approx(1.0)
