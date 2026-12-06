> Manual técnico original do repositório (antes era o README da raiz). O README da raiz agora traz a introdução e o rascunho do artigo.

# dados-sim-solos-colapsiveis — edométrico duplo e simples sintéticos

Pasta local: `C:\Users\User\artigos-dados\dados-sim-solos colapsíveis` · repositório: `victortlacerda/dados-sim-solos-colapsiveis`

Banco de **ensaios edométricos sintéticos em solos colapsíveis**: curvas e × log σv com o solo na **umidade
natural** e **inundado** (ensaio duplo de Jennings & Knight) e **ensaios simples** inundados em tensões fixas.
De cada amostra sai o **potencial de colapso (CP)**, a classe de **Jennings & Knight**, o critério de **Vargas**
(i > 2%), a classe da **ASTM D5333** e o **R de Gibbs**, tudo **rotulado com a verdade**: o colapso que o solo
in situ teria, sem os erros do laboratório.

O que torna o banco útil para um artigo é que o "medido" **não** é a verdade. Ele passa pelos efeitos que
atrapalham um ensaio real:

1. **corpos de prova gêmeos diferentes** (e0 e estrutura não são iguais) e a correção feita no assentamento;
2. **amolgamento** do bloco e da moldagem, que reduz e desloca o pico de colapso;
3. **e0 medido** com erros de Gs, w e γ; **atrito lateral** no anel; **deflexão** do equipamento mal corrigida;
   **assentamento** do topo; **saturação incompleta** na inundação; **ruído e resolução** do extensômetro;
4. **dependência do caminho**: o colapso do simples (carrega e depois inunda) não é exatamente a distância
   entre as curvas do duplo.

Fundamentação: Jennings & Knight (1957, 1975); Vargas (1978); ASTM D5333; Burland (1990, linha intrínseca);
Gibbs & Bara (1962); Lawton et al. (1992). Referências no fim.

**Calibração**: as faixas foram ajustadas contra 171 ensaios publicados de solos brasileiros (11 fontes, de
Ilha Solteira, Bauru, Brasília, Londrina, Uberlândia, Palmas, Bahia, Petrolina, Santa Catarina e Cruz Alta),
que estão em `dados_publicados/` com a fonte em cada linha. Ver a seção **Calibração com dados publicados**.

---

## Como usar (Windows)

| arquivo | o que faz |
|---|---|
| `0_instalar.bat` | instala numpy, pandas, matplotlib, scikit-learn, tabulate e pytest |
| `1_exemplo_uma_amostra.bat` | gera **uma** amostra, imprime os resultados e abre `saida/exemplo_amostra.png` (+ CSV dos estágios) |
| `2_gerar_banco.bat` | gera o banco (padrão: 5000 amostras, ~14 mil ensaios simples, ~11 s) |
| `3_analisar.bat` | figuras F1–F7 e P1–P2 em `saida/figuras/`; tabelas em `saida/resumo.md` e `saida/calibracao.md` |
| `4_testes.bat` | verificações físicas e de consistência do modelo |
| `5_atualizar_github.bat` | envia a pasta para o GitHub (na 1ª vez liga a pasta ao repositório, mesmo vazio) |
| `RODAR_TUDO.bat` | testes → exemplo → banco → análises, em sequência |

Pela linha de comando: `python gerar_banco.py --help`, `python exemplo.py --id 10`,
`python exemplo.py --id 10 --sem-ruido` (ensaio ideal, para conferir o modelo),
`python exemplo.py --cenario argila_porosa`, `python analisar.py --sem-ml`.

---

## O modelo, passo a passo

### 1. Índices físicos (`edo_sim/indices.py`)

Cinco cenários inspirados em solos brasileiros (faixas calibradas com os dados publicados, não de um sítio):

| cenário | peso | finos | e0 | Sr (beta a, b) | cimentação | inspiração |
|---|---|---|---|---|---|---|
| `areia_argilosa_porosa` | 25% | 15–60% | 0,60–1,15 | (3,0; 5,5), média 0,35 | 0–0,35 | arenitos Bauru/Botucatu, Ilha Solteira, Palmas |
| `argila_porosa` | 25% | 45–95% | 1,05–2,30 | (5,0; 5,0), média 0,50 | 0–0,60 | argila porosa laterítica (Brasília, Londrina, Uberlândia) |
| `silte_residual` | 20% | 40–80% | 0,80–1,45 | (4,5; 4,5), média 0,50 | 0–0,45 | residuais/coluviões siltosos |
| `semiarido_arenoso` | 15% | 15–50% | 0,50–1,05 | (1,6; 7,0), média 0,19 | 0–0,30 | semiárido (Petrolina, BANDASE), Bahia |
| `compacto` | 15% | 5–90% | 0,40–0,80 | (6,0; 3,0), média 0,67 | 0–0,15 | controle (ex.: areias podzolizadas de SC) |

