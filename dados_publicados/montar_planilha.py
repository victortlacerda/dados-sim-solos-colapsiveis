"""Monta as tabelas de dados PUBLICADOS de colapso em solos brasileiros (transcritas das fontes).

Regras:
- só entram números que aparecem em TABELA ou no texto da fonte; nada lido de gráfico;
- valores calculados por mim a partir dos publicados ficam marcados em `derivado`;
- `confianca`: alta (tabela clara), media (tabela com ambiguidade ou dado de outra tabela/horizonte),
  baixa (cabeçalho ambíguo, valor suspeito ou só descrito no texto).
A transcrição foi feita por leitura automática dos PDFs: CONFERIR NO ORIGINAL antes de publicar.

Saídas (';' e vírgula decimal):
  colapso_publicado.csv     um ensaio (CP numa tensão) por linha, com índices físicos quando há
  escoamento_publicado.csv  tensão de escoamento natural × inundada (ou × sucção)
"""
import os

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
G = 9.81
NAN = np.nan

FONTES = {
    "RL2004": "Rodrigues, R.A. & Lollo, J.A. (2004). O colapso de um solo arenoso inundado com esgoto doméstico. "
              "Geotecnia (SPG), n. 101, p. 41–59. Tabelas 1 e 4.",
    "UFRB2020": "TCC UFRB (2020). Avaliação do potencial de colapsibilidade de solos do estado da Bahia através de "
                "métodos diretos e indiretos. Tabelas 3.2, 3.3, 4.1, 4.2 e 4.4.",
    "BOS2017": "Bossonaro, G.D. (2017). Avaliação do potencial de colapso do solo por meio de um estudo de caso "
               "localizado na Quadra 107 Norte em Palmas-TO. TCC, ULBRA. Tabelas 4, 8 e 9.",
    "PAD2014": "Padilha, A.C.C. (2014). O efeito do fluido de inundação no colapso do solo superficial da região de "
               "Londrina/PR. Dissertação, UEL. Tabelas 4.1, 5.12 e 5.14.",
    "SIL2006": "Silva, J.D. (2006). Estudo da colapsibilidade da argila porosa de Brasília pelo fluxo de "
               "contaminantes. Dissertação, UnB (G.DM-146/06). Tabelas 4.1, 4.2, 4.7, 4.8 e 4.10.",
    "PIR2017": "Pires, A.C.G., Alelvan, G.M. & Rebelo, K.M.W. (2017). Study of the collapsible potential of the "
               "lateritic soil of the city of Uberlândia (MG). Proc. 19th ICSMGE, Seoul, p. 373–376. Tabela 2.",
    "OG2025": "Oliveira, E.A.S. & Garcia, J.R. (2025). Numerical and experimental analysis of shallow foundations on "
              "tropical climate soil using Mohr-Coulomb cap model. Soils and Rocks 48(2), e2025004724. Texto e Tabela 1.",
    "BR2013": "Bianchi, L.H. & Ramos, M.S. (2013). Correlações com parâmetros de colapsibilidade (TCC, UTFPR, "
              "CT_EPC_2013_1_01). Tabelas 8 e 9.",
    "SEH2022": "Silva, M.A., Espíndola, M.S. & Higashi, R.A.R. (2022). Susceptibilidade ao colapso de areias "
               "podzolizadas no leste do estado de Santa Catarina. Geociências (UNESP) 41(3), 605–616. Tabelas 2, 3, 5 e 6.",
    "PET": "Fucale (2000) e Silva (2003), Petrolina-PE, apud Silva, L.F. (2022). Solos colapsíveis no semiárido "
           "brasileiro: uma visão panorâmica. Dissertação, UFPE. Tabela 13.",
    "FAL2026": "Falcão et al. (2026), Geotech. Geol. Eng., apud Barboza et al. (2026), ICAISSE 2026, Delft "
               "(artigo 228). Tabela 1 e texto.",
    "CAS2016": "Castro, A.P.A. (2016). Influência da compactação no colapso de um solo arenoso. Dissertação, "
               "UNESP Bauru. Tabelas 3 e 5 (dados de Fagundes, 2014).",
}

