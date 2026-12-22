"""
Séance 3 — Analyse des taux de change avec pandas.

Partie A : charger, inspecter, sélectionner et filtrer (+ comparaison avec la séance 2).
Partie B : combler les jours manquants (forward-fill), variation, moyenne mobile, resample.

Entrée : le CSV de la 1re devise (créé par l'étape d'extraction).
"""

import pandas as pd

from src.config import DEVISE_1, chemin_csv, colonne
from src.fonctions import lire_taux, calculer_moyenne, min_max_taux

# Paramètres lus dans src/config.py
CHEMIN_CSV = chemin_csv(DEVISE_1)
COLONNE = colonne(DEVISE_1)


def charger_taux(chemin):
    """Charge le CSV et renvoie un DataFrame indexé par date, trié chronologiquement."""
    df = pd.read_csv(chemin, parse_dates=["date"])
    df = df.set_index("date").sort_index()
    return df


# ---------------------------------------------------------------------------
# A.1 — Charger et inspecter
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
# A.2 — Sélectionner et filtrer
# ---------------------------------------------------------------------------

def filtrer_au_dessus(df, seuil):
    """Renvoie les lignes où le taux dépasse strictement le seuil."""
    return df[df[COLONNE] > seuil]


def comparer_avec_seance2(df, chemin):
    """Compare moyenne, min et max calculés avec pandas et avec les fonctions de la séance 2."""
    moyenne_pandas = df[COLONNE].mean()
    min_pandas = df[COLONNE].min()
    max_pandas = df[COLONNE].max()

    donnees = lire_taux(chemin)
    taux_seuls = [t for (d, t) in donnees]
    moyenne_s2 = calculer_moyenne(taux_seuls)
    min_s2, max_s2 = min_max_taux(taux_seuls)

    print("\n--- Comparaison pandas / séance 2 ---")
    print(f"Moyenne : pandas = {moyenne_pandas} | séance 2 = {moyenne_s2}")
    print(f"Minimum : pandas = {min_pandas} | séance 2 = {min_s2}")
    print(f"Maximum : pandas = {max_pandas} | séance 2 = {max_s2}")


# ---------------------------------------------------------------------------
# B.1 — Combler les trous (forward-fill)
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
# B.2 — Analyser
# ---------------------------------------------------------------------------

def variation_periode(df):
    """Renvoie la variation en % entre le premier et le dernier taux."""
    premier = df[COLONNE].iloc[0]
    dernier = df[COLONNE].iloc[-1]
    return (dernier / premier - 1) * 100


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
    """Enchaîne toutes les étapes de la séance 3 (parties A et B)."""
    df = charger_taux(CHEMIN_CSV)

    # ===== Partie A =====
    print("=" * 50)
    print("PARTIE A — Découvrir pandas")
    print("=" * 50)

    # A.1
    inspecter(df)

    # A.2 : une colonne est une Series
    taux = df[COLONNE]
    print("\n--- Une colonne (Series) ---")
    print(taux.head())
    print(type(taux))

    # A.2 : filtrage
    # Seuil choisi : la médiane, pour que le filtre garde environ la moitié des jours
    seuil = df[COLONNE].median()
    jours_au_dessus = filtrer_au_dessus(df, seuil)
    print(f"\n--- Jours où le taux dépasse la médiane ({seuil:.4f}) ---")
    print(jours_au_dessus)
    print(f"Nombre de jours : {len(jours_au_dessus)}")

    # A.2 : comparaison avec la séance 2 (sur les données brutes, AVANT le forward-fill)
    comparer_avec_seance2(df, CHEMIN_CSV)

    # ===== Partie B =====
    print("\n" + "=" * 50)
    print("PARTIE B — Nettoyer et analyser")
    print("=" * 50)
    print(f"Lignes dans le CSV d'origine : {len(df)}")

    # B.1
    df = combler_jours_ouvres(df)
    print(f"Lignes après réindexation : {len(df)}\n")

    # B.2
    print(f"Variation sur la période : {variation_periode(df):.2f} %\n")

    df = ajouter_moyenne_mobile(df, fenetre=20)
    print("Moyenne mobile (dernières lignes) :")
    print(df.tail(), "\n")

    print("Taux mensuels :")
    print(reechantillonner_mensuel(df))


if __name__ == "__main__":
    analyser()