Sr limitado a 2–97%. LL e IP vêm do teor de finos (lateríticos abaixo da linha A); Gs de 2,62 a 2,72
(2,68 a 3,05 na argila porosa, que chega a 3,0 em Londrina); profundidade de 0,5 a 8 m. Daí: `w = Sr·e0/Gs`, `γd = Gs·γw/(1+e0)`, `σv0 = γnat·z`.
A **tensão de projeto** é `σv0 + q·1/[1 + (z/B)²]`, com q de 60 a 300 kPa e B de 1 a 3 m (sapata rasa).

### 2. Curvas verdadeiras (`edo_sim/modelo.py`)

Três níveis de estrutura, um apoiado no outro:

1. **Linha intrínseca (ICL) de Burland (1990)**, que só depende do LL:
   ```
   eL = Gs·LL     e*100 = 0,109 + 0,679eL − 0,089eL² + 0,016eL³     C*c = 0,256eL − 0,04
   Iv = 2,45 − 1,285x + 0,015x³   (x = log σ'v, kPa)     e_ICL = e*100 + Iv·C*c
   ```
2. **Curva inundada**: elástica até σys (história de tensões + cimentação que resiste à água) e depois
   converge para a ICL.
3. **Curva na umidade natural**: a sucção e as pontes cimentantes elevam o escoamento para σyn > σys;
   depois de σyn a curva converge para a inundada.

Cada nível tem a mesma forma (e_ref = curva de baixo):
```
e(σ) = e_el(σ) − G(σ)·[1 − D(σ)]
e_el = e0 − Cr·log σ                         trecho elástico (Cr_natural < Cr_inundado, mais rígido quanto mais seco)
G    = max(e_el − e_ref, 0)                  excesso de vazios sobre a curva de baixo (estrutura metaestável)
D    = exp(−b·r·ln[1 + (σ/σy)^(1/r)])        fração de estrutura que resta: ≈ 1 antes de σy e ≈ (σy/σ)^b depois
```
r controla o arredondamento do joelho e b a velocidade de desestruturação.

As tensões de escoamento:
```
σys = σv0 · OCR · (1 + cim)                              OCR lognormal (mediana 1,25; 1 a 3); mínimo 8 kPa
σyn = σys · [1 + A·(1 − Sr)²] · (1 + 1,5·cim)            A = 10·(0,3 + finos/100)·lognormal(0; 0,35)
Cr_inundado = U(0,004; 0,012) + 0,02·finos/100 + 0,02·max(eL − 0,6; 0)
b_inundado (desestruturação) = U(0,4; 1,5)
```
O fator de sucção cresce com o solo mais seco e com mais finos. A cimentação quase não sobrevive à água
(Brasília inundada: OCR 1,04) e pesa mais no escoamento natural. Argilas ativas e secas podem **expandir** um
pouco na inundação em tensão baixa (Δe até 0,02), e metade das amostras do semiárido expande até Δe = 0,06
(Petrolina: CP de −0,2% a −4,3% em 10 kPa).

**Consequência**: o colapso CP(σ) = [e_nat(σ) − e_inund(σ)]/(1 + e0) é pequeno em tensão baixa, tem um
**pico perto de σyn** (mediana σpico/σyn = 1,00) e cai em tensão alta, quando as curvas se encontram.
Isso **não foi imposto**: sai da forma do modelo. A posição relativa entre e0 e a ICL faz o papel físico do
critério de Gibbs (solo com e0 alto para o seu LL tem mais estrutura para perder), mas Sr e cimentação também
pesam, e por isso Gibbs separa mal (F6).

**Ensaio simples**: carrega natural até σi, inunda e o corpo de prova vai para
`e_inund(σi) + δ`, com δ = (1 − k_cam)·[e_nat(σi) − e_inund(σi)]; depois de inundado, δ some com o carregamento.
`k_cam = 1` é a hipótese de Jennings & Knight (colapso independente do caminho); o gerador sorteia
k_cam ~ N(1; 0,08), entre 0,75 e 1,20. **Isso é uma hipótese do gerador**: a literatura (p. ex. Lawton et al. 1992)
mostra diferenças entre simples e duplo, mas sem um consenso sobre o sinal que permita calibrar.

