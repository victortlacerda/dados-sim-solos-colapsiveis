# Registro de decisões — dados-sim-solos-colapsiveis

Cada entrada diz **o que** foi decidido, **por quê** e **onde** está no repositório.

### D01 — Separar "verdade" (solo in situ) e "medido" (ensaio com erros)
- **Por quê:** é o que permite medir o erro de cada ensaio e critério
- **Onde:** README técnico, `edo_sim/ensaio.py`

### D02 — Cinco cenários de solo inspirados em solos brasileiros, faixas calibradas com dados publicados (não de um sítio)
- **Por quê:** generalidade sem perder plausibilidade
- **Onde:** `edo_sim/indices.py`

### D03 — Linha intrínseca de Burland (1990) como referência de compressão
- **Por quê:** dá a forma das curvas natural e inundada a partir de e0
- **Onde:** `edo_sim/modelo.py`

### D04 — Ajustes da calibração (sucção A 5 → 10; cimentação no σyn; desestruturação inundada; Cr menor em areias; cenário semiárido)
- **Por quê:** cada ajuste tem a fonte publicada que o motivou
- **Onde:** README técnico, seção de calibração

### D05 — Só entram números de tabelas ou do texto das fontes (nada lido de gráfico), com coluna de confiança
- **Por quê:** rastreabilidade
- **Onde:** `dados_publicados/montar_planilha.py`, `FONTES.md`

### D06 — Publicar a pasta `dados-sim-solos colapsíveis` (com espaço e acento) no repositório `dados-sim-solos-colapsiveis`
- **Por quê:** é a versão mais nova e completa; a pasta com hífen é uma cópia anterior
- **Onde:** este README

### D07 — `saida/` fica fora do Git; resumos e tabelas pequenas vão para `resultados/`
- **Por quê:** os CSVs grandes (`leituras.csv`, `tempo_inundacao.csv`) são regeneráveis pela semente 2026
- **Onde:** `.gitignore`, `resultados/`

### D08 — Estrutura padrão da série artigos-dados (README = introdução + rascunho do artigo; ROADMAP.md; DECISOES.md; docs/; figuras/; referencias/)
- **Por quê:** deixar todos os repositórios com a mesma cara e o artigo pronto para preencher no formato COBRAMSEG 2026
- **Onde:** raiz do repositório; regras em docs/COBRAMSEG2026.md

### D09 — O README técnico anterior foi preservado em docs/README_tecnico.md (links corrigidos)
- **Por quê:** o README da raiz passou a ser o texto do artigo; o manual de uso continua disponível
- **Onde:** docs/README_tecnico.md

### D10 — figuras/ guarda cópias numeradas na ordem do artigo; os scripts não foram alterados
- **Por quê:** organizar as imagens sem arriscar quebrar caminhos dos scripts já validados
- **Onde:** figuras/README.md (índice com legenda, origem e script) e organizar_figuras.py
