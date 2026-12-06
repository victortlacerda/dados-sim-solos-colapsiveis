"""Cores e estilo comuns às figuras (azul de destaque do autor: rgb(21, 102, 209))."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

AZUL = "#1566D1"        # umidade natural / destaque
LARANJA = "#f47230"     # inundado
AQUA = "#00a888"        # ensaio simples
CINZA = "#8a8a8a"
TINTA = "#2b2b2b"
SEQ_AZUL = "Blues"
CEN_CORES = {"areia_argilosa_porosa": "#1566D1", "argila_porosa": "#f47230",
             "silte_residual": "#00a888", "semiarido_arenoso": "#d28e05", "compacto": "#8a8a8a"}


def aplicar():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "font.size": 9, "axes.titlesize": 10,
        "axes.edgecolor": "#b0b0b0", "axes.labelcolor": TINTA, "xtick.color": "#555555",
        "ytick.color": "#555555", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "lines.linewidth": 1.6, "lines.markersize": 5,
    })
