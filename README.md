# dados-sim-solos-colapsiveis — edométrico duplo e simples sintéticos em solos colapsíveis

> Série **artigos-dados** · pasta local `C:\Users\User\artigos-dados\dados-sim-solos colapsíveis` · situação em 06/12/2026: **banco de 5000 amostras calibrado com 171 ensaios publicados de solos brasileiros; artigo a escrever**

## Tema

Banco de **ensaios edométricos sintéticos em solos colapsíveis**: curvas e × log σv na umidade natural e inundado
(ensaio duplo de Jennings & Knight) e ensaios simples inundados em tensões fixas. De cada amostra saem o
**potencial de colapso (CP)**, a classe de **Jennings & Knight**, o critério de **Vargas** (i > 2 %), a classe da
**ASTM D5333** e o **R de Gibbs**, todos rotulados com a **verdade** (o colapso do solo in situ, sem os erros de
laboratório). O "medido" passa pelos efeitos de um ensaio real: corpos de prova gêmeos diferentes, amolgamento,
erros de e0, atrito lateral, deflexão do equipamento, saturação incompleta e ruído. As faixas foram calibradas com
**171 ensaios publicados** de solos brasileiros (11 fontes).

## Objetivos

- Medir o erro do ensaio simples e do duplo (com e sem correção dos gêmeos) em relação ao CP verdadeiro.
- Avaliar o acerto da classe de Jennings & Knight e do critério de Vargas conforme a tensão de inundação.
- Comparar a triagem por índices físicos (Gibbs) com um classificador treinado no banco.
- Documentar a calibração do modelo contra dados publicados de solos porosos brasileiros.

## Procedimento

1. Índices físicos em cinco cenários inspirados em solos brasileiros (`edo_sim/indices.py`).
2. Modelo de compressão natural × inundada com linha intrínseca de Burland, sucção e cimentação (`edo_sim/modelo.py`).
3. Ensaios duplo e simples com os erros de laboratório (`edo_sim/ensaio.py`, `edo_sim/amostra.py`); critérios em `edo_sim/criterios.py`.
4. Banco de 5000 amostras e ~14 mil ensaios simples, semente 2026 (`gerar_banco.py`); análises F1–F7 (`analisar.py`).
5. Calibração com 171 ensaios publicados (`dados_publicados/`, `comparar_publicado.py`), figuras P1–P2.

## Principais resultados até agora

- CP a 200 kPa: o simples tem RMSE de 1,32 ponto de % e acerta a classe J&K em 86,9 %; o duplo corrigido, 1,75 e 80,8 %.
- O simples erra para menos: 10,8 % das amostras caem numa classe J&K abaixo da verdadeira (contra a segurança).
- Vargas depende da tensão de inundação: 6,5 % colapsível com σi ≤ 37 kPa e 74 % entre 151 e 300 kPa.
- Triagem: Gibbs acerta 74 % (22 % de falso negativo); um gradient boosting com índices físicos, 91 %.
- Calibração: os ensaios publicados de solos porosos caem na faixa 10–90 % do modelo (exceto 2 de 4 da Bahia); areias podzolizadas de SC ainda ficam fora em 46 %.

## Organização do repositório

| caminho | conteúdo |
|---|---|
| `README.md` | introdução e rascunho do artigo |
| `ROADMAP.md, DECISOES.md` | etapas e decisões |
| `edo_sim/` | modelo, índices, ensaios e critérios |
| `gerar_banco.py, exemplo.py, analisar.py, comparar_publicado.py` | geração, exemplo, análises e calibração |
| `dados_publicados/` | 171 ensaios publicados com fonte por linha (`FONTES.md`) |
| `resultados/` | resumo das análises, calibração e tabelas pequenas (cópia de `saida/`) |
| `figuras/` | figuras do artigo |
| `testes/` | verificações físicas |
| `referencias/, docs/` | referências ABNT; manual técnico anterior e regras COBRAMSEG |
| `*.bat` | atalhos Windows |

## Relação com outros repositórios

- **Pasta duplicada no PC:** existem `dados-sim-solos colapsíveis` (versão nova, com `dados_publicados/` e a calibração) e `dados-sim-solos-colapsiveis` (versão anterior, sem calibração, com um `.git` local sem commits). O GitHub recebeu a **versão nova**. A pasta antiga pode ser apagada depois de conferir.
- Ideias relacionadas (doc do projeto): critérios de identificação (Denisov, Priklonskij, Reginatto & Ferrero), sapata com inundação localizada no PLAXIS e T/N do SPT-T como indicador de colapsibilidade (dados-sim-spt).

---

# Rascunho do artigo — formato COBRAMSEG 2026

> Regras em [`docs/COBRAMSEG2026.md`](docs/COBRAMSEG2026.md): **4 a 8 páginas**, template oficial, sem divulgação comercial, resumo + abstract, referências ABNT. Texto entre **[colchetes]** indica o que falta escrever; o restante já é texto de rascunho a partir dos resultados do repositório.