### 3. Do solo ao ensaio (`edo_sim/ensaio.py`)

Séries de carregamento: **A** (60%) 12,5–25–50–100–200–400–800–1600 kPa ou **B** (40%) 10–20–40–…–1280 kPa,
sempre com assentamento em 5 kPa. No duplo, o corpo de prova inundado é inundado no assentamento.
Os simples são sempre feitos em **200 kPa** (J&K/ASTM), em 60% das amostras também na **tensão de projeto**
e, com 25% de chance cada, em 25, 50, 100, 400 e 800 kPa. No simples, a inundação tem leituras de
0,1 min a 24 h (colapso rápido, τ = 0,3–5 min, mais uma parcela lenta de 3–12%).

| efeito | como entra | faixa sorteada |
|---|---|---|
| heterogeneidade dos gêmeos | e0 de cada corpo de prova ± desvio; σy × lognormal(0; 0,06) | desvio de e0 0,008–0,035 |
| amolgamento | σyn × (1 − 0,55a), σys × (1 − 0,25a), e0 × (1 − 0,03a), r + 0,3a | a ~ Beta(1,5; 7), média ≈ 0,18 |
| e0 medido | `Gs(1+w)γw/γ − 1` com erros | Gs ±0,015; w ±2% rel. ±0,2%; γ ±0,6% |
| atrito lateral | o solo recebe σ(1 − f) | f = 0–8% |
| deflexão do equipamento | fração não corrigida de `defl·(σ/100)^0,6` | defl 0,01–0,05 mm; resíduo −20% a +50% |
| assentamento do topo | `assent·(1 − e^(−σ/20))` | 0–0,06 mm |
| saturação incompleta | fração do colapso que não ocorre | 0–8% |
| extensômetro | ruído gaussiano + resolução | analógico 0,01 mm (DP 3–6 µm); digital 0,001 mm (1–3 µm) |
| anel | H0 × diâmetro | 20 × 50, 20 × 71,4 ou 25,4 × 63,5 mm |

**Correção dos gêmeos no duplo**: a curva inundada é deslocada na vertical para que, no assentamento e antes
de inundar, os dois corpos de prova tenham o mesmo e (correção simplificada usual). O banco guarda o CP com e
sem correção.

### 4. Critérios (`edo_sim/criterios.py`)

| critério | conta | classes |
|---|---|---|
| Jennings & Knight (1975) | CP = Δe/(1 + e0), simples em 200 kPa | 0–1 sem problema · 1–5 moderado · 5–10 problemático · 10–20 severo · > 20 muito severo |
| Vargas (1978) | i = Δe/(1 + ei), ei logo antes de inundar | i > 2% → colapsível |
| ASTM D5333 | Ie em 200 kPa | 0 nenhum · 0,1–2 leve · 2,1–6 moderado · 6,1–10 mod. severo · > 10 severo |
| Gibbs & Bara (1962) | R = (e0/Gs)/LL | R > 1 → colapsível (triagem) |

---

## Arquivos gerados (`saida/`)

CSV com `;` e vírgula decimal (abrem direto no Excel).

- **`amostras.csv`** (uma linha por amostra):
  - índices: `cenario`, `Gs`, `finos`, `LL`, `IP`, `e0`, `w`, `Sr`, `gd`, `gnat`, `z`, `sv0`, `sig_proj`, `gibbs_R`;
  - parâmetros verdadeiros: `sy_s`, `sy_n`, `Cr_s`, `Cr_n`, `b_s`, `r_s`, `b_n`, `r_n`, `cim`, `dexp`, `k_cam`;
  - **rótulos (verdade in situ)**: `cp200_v`, `i200_v`, `jk_v`, `astm_v`, `vargas200_v`, `cp_proj_v`, `i_proj_v`,
    `vargas_proj_v`, `cp_max_v`, `sig_pico_v`, `cp200_dup_v` (hipótese do duplo, sem erros),
    `sig_esc_nat_v`/`sig_esc_inund_v` (máxima curvatura; sem sentido em solos sem estrutura, como os compactos);
  - **medidas**: `e0_med`, `corr_gemeos`, `cp200_dup_bruto`, `cp200_dup_corr`, `jk_dup`, `i_proj_dup`, `vargas_proj_dup`,
    `cp_max_dup`, `sig_pico_dup`, `cp200_simp`, `i200_simp`, `jk_simp`, `astm_simp`, `vargas200_simp`;
  - ensaio: `serie`, `amolg`, `hetero`, `eq_*` (equipamento); `divisao` (treino/validacao/teste, 80/10/10 por cenário); `semente`.