URLS = {
    "RL2004": "https://impactum-journals.uc.pt/geotecnia/article/download/10186/7423",
    "UFRB2020": "https://ri.ufrb.edu.br/bitstream/123456789/3030/1/Avaliacao_Potencial_Colapsibilidade_Tcc_2020.pdf",
    "BOS2017": "https://ulbra-to.br/bibliotecadigital/uploads/document5d7255426b435.pdf",
    "PAD2014": "https://repositorio.uel.br/bitstreams/a683431c-3444-4303-a192-ad27b9c7e4b8/download",
    "SIL2006": "https://repositorio.unb.br/jspui/bitstream/10482/2405/1/2006_James%20Dean%20da%20Silva.pdf",
    "PIR2017": "https://www.issmge.org/uploads/publications/1/45/06-technical-committee-01-tc101-21.pdf",
    "OG2025": "https://www.scielo.br/j/soiroc/a/WfNz8B6vh99H6XWYF4zMSrn/?lang=en",
    "BR2013": "https://repositorio.utfpr.edu.br/jspui/bitstream/1/8391/2/CT_EPC_2013_1_01.pdf",
    "SEH2022": "https://www.periodicos.rc.biblioteca.unesp.br/index.php/geociencias/article/download/16291/12626",
    "PET": "https://attena.ufpe.br/bitstream/123456789/47283/1/DISSERTA%c3%87%c3%83O%20Larissa%20Ferreira%20Gomes%20de%20Ara%c3%bajo.pdf",
    "FAL2026": "https://www.issmge.org/uploads/publications/142/143/ICAISSE2026-228.pdf",
    "CAS2016": "https://repositorio.unesp.br/bitstreams/4cea68fd-3336-4561-a8c7-1de573af5550/download",
}

COLS = ["fonte", "local", "uf", "cenario_proximo", "amostra", "prof_m", "e0", "w_pct", "Sr_pct", "gd_kNm3", "Gs",
        "LL", "IP", "finos_pct", "ensaio", "sig_i_kPa", "CP_pct", "medida", "derivado", "confianca", "obs"]
L = []


def add(**k):
    L.append({c: k.get(c, NAN) for c in COLS})


# ---------------- Ilha Solteira (Rodrigues & Lollo 2004): Tab. 1 (índices) e Tab. 4 (simples 200 kPa, água)
tab1 = {("A", 1): (1.43, 2.68, 9.2, 0.88, 28.0, 27, 8, 24.7, 10.1), ("A", 2): (1.40, 2.70, 10.6, 0.92, 30.9, 28, 9, 24.6, 10.3),
        ("A", 3): (1.54, 2.72, 10.5, 0.77, 37.1, 28, 12, 24.2, 9.7), ("A", 4): (1.50, 2.71, 12.2, 0.81, 40.9, 27, 12, 24.3, 10.3),
        ("B", 1): (1.42, 2.72, 8.2, 0.92, 24.4, 27, 11, 24.5, 8.7), ("B", 2): (1.41, 2.71, 10.2, 0.91, 30.3, 20, 16, 24.8, 9.4),
        ("B", 3): (1.47, 2.72, 11.6, 0.85, 37.2, 24, 16, 24.3, 9.1), ("B", 4): (1.47, 2.72, 10.7, 0.85, 34.3, 22, 21, 24.2, 9.4)}
tab4 = {("A", 1): 8.28, ("A", 2): 9.74, ("A", 3): 5.36, ("A", 4): 5.68,
        ("B", 1): 8.99, ("B", 2): 9.54, ("B", 3): 4.52, ("B", 4): 5.94}
for (s, z), (rd, gs, w, e, sr, arg, sil, ll, ip) in tab1.items():
    add(fonte="RL2004", local="Ilha Solteira", uf="SP", cenario_proximo="areia_argilosa_porosa", amostra=f"solo {s}",
        prof_m=z, e0=e, w_pct=w, Sr_pct=sr, gd_kNm3=round(rd * G, 2), Gs=gs, LL=ll, IP=ip, finos_pct=arg + sil,
        ensaio="simples", sig_i_kPa=200, CP_pct=tab4[(s, z)], medida="I = ΔH/H antes da inundação (≈ i de Vargas)",
        derivado="gd = ρd·9,81; finos = argila+silte", confianca="alta",
        obs="índices da Tab.1; w e ei do corpo de prova na Tab.4 diferem um pouco")

