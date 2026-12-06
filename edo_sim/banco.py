"""Gera e grava o banco; lê de volta para as análises.

Arquivos (CSV com ';' e vírgula decimal, abrem direto no Excel):
  amostras.csv          uma linha por amostra: índices físicos, parâmetros verdadeiros, rótulos e medidas
  ensaios_simples.csv   uma linha por ensaio simples (σi, CP e i medidos e verdadeiros)
  leituras.csv          estágios de todos os ensaios (leitura do extensômetro, e medido, e verdadeiro do CP)
  tempo_inundacao.csv   leituras × tempo durante a inundação dos ensaios simples
  log_execucao.txt
"""
import os
import time

import numpy as np
import pandas as pd

from .amostra import gerar_amostra
from .criterios import JK_NOMES

ARQ = ["amostras", "ensaios_simples", "leituras", "tempo_inundacao"]


def _divisao(df, semente):
    rng = np.random.default_rng(semente + 7)
    div = np.empty(len(df), dtype=object)
    for _, idx in df.groupby("cenario").groups.items():
        idx = rng.permutation(np.asarray(idx))
        n = len(idx)
        div[idx[: int(0.8 * n)]] = "treino"
        div[idx[int(0.8 * n): int(0.9 * n)]] = "validacao"
        div[idx[int(0.9 * n):]] = "teste"
    return div


def gerar_banco(n=5000, semente=2026, saida="saida", ruido=True):
    os.makedirs(saida, exist_ok=True)
    t0 = time.time()
    lin, sim, lei, tem = [], [], [], []
    for i in range(n):
        a = gerar_amostra(semente, i, ruido=ruido)
        lin.append(a["linha"]); sim += a["tab_simples"]; lei += a["leituras"]; tem += a["tempo"]
    am = pd.DataFrame(lin)
    am["divisao"] = _divisao(am, semente)
    am["semente"] = semente
    tabs = dict(amostras=am, ensaios_simples=pd.DataFrame(sim), leituras=pd.DataFrame(lei),
                tempo_inundacao=pd.DataFrame(tem))
    for nome, df in tabs.items():
        df.to_csv(os.path.join(saida, f"{nome}.csv"), sep=";", decimal=",", index=False, float_format="%.6g")
    dt = time.time() - t0

    cont = am["jk_v"].value_counts().sort_index()
    with open(os.path.join(saida, "log_execucao.txt"), "a", encoding="utf-8") as f:
        f.write(f"\n=== {time.strftime('%d/%m/%Y %H:%M')} | {n} amostras | semente {semente} | {dt:.1f} s\n")
        f.write(f"ensaios simples: {len(tabs['ensaios_simples'])} | estágios: {len(tabs['leituras'])}\n")
        f.write("amostras por cenário: " + ", ".join(f"{k} {v}" for k, v in am['cenario'].value_counts().items()) + "\n")
        f.write("classe Jennings & Knight verdadeira (CP a 200 kPa):\n")
        for k, v in cont.items():
            f.write(f"  {JK_NOMES[k]:<22} {v:6d} ({100 * v / n:.1f}%)\n")
        f.write(f"colapsível por Vargas na tensão de projeto (verdade): {100 * am['vargas_proj_v'].mean():.1f}%\n")
        f.write(f"acerto da classe J&K: simples {100 * (am.jk_simp == am.jk_v).mean():.1f}% | "
                f"duplo {100 * (am.jk_dup == am.jk_v).mean():.1f}%\n")
    return tabs


def carregar(saida="saida", tabelas=ARQ):
    return {t: pd.read_csv(os.path.join(saida, f"{t}.csv"), sep=";", decimal=",") for t in tabelas}