- **`ensaios_simples.csv`**: uma linha por simples: `sig_i`, `de_proj`, `cp_med`, `i_med`, `cp_v`, `i_v`, `cp_dup_v`,
  `cp_dup_med`, `vargas_med`, `vargas_v`, `amolg_cp`, `sat_inc`.
- **`leituras.csv`**: todos os estágios, como sai do laboratório: `ensaio` (`duplo_natural`, `duplo_inundado`,
  `simples_200`…), `estagio`, `sig_kPa`, `condicao`, `leitura_mm`, `e_med`, `e_verd_cp` (verdade do corpo de prova).
- **`tempo_inundacao.csv`**: leitura × tempo na inundação de cada simples.
- **`log_execucao.txt`**.

Cada amostra usa a semente `SeedSequence([semente, id])`: `gerar_amostra(semente, id)` refaz qualquer uma.

```python
from edo_sim.banco import carregar
T = carregar("saida")          # dict com amostras, ensaios_simples, leituras, tempo_inundacao
```

## Análises (`analisar.py`)

| figura | conteúdo |
|---|---|
| F1 | distribuição do CP verdadeiro a 200 kPa e das classes de J&K por cenário |
| F2 | CP medido × verdadeiro: simples, duplo corrigido e duplo sem correção |
| F3 | matrizes de confusão da classe de J&K (simples e duplo) |
| F4 | pico de colapso × escoamento natural; pico achado pelo duplo |
| F5 | Vargas: % colapsível × tensão de inundação; i medido × verdadeiro |
| F6 | plano de Gibbs (γd × LL) e R de Gibbs × CP; Gibbs contra um classificador de índices físicos |
| F7 | correção dos gêmeos, efeito do amolgamento no pico, simples × duplo medidos |
| P1 | ensaios publicados × faixa dos vizinhos sintéticos; CP a 200 kPa × Sr |
| P2 | curvas CP × σ de Petrolina × envelope do modelo |

### Resultados (5000 amostras, semente 2026, rodada calibrada de 04/12/2026)

**Banco**: 15% sem problema, 33% moderado, 27% problemático, 21% severo e 4% muito severo (J&K, verdade).
CP mediano a 200 kPa: 5,9% (areia porosa), 9,1% (argila porosa), 6,0% (silte), 4,8% (semiárido) e 0,6%
(compactos); pico mediano de 11–18% entre 350 e 470 kPa.

| medida do CP a 200 kPa | viés | RMSE | % dentro de ±20% | acerto da classe J&K |
|---|---|---|---|---|
| simples | −0,56 | 1,32 | 77% | 86,9% |
| duplo, gêmeos corrigidos | −0,62 | 1,75 | 64% | 80,8% |
| duplo, sem correção | −0,65 | 2,35 | 41% | — |

(viés e RMSE em pontos de %)

- **Correção dos gêmeos**: reduz o desvio do erro do duplo de 2,26 para 1,63 ponto de %.
- **O simples erra para menos**: 10,8% das amostras caem numa classe J&K abaixo da verdadeira, contra 2,2% acima
  (saturação incompleta, atrito lateral e amolgamento).
- **Amolgamento**: o CP de pico medido cai de 0,89 a 0,76 da verdade do 1º ao 4º quartil e o pico vai para
  tensões menores. Em 200 kPa: −30% quando o pico verdadeiro está abaixo de 200 kPa, −4% a −7% quando está acima.
- **Vargas depende da tensão de inundação**: 6,5% do banco é colapsível com σi ≤ 37 kPa, 47% entre 76 e 150,
  74% entre 151 e 300, 79% entre 301 e 600 e 67% acima de 600 kPa (passou do pico).
- **Triagem por índices** (alvo: CP a 200 kPa > 2%): Gibbs acerta 74% (22% de falso negativo); um gradient boosting
  com γd, e0, w, Sr, LL, IP, finos, Gs, z e R acerta 91% no teste. Nenhum substitui o edométrico.

## Calibração com dados publicados (`dados_publicados/`, `comparar_publicado.py`)

`dados_publicados/montar_planilha.py` monta, com fonte e tabela de origem em cada linha:

