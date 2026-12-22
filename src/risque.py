"""
Analyse de risque des taux de change : volatilité et corrélation.

Les calculs portent uniquement sur les jours réellement publiés par la BCE
(CSV bruts, sans forward-fill) : un jour férié comblé recopierait le taux de la
veille et créerait un faux rendement nul, ce qui sous-estimerait la volatilité.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.config import DEVISE_1, DEVISE_2, colonne
from src.jointures import reunir_devises

# Convention de marché : environ 252 jours de cotation par an
JOURS_PAR_AN = 252
FENETRE = 30
DOSSIER = Path("graphiques")


def rendements_log(taux):
    """Renvoie les rendements logarithmiques quotidiens : ln(P_t / P_t-1)."""
    return np.log(taux / taux.shift(1)).dropna()


def volatilite_annualisee(rendements):
    """Écart-type des rendements quotidiens (ddof=1) multiplié par √252."""
    return rendements.std() * np.sqrt(JOURS_PAR_AN)


def volatilite_glissante(rendements, fenetre=FENETRE):
    """Volatilité annualisée calculée sur les `fenetre` derniers jours publiés."""
    return rendements.rolling(fenetre).std() * np.sqrt(JOURS_PAR_AN)


def correlation(rendements_1, rendements_2):
    """Corrélation de Pearson entre deux séries de rendements, sur leurs dates communes."""
    return rendements_1.corr(rendements_2)


def tracer_volatilite_glissante(vol_glissantes):
    """Trace la volatilité glissante de chaque devise et sauvegarde la figure en PNG."""
    fig, ax = plt.subplots(figsize=(10, 5))

    for devise, vol in vol_glissantes.items():
        ax.plot(vol.index, vol.values * 100, label=f"EUR/{devise}")

    ax.set_title(f"Volatilité annualisée glissante sur {FENETRE} jours publiés")
    ax.set_xlabel("Date")
    ax.set_ylabel("Volatilité annualisée (%)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()

    DOSSIER.mkdir(exist_ok=True)
    chemin = DOSSIER / "volatilite_glissante.png"
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Figure enregistrée : {chemin}")


def analyser_risque():
    """Calcule volatilités et corrélation des deux devises, et trace la volatilité glissante."""
    taux = reunir_devises()  # jours publiés communs aux deux devises

    rendements = {
        devise: rendements_log(taux[colonne(devise)]) for devise in [DEVISE_1, DEVISE_2]
    }

    print(f"\nRendements quotidiens calculés sur {len(rendements[DEVISE_1])} jours publiés "
          f"({taux.index.min():%Y-%m-%d} → {taux.index.max():%Y-%m-%d})\n")

    tableau = pd.DataFrame({
        "volatilité quotidienne (%)": {d: r.std() * 100 for d, r in rendements.items()},
        "volatilité annualisée (%)": {d: volatilite_annualisee(r) * 100
                                      for d, r in rendements.items()},
    })
    tableau.index = [f"EUR/{d}" for d in tableau.index]
    print(tableau.round(2))

    rho = correlation(rendements[DEVISE_1], rendements[DEVISE_2])
    print(f"\nCorrélation des rendements quotidiens EUR/{DEVISE_1} – EUR/{DEVISE_2} : {rho:.2f}\n")

    vol_glissantes = {d: volatilite_glissante(r) for d, r in rendements.items()}
    for devise, vol in vol_glissantes.items():
        print(f"Volatilité glissante {FENETRE} j EUR/{devise} : "
              f"min {vol.min() * 100:.2f} %, max {vol.max() * 100:.2f} %")

    tracer_volatilite_glissante(vol_glissantes)


if __name__ == "__main__":
    analyser_risque()