**Tema do congresso sugerido:** Solos não saturados e solos tropicais / ensaios de laboratório

**Título:** Quanto o ensaio edométrico erra o potencial de colapso? Um banco sintético calibrado com solos colapsíveis brasileiros

**Title:** How much does the oedometer test miss the collapse potential? A synthetic database calibrated with Brazilian collapsible soils

**Autores:** [AUTORES — nome completo, filiação (instituição/empresa), cidade, e-mail; coautores, se houver]

## RESUMO

[RESUMO — um parágrafo com contexto, objetivo, método, principais números e conclusão; mesmo conteúdo do abstract; conferir o limite de palavras no template (sugestão: até 200 palavras)]

[Rascunho] O potencial de colapso é medido em ensaios edométricos simples ou duplos, sujeitos a erros de moldagem,
saturação e equipamento. Para quantificar esses erros, foi gerado um banco de 5000 amostras sintéticas de solos
colapsíveis, com o colapso verdadeiro conhecido, calibrado com 171 ensaios publicados de solos brasileiros. A
200 kPa, o ensaio simples apresentou erro quadrático médio de 1,3 ponto percentual e acertou a classe de Jennings &
Knight em 87 % das amostras; o duplo com correção dos corpos de prova gêmeos, 1,8 ponto e 81 %. Os erros tendem a
subestimar o colapso. O critério de Vargas depende fortemente da tensão de inundação, e a triagem por índices
físicos de Gibbs deixou 22 % de falsos negativos. [completar]

**PALAVRAS-CHAVE:** Solos colapsíveis; ensaio edométrico duplo; potencial de colapso; dados sintéticos.

## ABSTRACT

[ABSTRACT — tradução fiel do resumo para o inglês, depois que o resumo estiver fechado]

**KEYWORDS:** Collapsible soils; double oedometer test; collapse potential; synthetic data.

## 1 INTRODUÇÃO

[INTRODUÇÃO — o que colocar: ocorrência de solos colapsíveis no Brasil (porosos do Centro-Oeste e Sudeste, semiárido); dependência do edométrico; objetivo; 0,6 página]

## 2 FUNDAMENTAÇÃO TEÓRICA

[FUNDAMENTAÇÃO — o que colocar: CP, J&K, ASTM D5333, Vargas (i > 2 %), Gibbs; duplo × simples; fontes de erro; 0,8 página]

## 3 METODOLOGIA

[METODOLOGIA — o que colocar: cenários e índices (Tabela 1), modelo natural/inundado, erros simulados, banco, calibração com dados publicados (Fig. 6); 1,5 página]

## 4 RESULTADOS E DISCUSSÃO

[RESULTADOS — o que colocar: Fig. 2 e Tabela 2 (erro do CP), Fig. 3 (J&K), Fig. 4 (Vargas), Fig. 5 (triagem); recomendações; 3,2 páginas]

| medida do CP a 200 kPa | viés (p.p.) | RMSE (p.p.) | % dentro de ±20 % | acerto da classe J&K |
|---|---|---|---|---|
| simples | −0,56 | 1,32 | 77 % | 86,9 % |
| duplo, gêmeos corrigidos | −0,62 | 1,75 | 64 % | 80,8 % |
| duplo, sem correção | −0,65 | 2,35 | 41 % | — |

**Tabela 2.** Erro do CP a 200 kPa em relação à verdade (5000 amostras).

![Fig. 2](figuras/Fig02_medido_x_verdade.png)

![Fig. 4](figuras/Fig04_vargas.png)

[completar: correção dos gêmeos; amolgamento (CP de pico medido 0,89 a 0,76 da verdade); Vargas por faixa de σi;
Gibbs 74 % × gradient boosting 91 %; nenhum substitui o edométrico]

## 5 CONCLUSÕES

[CONCLUSÕES — o que colocar: 3 a 5 conclusões com números e recomendações de laboratório; limitação (modelo sintético, fontes com poucos ensaios); 0,4 página]

## AGRADECIMENTOS

[AGRADECIMENTOS — opcional; instituições, licenças de software, quem cedeu dados]

## REFERÊNCIAS BIBLIOGRÁFICAS

[REFERÊNCIAS — ABNT NBR 6023, ordem alfabética; só o que for citado no texto. Lista de trabalho em [`referencias/REFERENCIAS.md`](referencias/REFERENCIAS.md)]

## Orçamento de páginas (meta: 8 páginas no template)

| parte | páginas | figuras/tabelas |
|---|---|---|
| Título, resumo, abstract | 0,6 | — |
| 1 Introdução | 0,6 | — |
| 2 Fundamentação | 0,8 | — |
| 3 Metodologia | 1,5 | Tabela 1, Fig. 6 |
| 4 Resultados | 3,2 | Figs. 2–5, Tabela 2 |
| 5 Conclusões | 0,4 | — |
| Referências | 0,9 | — |