# ---------------- Bahia (UFRB 2020): Tab. 4.1, 4.2, 4.4 (simples 200 kPa)
for am, loc, z, e, w, sr, gd, gs_kn, ll, ip, fin, cp in [
        ("CAZ intermediária", "Cruz das Almas", 0.925, 0.60, 4.41, 18.65, 15.49, 24.72, 24, 6, 40, 9.10),
        ("CAZ abaixo", "Cruz das Almas", 1.55, 0.77, 9.58, 32.61, 14.53, 25.72, 33, 9, 59, 7.70),
        ("CHAPADA intermediária", "Morro do Chapéu", 0.915, 0.78, 2.23, 7.20, 13.89, 24.70, 26, 7, 50, 8.80),
        ("CHAPADA abaixo", "Morro do Chapéu", 1.575, 1.01, 5.06, 12.72, 12.37, 24.83, 27, 8, 56, 17.30)]:
    add(fonte="UFRB2020", local=loc, uf="BA", cenario_proximo="areia_argilosa_porosa", amostra=am, prof_m=z, e0=e,
        w_pct=w, Sr_pct=sr, gd_kNm3=gd, Gs=round(gs_kn / G, 3), LL=ll, IP=ip, finos_pct=fin, ensaio="simples",
        sig_i_kPa=200, CP_pct=cp, medida="PC (Δe; base 1+ei ou 1+e0 não confirmada)",
        derivado="prof = meio do intervalo; Gs = γs/9,81; finos do horizonte mais próximo", confianca="media",
        obs="granulometria por horizonte, não por amostra")

# ---------------- Palmas-TO, Quadra 107 Norte (Bossonaro 2017): Tab. 4, 8, 9 (simples 200 kPa)
for am, e, w, sr, rd, gs, ll, ip, fin, cp in [("amostra 1", 0.911, 6.90, 20.04, 1.384, 2.572, 24.95, 9.71, 21.5, 5.43),
                                              ("amostra 2", 0.979, 8.00, 21.86, 1.352, 2.625, 23.36, 9.26, 31.4, 5.45)]:
    add(fonte="BOS2017", local="Palmas", uf="TO", cenario_proximo="areia_argilosa_porosa", amostra=am, prof_m=1.0,
        e0=e, w_pct=w, Sr_pct=sr, gd_kNm3=round(rd * G, 2), Gs=gs, LL=ll, IP=ip, finos_pct=fin, ensaio="simples",
        sig_i_kPa=200, CP_pct=cp, medida="CP Jennings & Knight (1975)", derivado="gd = ρd·9,81",
        confianca="media", obs="Gs da Tab.4 difere do texto (2,646/2,675)")

# ---------------- Londrina (Padilha 2014): Tab. 5.12 (antes da inundação) e 5.14 (simples, água)
for s, w, rd, e, sr, cp in [(25, 35.89, 1.02, 1.95, 55.27, 1.8), (50, 31.00, 0.96, 2.13, 43.75, 6.7),
                            (100, 31.40, 1.00, 1.99, 47.34, 4.0)]:
    add(fonte="PAD2014", local="Londrina (CEEG/UEL)", uf="PR", cenario_proximo="argila_porosa", amostra=f"simples {s}",
        e0=e, w_pct=w, Sr_pct=sr, gd_kNm3=round(rd * G, 2), Gs=3.05, LL=56.5, IP=14.3, finos_pct=88, ensaio="simples",
        sig_i_kPa=s, CP_pct=cp, medida="CP (mesmo valor nas três classificações)",
        derivado="Gs, LL, IP e finos do poço 9 (Tab. 4.1, outra fonte); gd = ρd·9,81", confianca="media",
        obs="profundidade não informada por corpo de prova (camada superficial < 7 m)")

# ---------------- Brasília (Silva 2006): Tab. 4.1, 4.2, 4.7 (simples 50 kPa, água), 4.8/4.10 (duplo, água)
add(fonte="SIL2006", local="Brasília (argila porosa)", uf="DF", cenario_proximo="argila_porosa", amostra="simples água",
    e0=1.57, w_pct=25.59, Sr_pct=43.58, Gs=2.67, LL=39, IP=8, finos_pct=44.6, ensaio="simples", sig_i_kPa=50,
    CP_pct=4.07, medida="i de Vargas", derivado="finos = silte+argila com defloculante", confianca="alta")
