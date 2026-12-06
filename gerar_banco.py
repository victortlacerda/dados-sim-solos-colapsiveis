"""Gera o banco de ensaios edométricos (duplo e simples) sintéticos e rotulados.

Uso: python gerar_banco.py --n 5000 --semente 2026

Saídas em saida/: amostras.csv, ensaios_simples.csv, leituras.csv, tempo_inundacao.csv, log_execucao.txt
"""
import argparse

from edo_sim.banco import gerar_banco


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=5000, help="número de amostras (padrão 5000)")
    ap.add_argument("--semente", type=int, default=2026)
    ap.add_argument("--saida", default="saida")
    ap.add_argument("--sem-ruido", action="store_true", help="ensaios ideais (sem erros de laboratório)")
    a = ap.parse_args()
    print(f"Gerando {a.n} amostras (semente {a.semente})...")
    gerar_banco(a.n, a.semente, a.saida, ruido=not a.sem_ruido)
    print(f"Pronto. Arquivos em {a.saida}/")


if __name__ == "__main__":
    main()
