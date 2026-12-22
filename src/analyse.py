"""
Analyse des taux de change avec pandas.

1. Charger, inspecter et filtrer les taux publiés.
2. Combler les jours fériés (forward-fill), puis calculer la variation sur la période,
   la moyenne mobile et les statistiques mensuelles.

Entrée : le CSV de la 1re devise (créé par l'étape d'extraction).
"""

import pandas as pd

from src.config import DEVISE_1, chemin_csv, colonne
from src.serie_taux import SerieTaux

# Paramètres lus dans src/config.py
CHEMIN_CSV = chemin_csv(DEVISE_1)
COLONNE = colonne(DEVISE_1)


def charger_taux(chemin):
    """Charge le CSV et renvoie un DataFrame indexé par date, trié chronologiquement."""
    df = pd.read_csv(chemin, parse_dates=["date"])
    df = df.set_index("date").sort_index()
    return df


# ---------------------------------------------------------------------------
# Charger et inspecter
# ---------------------------------------------------------------------------

def inspecter(df):
    """Affiche un aperçu, les statistiques descriptives et les types des données."""
    print("--- Aperçu des données ---")
    print(df.head())

    print("\n--- Statistiques descriptives ---")
    print(df.describe())

    print("\n--- Types des colonnes ---")
    print(df.dtypes)
    print(f"Type de l'index (les dates) : {df.index.dtype}")


# ---------------------------------------------------------------------------
# Filtrer
# ---------------------------------------------------------------------------

def filtrer_au_dessus(df, seuil):
    """Renvoie les lignes où le taux dépasse strictement le seuil."""
    return df[df[COLONNE] > seuil]


# ---------------------------------------------------------------------------
# Combler les jours fériés (forward-fill)
# ---------------------------------------------------------------------------

def combler_jours_ouvres(df):
    """
    Réindexe le DataFrame sur un calendrier continu de jours ouvrés
    (lundi-vendredi) et comble les jours manquants avec la dernière
    valeur connue (forward-fill).
    """
    calendrier = pd.bdate_range(start=df.index.min(), end=df.index.max())
    df_complet = df.reindex(calendrier)

    nb_manquants = df_complet[COLONNE].isna().sum()
    print(f"Jours ouvrés sans publication (fériés) : {nb_manquants}")
    print(df_complet[df_complet[COLONNE].isna()].index.strftime("%Y-%m-%d").tolist())

    df_complet = df_complet.ffill()
    df_complet.index.name = "date"
    return df_complet


# ---------------------------------------------------------------------------
# Indicateurs
# ---------------------------------------------------------------------------

def ajouter_moyenne_mobile(df, fenetre=20):
    """Ajoute une colonne de moyenne mobile sur `fenetre` jours ouvrés."""
    df = df.copy()
    df[f"moyenne_mobile_{fenetre}j"] = df[COLONNE].rolling(fenetre).mean()
    return df


def reechantillonner_mensuel(df):
    """Renvoie le taux moyen, minimum et maximum de chaque mois."""
    return df[COLONNE].resample("ME").agg(["mean", "min", "max"])


# ---------------------------------------------------------------------------
# Programme principal
# ---------------------------------------------------------------------------

def analyser():
    """Charge les taux, affiche les statistiques puis les indicateurs de tendance."""
    df = charger_taux(CHEMIN_CSV)
    # Série créée avant le forward-fill : ses calculs portent sur les jours publiés
    serie = SerieTaux(DEVISE_1, df[COLONNE])

    print("=" * 50)
    print("STATISTIQUES DESCRIPTIVES (jours publiés)")
    print("=" * 50)
    inspecter(df)

    # Seuil choisi : la médiane, pour que le filtre garde environ la moitié des jours
    seuil = df[COLONNE].median()
    jours_au_dessus = filtrer_au_dessus(df, seuil)
    print(f"\nJours où le taux dépasse la médiane ({seuil:.4f}) : {len(jours_au_dessus)}")

    print("\n" + "=" * 50)
    print("NETTOYAGE ET TENDANCES")
    print("=" * 50)
    print(f"Lignes dans le CSV d'origine : {len(df)}")

    df = combler_jours_ouvres(df)
    print(f"Lignes après réindexation : {len(df)}\n")

    print(f"Taux moyen (jours publiés) : {serie.moyenne():.4f}")
    print(f"Variation sur la période : {serie.variation():.2f} %\n")

    df = ajouter_moyenne_mobile(df, fenetre=20)
    print("Moyenne mobile (dernières lignes) :")
    print(df.tail(), "\n")

    print("Taux mensuels :")
    print(reechantillonner_mensuel(df))


if __name__ == "__main__":
    analyser()