add(fonte="SIL2006", local="Brasília (argila porosa)", uf="DF", cenario_proximo="argila_porosa", amostra="duplo água",
    e0=1.61, w_pct=22.93, Sr_pct=37.91, Gs=2.67, LL=39, IP=8, finos_pct=44.6, ensaio="duplo", sig_i_kPa=50,
    CP_pct=round(100 * 0.10 / (1 + 1.61), 2), medida="Δe = 0,10 em 50 kPa (Tab. 4.10)",
    derivado="CP = Δe/(1+e0) calculado por mim", confianca="media")

# ---------------- Uberlândia
add(fonte="PIR2017", local="Uberlândia", uf="MG", cenario_proximo="argila_porosa", amostra="P1", prof_m=1.0,
    e0=2.97, w_pct=25.43, Sr_pct=33, gd_kNm3=round(0.960 * G, 2), Gs=3.814, ensaio="simples", sig_i_kPa=200,
    CP_pct=9.7, medida="i de Vargas (média de duplicata)", derivado="gd = ρd·9,81", confianca="baixa",
    obs="ρs = 3,814 g/cm³ é muito alto (possível erro na fonte); e0, w e Sr são coerentes com ele")
add(fonte="OG2025", local="Uberlândia (CEMSF-UFU)", uf="MG", cenario_proximo="areia_argilosa_porosa",
    amostra="1 m", prof_m=1.0, e0=0.94, w_pct=9, ensaio="duplo", sig_i_kPa=200, CP_pct=11,
    medida="CP Jennings & Knight, curvas com w = 9% e 16%", confianca="baixa",
    obs="SC-SM; 'CP = 11' sem decimais; não fica claro se a curva de 16% é a inundada")

# ---------------- UTFPR 2013 (Bianchi & Ramos): Tab. 8 (grupos G1–G4; e0 de cada corpo de prova) e Tab. 9
for g, w, es, cps, ll, ip, arg, sil in [("G1", 16.3, (0.95, 0.93, 0.90), (0.52, 0.63, 0.33), 36.1, 17.1, 28, 27),
                                        ("G2", 25.3, (1.05, 1.11, 1.23), (0.00, 0.14, 0.35), 43.6, 16.6, 49, 13),
                                        ("G3", 21.6, (0.71, 0.78, 0.82), (0.16, 0.24, 0.05), 41.2, 16.7, 50, 6),
                                        ("G4", 24.9, (1.43, 1.43, 1.43), (5.71, 4.77, 5.58), 69.8, 41.4, 62, 5)]:
    for s, e, cp in zip((50, 100, 200), es, cps):
        add(fonte="BR2013", local="não identificado (UTFPR)", uf="PR", cenario_proximo="argila_porosa", amostra=g,
            e0=e, w_pct=w, LL=ll, IP=ip, finos_pct=arg + sil, ensaio="simples", sig_i_kPa=s, CP_pct=cp,
            medida="PC", confianca="baixa", obs="Tab. 8: cabeçalho com 3 poços e 4 grupos de colunas")
for p, w, ll, ip, arg, sil, cps in [("PB4", 14.0, 57, 37, 47, 8, (1.44, 0.75, 15.99)),
                                    ("PB5", 6.6, 57, 37, 41.5, 7, (0.02, 2.24, 15.56)),
                                    ("PB6", 1.3, 57, 27, 46.6, 9.9, (1.62, 3.77, 5.01)),
                                    ("PB7", 1.3, 53, 22, 42.5, 9, (0.04, 0.94, 10.42))]:
    for s, cp in zip((50, 100, 200), cps):
        add(fonte="BR2013", local="não identificado (UTFPR)", uf="PR", cenario_proximo="argila_porosa", amostra=p,
            w_pct=w, LL=ll, IP=ip, finos_pct=arg + sil, ensaio="simples", sig_i_kPa=s, CP_pct=cp, medida="PC",
            confianca="baixa", obs="Tab. 9: e0 sem atribuição clara; w = 1,3% parece seco ao ar")

# ---------------- Santa Catarina, areias podzolizadas (Silva, Espíndola & Higashi 2022)
sc = {1: (0.64, 15.5, 64, 26.5, 21, 0, 6.44 + 18.31), 2: (0.83, 14.9, 47, 26.0, 19, 2, 4.08 + 17.04),
      3: (0.72, 17.6, 64, 26.2, 24, 4, 7.54 + 16.50), 4: (0.57, 13.1, 60, 26.1, 19, 4, 4.20 + 9.45),
      5: (0.48, 10.5, 57, 25.7, NAN, 0, 0.71 + 0.43), 6: (0.46, 6.6, 37, 25.9, NAN, 0, 1.45 + 1.89),
      7: (0.43, 10.3, 62, 25.7, NAN, 0, 4.66 + 0.15), 8: (0.52, 10.5, 53, 26.0, NAN, 0, 14.23 + 1.20)}
