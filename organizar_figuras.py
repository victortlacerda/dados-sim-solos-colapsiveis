"""Copia as figuras geradas pelos scripts para figuras/ com a numeração do artigo."""
import os, shutil

AQUI = os.path.dirname(os.path.abspath(__file__))
MAPA = [
    ('saida/exemplo_amostra.png', 'Fig01_exemplo_amostra.png'),
    ('saida/figuras/F2_medido_x_verdade.png', 'Fig02_medido_x_verdade.png'),
    ('saida/figuras/F3_confusao_jk.png', 'Fig03_confusao_jk.png'),
    ('saida/figuras/F5_vargas.png', 'Fig04_vargas.png'),
    ('saida/figuras/F6_triagem_indices.png', 'Fig05_triagem_indices.png'),
    ('saida/figuras/P1_publicado_x_modelo.png', 'Fig06_publicado_x_modelo.png'),
    ('saida/figuras/F1_distribuicao_cp.png', 'Fig07_distribuicao_cp.png'),
    ('saida/figuras/F4_pico_colapso.png', 'Fig08_pico_colapso.png'),
    ('saida/figuras/F7_fontes_de_erro.png', 'Fig09_fontes_de_erro.png'),
    ('saida/figuras/P2_curvas_cp_sigma.png', 'Fig10_curvas_cp_sigma.png'),
]

for src, nome in MAPA:
    s = os.path.join(AQUI, *src.split('/'))
    if os.path.exists(s):
        shutil.copy2(s, os.path.join(AQUI, 'figuras', nome))
        print('ok ', nome)
    else:
        print('falta', src)