- **`colapso_publicado.csv`**: 171 ensaios (CP numa tensão), 84 com e0 e Sr;
- **`escoamento_publicado.csv`**: escoamento natural × inundado (Brasília) e × sucção (Bauru);
- **`indices_sem_cp.csv`**: índices sem CP (Bauru) e o resumo do semiárido (BANDASE);
- **`FONTES.md`**: as 12 referências com link.

Só entram números de **tabelas ou do texto** (nada lido de gráfico). Os valores que calculei estão na coluna
`derivado`, e cada linha tem `confianca` (alta, média, baixa). A transcrição foi automática: **conferir no original
antes de publicar.**

`comparar_publicado.py` sorteia, para cada ensaio publicado, solos sintéticos **vizinhos** (e0 ± 0,12, Sr ± 12 pontos,
finos ± 20 pontos), calcula o CP deles na mesma tensão e vê se o publicado cai na faixa 10–90%.

| ajuste | motivo (fonte) |
|---|---|
| fator de sucção A: 5 → 10 | σyn/σys medido de 4,3 (Bauru) a 4,8 (Brasília); o modelo dava 3,0 |
| cimentação sai do σys (1 + 3·cim → 1 + cim) e vai para o σyn (0,8 → 1,5) | Brasília inundada com OCR 1,04 |
| desestruturação inundada b: 0,3–1,0 → 0,4–1,5 | Bahia: inundado deforma 17–36% até 1280 kPa |
| Cr menor em areias | areias podzolizadas de SC quase sem colapso (CP mediano 0,2%) |
| novo cenário `semiarido_arenoso`, Sr até 2%, expansão em tensão baixa | Petrolina: CP crescendo até 1240 kPa, negativo em 10 kPa |
| e0 da argila porosa até 2,30 e Gs até 3,05 | Londrina (e0 ≈ 2,0; γs ≈ 30 kN/m³) |

**Resultado da calibração** (dentro da faixa 10–90% dos vizinhos):

| fonte | ensaios | antes | depois |
|---|---|---|---|
| Ilha Solteira (Rodrigues & Lollo 2004) | 8 | 50% | 100% |
| Bahia (UFRB 2020) | 4 | 0% | 50% |
| Palmas (Bossonaro 2017) | 2 | 100% | 100% |
| Londrina (Padilha 2014) | 3 | 50% | 100% |
| Brasília (Silva 2006) | 2 | 0% | 100% |
| Cruz Alta (Falcão et al. 2026) | 1 | 0% | 100% |
| areias podzolizadas de SC (Silva et al. 2022) | 63 | 26% | 38% |

- Nos **solos porosos**, todos os ensaios publicados agora caem dentro da faixa do modelo, menos 2 dos 4 da Bahia
  (acima). As curvas de **Petrolina** ficam dentro do envelope do semiárido, inclusive o pico acima de 640 kPa (P2).
- Nas **areias podzolizadas de SC** o modelo ainda erra mais: o CP publicado (mediana 0,2%) fica, em 46% dos casos,
  abaixo da faixa. Isso é esperado: e0 e Sr não bastam para separar uma areia sem estrutura de uma areia porosa com
  o mesmo e0, e é exatamente o que os critérios de identificação tentam fazer.
- **Fora da cobertura**: Uberlândia (Pires et al. 2017, e0 = 2,97, com ρs = 3,81 g/cm³ suspeito).
- Isto é uma **verificação de plausibilidade**, não um ajuste estatístico: são 11 fontes, várias com 1 a 4 ensaios, e
  a literatura publicada tende a mostrar solos que colapsam.

## Verificações (`testes/`)

1. ICL de Burland: Iv = 0 em 100 kPa e −1 em 1000 kPa.
2. Curvas natural e inundada monotônicas.
3. Curva inundada abaixo da natural (fora da expansão em tensão baixa).
4. Existe um pico de CP e ele cai longe dele (20× acima e abaixo).
5. Solo mais seco colapsa mais.
6. Com k_cam = 1, o simples dá exatamente a distância entre as curvas (hipótese de J&K).
7. Depois de inundado, o simples converge para a curva inundada.
8. Classes de J&K, ASTM e Vargas nos limites; R de Gibbs e γd limite.
9. Sem erros de ensaio, o medido reproduz a verdade; a mesma semente gera a mesma amostra.
10. Índices coerentes (Sr ≤ 1, IP ≤ LL, σyn > σys, w = Sr·e0/Gs).