nat = {1: (0, 0.12, 0.01, 0.15), 2: (0.35, 1.12, 1.23, 0.96), 3: (0.08, 0.08, 0.04, 0), 4: (0, 0, 0, 0),
       5: (0, 0.04, 0.01, 0.23), 6: (0.58, 0.69, 0.01, 0.27), 7: (0.27, 0.23, 0, 0.12), 8: (0, 0.08, 0, 0)}
red = {1: [(44.80, 4.81), (44.80, 0.25), (44.80, 2.65), (44.80, 0.96)],
       2: [None, (32.13, 1.27), (32.13, 0.04), (32.13, 0.01)],
       3: [(31.39, 2.81), (31.39, 3.00), (31.39, 0.03), (31.39, 8.27)],
       4: [(44.43, 0.50), (44.43, 0.04), (44.43, 0.13), (44.43, 0.27)],
       5: [(44.56, 0.42), (44.56, 0.96), (44.56, 0.53), (44.56, 0.46)],
       6: [(7.60, 1.00), (19.28, 1.19), (19.28, 1.27), (76.00, 0.88)],
       7: [(41.81, 1.19), (33.23, 0.73), (33.23, 0), (33.23, 0.19)],
       8: [(47.00, 0.15), (47.00, 0.23), (47.00, 0.25), (47.00, 0.19)]}
for a, (e, w, sr, gs_kn, ll, ip, fin) in sc.items():
    gs = round(gs_kn / G, 3)
    for s, cp in zip((25, 50, 100, 150), nat[a]):
        add(fonte="SEH2022", local="litoral de SC" + (" (Balneário Camboriú)" if a == 2 else ""), uf="SC",
            cenario_proximo="compacto", amostra=f"área {a:02d}", e0=e, w_pct=w, Sr_pct=sr, Gs=gs, LL=ll, IP=ip,
            finos_pct=round(fin, 2), ensaio="compressão unidimensional", sig_i_kPa=s, CP_pct=cp,
            medida="CP (J&K)", derivado="Gs = γs/9,81; finos = silte+argila", confianca="alta",
            obs="Sr natural; LL vazio = NL")
    for s, r in zip((25, 50, 100, 150), red[a]):
        if r is None:
            continue
        add(fonte="SEH2022", local="litoral de SC", uf="SC", cenario_proximo="compacto", amostra=f"área {a:02d} seca",
            e0=e, w_pct=round(r[0] / 100 * e / gs * 100, 2), Sr_pct=r[0], Gs=gs, LL=ll, IP=ip, finos_pct=round(fin, 2),
            ensaio="compressão unidimensional", sig_i_kPa=s, CP_pct=r[1], medida="CP (J&K)",
            derivado="w = Sr·e/Gs calculado por mim", confianca="media" if a != 6 else "baixa",
            obs="Sr reduzido em laboratório" + ("; Sr 7,6% e 76% destoam (área 06)" if a == 6 else ""))

# ---------------- Petrolina (Fucale 2000 / Silva 2003, apud Silva 2022, Tab. 13): curvas CP × σ, sem índices
pet_s = [10, 20, 40, 80, 160, 320, 640, 1240]
pet = {("duplo", "SP-01"): [-1.67, -0.18, 1.67, 3.51, 5.36, 6.61, 9.83, 13.82],
       ("duplo", "AM-01"): [-2.53, -2.08, -1.21, 2.08, 7.05, 11.65, 15.50, 17.66],
       ("duplo", "AM-02"): [-0.22, -0.01, 0.34, 1.42, 3.25, 6.09, 8.63, 9.96],
       ("duplo", "AM-05"): [-0.17, 0.31, 1.37, 4.13, 7.92, 12.01, 15.74, 17.44],
       ("simples", "SP-01"): [-4.26, -3.80, -1.34, 3.95, 3.98, 5.04, 7.78, 5.71],
       ("simples", "AM-01"): [NAN, -0.74, -0.54, 6.47, NAN, 13.66, 16.84, 10.38],
       ("simples", "AM-02"): [1.32, 0.95, 2.73, 1.93, 5.56, 4.62, 8.97, 9.24],
       ("simples", "AM-05"): [0.36, 0.54, 1.35, 5.86, 9.42, 12.32, 16.24, 17.41]}
