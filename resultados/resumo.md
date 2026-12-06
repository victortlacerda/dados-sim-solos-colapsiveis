# Resumo das análises — edométrico duplo e simples sintéticos

5000 amostras, 14227 ensaios simples, semente 2026.


## Distribuição verdadeira (CP a 200 kPa, caminho do ensaio simples, solo in situ)

| cenario               |   CP200 mediano (%) |   CP máx mediano (%) |   σ do pico (kPa) |   σyn natural (kPa, parâmetro) |   σys inundado (kPa, parâmetro) |
|:----------------------|--------------------:|---------------------:|------------------:|-------------------------------:|--------------------------------:|
| areia_argilosa_porosa |                 5.9 |                 11.7 |             396.2 |                          460.3 |                            99.9 |
| argila_porosa         |                 9.1 |                 18.2 |             383.6 |                          419.6 |                            89.6 |
| silte_residual        |                 6   |                 12.3 |             353.7 |                          393   |                            99.5 |
| semiarido_arenoso     |                 4.8 |                 10.8 |             473.4 |                          547.8 |                            91.9 |
| compacto              |                 0.6 |                  0.9 |             204   |                          211.6 |                           107   |


| classe J&K            |   amostras |    % |
|:----------------------|-----------:|-----:|
| sem problema          |        737 | 14.7 |
| problema moderado     |       1659 | 33.2 |
| problemático          |       1344 | 26.9 |
| problema severo       |       1061 | 21.2 |
| problema muito severo |        199 |  4   |


## CP a 200 kPa: ensaio × verdade (pontos de %)

| medida                   |   viés |   rmse |   mae |   % dentro de ±20% |     r |
|:-------------------------|-------:|-------:|------:|-------------------:|------:|
| simples a 200 kPa        | -0.558 |  1.322 | 0.837 |              76.68 | 0.983 |
| duplo, gêmeos corrigidos | -0.622 |  1.749 | 1.14  |              64.32 | 0.967 |
| duplo, sem correção      | -0.646 |  2.352 | 1.804 |              40.82 | 0.93  |


Obs.: 'dentro de ±20%' usa |erro| ≤ 0,2·max(|CP|, 0,5).


## Classe de Jennings & Knight

Acerto: simples 86.9%, duplo 80.8%. No simples, 10.8% das amostras caem numa classe abaixo da verdadeira (contra a segurança) e 2.2% numa acima.


## Pico de colapso

σ do pico / σy natural (mediana): 1.00. O duplo acha o pico dentro de um fator 1,5 em 83% das amostras; CP máx do duplo / verdadeiro (mediana) = 0.84.


## Critério de Vargas por faixa de tensão de inundação

| faixa   |   ensaios |   % colapsível (verdade) |   % colapsível (ensaio) |   % concordância |
|:--------|----------:|-------------------------:|------------------------:|-----------------:|
| ≤ 37    |      1253 |                      6.5 |                     6.6 |             99.1 |
| 38–75   |      1509 |                     24.7 |                    27.2 |             95.8 |
| 76–150  |      3545 |                     47   |                    49.5 |             93.3 |
| 151–300 |      5452 |                     73.8 |                    72.3 |             96.3 |
| 301–600 |      1262 |                     78.9 |                    76.1 |             96.4 |
| > 600   |      1206 |                     66.9 |                    63.5 |             96.3 |


Falso positivo 2.0% e falso negativo 2.2% (todos os 14227 simples). Na tensão de projeto, o duplo concorda com a verdade em 89.1% das amostras.


## Triagem por índices físicos (alvo: CP verdadeiro a 200 kPa > 2%)

| metodo                          |   acerto |   sensibilidade |   especificidade |   falso_positivo |   falso_negativo |
|:--------------------------------|---------:|----------------:|-----------------:|-----------------:|-----------------:|
| Gibbs (R > 1)                   |     73.6 |            70.7 |             81.7 |              4.8 |             21.7 |
| classificador (índices físicos) |     90.5 |            96   |             74.8 |              6.6 |              3   |


## Fontes de erro

- Duplo sem correção dos gêmeos: DP do erro 2.26; com correção: 1.63 pontos de %.
- Amolgamento: reduz o pico de colapso e o desloca para tensões menores. Por isso, em 200 kPa, ele subestima muito o CP quando o pico verdadeiro está abaixo de 200 kPa e quase não erra (ou superestima um pouco) quando o pico está acima.

| amolg              |   amolgamento médio |   CP máx duplo/verdade |   erro CP200 simples, pico < 200 kPa (%) |   erro CP200 simples, pico ≥ 200 kPa (%) |
|:-------------------|--------------------:|-----------------------:|-----------------------------------------:|-----------------------------------------:|
| 1º quartil         |                0.05 |                   0.89 |                                     -4.6 |                                     -7   |
| 2º                 |                0.12 |                   0.86 |                                     -8.5 |                                     -6.1 |
| 3º                 |                0.2  |                   0.83 |                                    -17.7 |                                     -4.4 |
| 4º (mais amolgado) |                0.36 |                   0.76 |                                    -29.7 |                                     -4.2 |
