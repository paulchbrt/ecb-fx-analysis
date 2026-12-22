"""
Graphiques matplotlib des taux de change.

- évolution du taux de la 1re devise sur la période ;
- comparaison des deux devises en base 100 ;
- histogrammes des variations quotidiennes.

Toutes les figures sont sauvegardées en PNG dans le dossier graphiques/.
"""

from pathlib import Path

import matplotlib.pyplot as plt

from src.config import DEVISE_1, DEVISE_2
from src.serie_taux import charger_serie

DOSSIER = Path("graphiques")


def base_100(taux):
    """
    Ramène une série de taux en base 100 : chaque valeur est divisée par la première.

    Deux devises aux niveaux très différents partent ainsi du même point (100),
    ce qui permet de comparer directement leur évolution en %.
    """
    return taux / taux.iloc[0] * 100


# ---------------------------------------------------------------------------
# Évolution d'une devise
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
# Comparaison des deux devises
# ---------------------------------------------------------------------------

def comparer_devises(serie_1, serie_2):
    """Compare les deux devises sur un même graphique, en base 100."""
    fig, ax = plt.subplots(figsize=(10, 5))

    for serie in [serie_1, serie_2]:
        indice = base_100(serie.taux)
        ax.plot(indice.index, indice.values, label=f"EUR/{serie.devise}")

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

    tracer_evolution(serie_1)
    comparer_devises(serie_1, serie_2)
    histogrammes_variations(serie_1, serie_2)


if __name__ == "__main__":
    generer_graphiques()