for (ens, am), vals in pet.items():
    for s, cp in zip(pet_s, vals):
        if np.isnan(cp):
            continue
        add(fonte="PET", local="Petrolina", uf="PE", cenario_proximo="semiarido (não modelado)", amostra=am,
            ensaio=ens, sig_i_kPa=s, CP_pct=cp, medida="CP (negativo = expansão)",
            confianca="media", obs="rótulos EED/EES inferidos pela estrutura da tabela; sem índices por amostra")

# ---------------- Cruz Alta (Falcão et al. 2026)
add(fonte="FAL2026", local="Cruz Alta", uf="RS", cenario_proximo="argila_porosa", amostra="BS_N", e0=1.41,
    w_pct=31.8, Sr_pct=63, gd_kNm3=round(1.16 * G, 2), ensaio="simples", sig_i_kPa=800, CP_pct=15.0,
    medida="εa na inundação", derivado="'pouco acima de 15%' registrado como 15,0", confianca="baixa",
    obs="ML laterítico; sucção inicial 0,02 MPa")

col = pd.DataFrame(L, columns=COLS)

# ---------------- escoamento natural × inundado (ou × sucção)
esc = pd.DataFrame([
    dict(fonte="SIL2006", local="Brasília", uf="DF", condicao="natural (Sr ≈ 37,6%)", sucao_kPa=NAN, sig_esc_kPa=160.0,
         Sr_pct=37.64, e0=1.67, obs="Tab. 4.8, σ'pa do duplo natural"),
    dict(fonte="SIL2006", local="Brasília", uf="DF", condicao="inundado com água", sucao_kPa=0, sig_esc_kPa=33.0,
         Sr_pct=100, e0=1.61, obs="Tab. 4.8"),
] + [dict(fonte="CAS2016", local="Bauru (1,5 m)", uf="SP", condicao="sucção controlada", sucao_kPa=s, sig_esc_kPa=v,
          Sr_pct=NAN, e0=0.757, obs="Tab. 5, amostra indeformada (Fagundes, 2014)")
     for s, v in [(0, 40.0), (50, 100.0), (100, 130.0), (200, 170.0), (400, 175.0)]])

# índices do solo natural de Bauru sem CP (úteis para o cenário arenoso)
ind = pd.DataFrame([dict(fonte="CAS2016", local="Bauru", uf="SP", prof_m=1.5, e0=0.757, w_pct=5.5, Sr_pct=19.3,
                         gd_kNm3=round(1.507 * G, 2), Gs=2.649, LL=15.5, IP=0, finos_pct=19.8,
                         obs="Tab. 3 (Fagundes, 2014); sem CP do natural indeformado na fonte"),
                    dict(fonte="PET (resumo do semiárido)", local="semiárido brasileiro (BANDASE)", uf="NE",
                         e0=0.73, w_pct=5.05, Sr_pct=17.78,
                         obs="médias da Tab. 9 de Silva (2022): w 0,2–22,3%; e 0,48–0,95; Sr 1,4–54,7%")])

if __name__ == "__main__":
    kw = dict(sep=";", decimal=",", index=False)
    col.to_csv(os.path.join(AQUI, "colapso_publicado.csv"), **kw)
    esc.to_csv(os.path.join(AQUI, "escoamento_publicado.csv"), **kw)
    ind.to_csv(os.path.join(AQUI, "indices_sem_cp.csv"), **kw)
    with open(os.path.join(AQUI, "FONTES.md"), "w", encoding="utf-8") as f:
        f.write("# Fontes dos dados publicados\n\n")
        f.write("Transcrição automática dos PDFs (só tabelas e texto, nada lido de gráfico). "
                "**Conferir no original antes de publicar.**\n\n")
        for k, v in FONTES.items():
            n = int((col.fonte == k).sum())
            f.write(f"- **{k}** ({n} ensaios): {v} <{URLS[k]}>\n")
    print(col.groupby("fonte").size().to_string())
    print("total:", len(col), "| com e0 e Sr:", int(col[["e0", "Sr_pct"]].notna().all(axis=1).sum()))
