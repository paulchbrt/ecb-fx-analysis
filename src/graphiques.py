"""
Séance 4 — Partie C : visualiser les taux avec matplotlib.

C.1 : courbe de l'évolution d'une devise sur la période.
C.2 : comparaison des deux devises, histogramme des variations quotidiennes (subplots).

Toutes les figures sont sauvegardées en PNG dans le dossier graphiques/.
Installation préalable : python3 -m pip install matplotlib
"""

from pathlib import Path

import matplotlib.pyplot as plt

from src.config import DEVISE_1, DEVISE_2
from src.serie_taux import charger_serie

DOSSIER = Path("graphiques")


# ---------------------------------------------------------------------------
# C.1 — Une première courbe
# ---------------------------------------------------------------------------

def tracer_evolution(serie):
    """Trace l'évolution du taux d'une devise et sauvegarde la figure en PNG."""
    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(serie.taux.index, serie.taux.values, color="tab:blue")
    ax.set_title(f"Évolution du taux EUR/{serie.devise}")
    ax.set_xlabel("Date")
    ax.set_ylabel(f"{serie.devise} pour 1 EUR")
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()  # incline les dates pour qu'elles ne se chevauchent pas

    chemin = DOSSIER / f"evolution_{serie.devise.lower()}.png"
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Figure enregistrée : {chemin}")


# ---------------------------------------------------------------------------
# C.2 — Plusieurs graphiques
# ---------------------------------------------------------------------------

def comparer_devises(serie_1, serie_2):
    """Compare les deux devises sur un même graphique, en base 100."""
    fig, ax = plt.subplots(figsize=(10, 5))

    # Base 100 : on divise chaque série par sa première valeur.
    # Les deux devises ont des niveaux très différents ; en base 100,
    # elles partent du même point et on compare directement leur évolution en %.
    for serie in [serie_1, serie_2]:
        base_100 = serie.taux / serie.taux.iloc[0] * 100
        ax.plot(base_100.index, base_100.values, label=f"EUR/{serie.devise}")

    ax.axhline(100, color="gray", linestyle="--", linewidth=1)
    ax.set_title(f"EUR/{serie_1.devise} et EUR/{serie_2.devise} (base 100 au premier jour)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Indice (base 100)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()

    chemin = DOSSIER / "comparaison_devises.png"
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Figure enregistrée : {chemin}")


def histogrammes_variations(serie_1, serie_2):
    """Trace côte à côte (subplots) l'histogramme des variations quotidiennes de chaque devise."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    for ax, serie in zip(axes, [serie_1, serie_2]):
        variations = serie.taux.pct_change().dropna() * 100
        ax.hist(variations, bins=30, edgecolor="black")
        ax.set_title(f"EUR/{serie.devise}")
        ax.set_xlabel("Variation quotidienne (%)")
        ax.set_ylabel("Nombre de jours")
        ax.grid(True, alpha=0.3)

    fig.suptitle("Distribution des variations quotidiennes")

    chemin = DOSSIER / "variations.png"
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Figure enregistrée : {chemin}")


# ---------------------------------------------------------------------------
# Programme principal
# ---------------------------------------------------------------------------

def generer_graphiques():
    """Crée le dossier graphiques/ et produit les trois figures."""
    DOSSIER.mkdir(exist_ok=True)
    serie_1 = charger_serie(DEVISE_1)
    serie_2 = charger_serie(DEVISE_2)

    tracer_evolution(serie_1)                  # C.1
    comparer_devises(serie_1, serie_2)         # C.2
    histogrammes_variations(serie_1, serie_2)  # C.2


if __name__ == "__main__":
    generer_graphiques()