## Limitações (para escrever no artigo)

- **Modelo fenomenológico**, não constitutivo: não há sucção explícita nem um modelo como o BBM (Alonso, Gens &
  Josa 1990). A sucção entra pelo Sr e pelos finos no fator de σyn. Para o artigo de recalque em sapata (PLAXIS),
  o BBM é o caminho.
- **Calibração com poucos dados**: 171 ensaios de 11 fontes, transcritos automaticamente e ainda sem conferência
  no original; faltam Pereira Barreto (Vilar & Rodrigues 2011), São Carlos e o BANDASE completo.
- A ICL de Burland foi proposta para argilas reconstituídas; nos solos arenosos ela é usada apenas como limite inferior
  de compressão, e a convergência lenta (b_s de 0,3 a 1,0) evita que a curva inundada chegue nela na faixa ensaiada.
- **Dependência do caminho** (k_cam) e **amolgamento** são hipóteses do gerador, com magnitudes plausíveis, não medidas.
- Estágios de 24 h em equilíbrio; não há fluência nos estágios natural/inundado (só na inundação do simples), nem
  descarregamento, nem perda de umidade do corpo de prova natural durante o ensaio.
- O rótulo principal (`cp200_v`) é o colapso in situ pelo caminho do simples; `cp200_dup_v` é a mesma coisa pela
  hipótese do duplo. A diferença entre os dois é só k_cam.

## Estrutura

```
edo_sim/
  indices.py    cenários e sorteio dos índices físicos e parâmetros
  modelo.py     ICL de Burland, curvas natural/inundada/simples, CP, i, pico, escoamento
  ensaio.py     corpos de prova, equipamento, leituras e erros; ensaios duplo e simples
  criterios.py  Jennings & Knight, Vargas, ASTM D5333, Gibbs
  amostra.py    uma amostra completa (verdade + ensaios + tabelas)
  banco.py      geração, divisão treino/validação/teste, gravação e leitura
  estilo.py     cores e estilo das figuras
exemplo.py  gerar_banco.py  analisar.py  comparar_publicado.py
dados_publicados/   montar_planilha.py, colapso_publicado.csv, escoamento_publicado.csv, indices_sem_cp.csv, FONTES.md
testes/test_modelo.py
```

## Referências

- Alonso, E.E., Gens, A. & Josa, A. (1990). A constitutive model for partially saturated soils. *Géotechnique*, 40(3), 405–430.
- ASTM D5333. *Standard Test Method for Measurement of Collapse Potential of Soils*. ASTM International (conferir a
  edição vigente e se a norma segue ativa).
- Burland, J.B. (1990). On the compressibility and shear strength of natural clays. *Géotechnique*, 40(3), 329–378.
- Gibbs, H.J. & Bara, J.P. (1962). Predicting surface subsidence from basic soil tests. *ASTM STP 322*, 231–246.
- Jennings, J.E. & Knight, K. (1957). The additional settlement of foundations due to a collapse of structure of sandy
  subsoils on wetting. *Proc. 4th ICSMFE*, London, vol. 1, 316–319.
- Jennings, J.E. & Knight, K. (1975). A guide to construction on or with materials exhibiting additional settlement due
  to "collapse" of grain structure. *Proc. 6th Regional Conf. for Africa on SMFE*, Durban, 99–105.
- Lawton, E.C., Fragaszy, R.J. & Hetherington, M.D. (1992). Review of wetting-induced collapse in compacted soil.
  *J. Geotech. Eng.*, ASCE, 118(9), 1376–1394.
- Vargas, M. (1978). *Introdução à Mecânica dos Solos*. McGraw-Hill do Brasil / EDUSP, São Paulo.

Todas as referências foram escritas de memória: conferir volume, páginas e as faixas das classes antes de publicar.

## Próximos passos sugeridos

- Conferir a transcrição dos dados publicados e ampliar o banco (BANDASE, Vilar & Rodrigues 2011, São Carlos).
- Aplicar os outros critérios de índices (Denisov, Priklonskij, Feda, Handy, Kassif & Henkin, Reginatto & Ferrero) ao
  banco e comparar com Gibbs e com o classificador (artigo 1 das ideias).
- Recalque de colapso por camada (Σ CP·H) a partir do duplo, como entrada para a comparação com o PLAXIS acoplado.
- App de edométrico duplo (importar `leituras.csv`, plotar, classificar e estimar recalque), com a cor azul.
