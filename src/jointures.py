"""
Séance 3 — Partie C : les jointures.

C.1 : réunir les taux des deux devises du groupe en un seul DataFrame (merge sur la date).
C.2 : comparer les quatre types de jointure (inner, left, right, outer) sur deux petites tables.
C.3 : distinguer merge, join et concat.

Entrée : les CSV des deux devises (créés par l'étape d'extraction : python3 main.py extraire).
"""

from pathlib import Path

import pandas as pd

from src.config import DEVISE_1, DEVISE_2, chemin_csv


def charger_devise(devise):
    """Renvoie un DataFrame (colonnes : date, taux_<devise>) pour une devise."""
    chemin = chemin_csv(devise)
    if not Path(chemin).exists():
        raise FileNotFoundError(
            f"{chemin} introuvable : lancez d'abord 'python3 main.py extraire'."
        )
    return pd.read_csv(chemin, parse_dates=["date"])


# ---------------------------------------------------------------------------
# C.1 — Réunir deux séries
# ---------------------------------------------------------------------------

def reunir_devises():
    """Joint les taux des deux devises sur la date et renvoie un DataFrame indexé par date."""
    df_1 = charger_devise(DEVISE_1)
    df_2 = charger_devise(DEVISE_2)

    fusion = pd.merge(df_1, df_2, on="date", how="inner")
    fusion = fusion.set_index("date").sort_index()

    print(f"Lignes {DEVISE_1} : {len(df_1)} | Lignes {DEVISE_2} : {len(df_2)} | "
          f"Lignes après jointure : {len(fusion)}")
    if len(fusion) == len(df_1) == len(df_2):
        print("Jointure complète : toutes les dates coïncident.")
    else:
        print("Attention : certaines dates n'ont pas de correspondance dans l'autre table.")

    print(fusion.head())
    return fusion


# ---------------------------------------------------------------------------
# C.2 — Les quatre types de jointure
# ---------------------------------------------------------------------------

def comparer_types_jointure():
    """Compare inner, left, right et outer sur deux tables aux clés partiellement communes."""
    gauche = pd.DataFrame({"cle": [1, 2], "valeur_gauche": ["A", "B"]})
    droite = pd.DataFrame({"cle": [2, 3], "valeur_droite": ["X", "Y"]})

    print("Table de gauche :")
    print(gauche)
    print("\nTable de droite :")
    print(droite)

    for type_jointure in ["inner", "left", "right", "outer"]:
        resultat = pd.merge(gauche, droite, on="cle", how=type_jointure)
        print(f"\n--- how='{type_jointure}' ({len(resultat)} lignes) ---")
        print(resultat)


def montrer_duplication():
    """Montre qu'une clé répétée des deux côtés multiplie les lignes."""
    gauche = pd.DataFrame({"cle": [2, 2], "valeur_gauche": ["A", "B"]})
    droite = pd.DataFrame({"cle": [2, 2, 2], "valeur_droite": ["X", "Y", "Z"]})

    resultat = pd.merge(gauche, droite, on="cle", how="inner")
    print(f"Clé 2 : {len(gauche)} lignes à gauche x {len(droite)} lignes à droite "
          f"= {len(resultat)} lignes après la jointure")
    print(resultat)


# ---------------------------------------------------------------------------
# C.3 — merge, join ou concat ?
# ---------------------------------------------------------------------------

def comparer_merge_join_concat():
    """Montre les trois façons d'assembler des tables."""
    df_1 = charger_devise(DEVISE_1)
    df_2 = charger_devise(DEVISE_2)

    # merge : jointure sur une COLONNE clé (ici la colonne date)
    avec_merge = pd.merge(df_1, df_2, on="date")
    print(f"merge  -> {avec_merge.shape[0]} lignes, colonnes : {list(avec_merge.columns)}")

    # join : jointure sur l'INDEX (on met donc d'abord la date en index)
    avec_join = df_1.set_index("date").join(df_2.set_index("date"))
    print(f"join   -> {avec_join.shape[0]} lignes, colonnes : {list(avec_join.columns)}")

    # concat vertical : on EMPILE les tables les unes sous les autres, sans clé
    janvier = df_1[df_1["date"].dt.month == 1]
    fevrier = df_1[df_1["date"].dt.month == 2]
    empile = pd.concat([janvier, fevrier])
    print(f"concat vertical   -> {len(janvier)} lignes (janvier) + {len(fevrier)} lignes "
          f"(février) = {len(empile)} lignes")

    # concat horizontal : on colle les tables côte à côte (alignées sur l'index)
    cote_a_cote = pd.concat([df_1.set_index("date"), df_2.set_index("date")], axis=1)
    print(f"concat horizontal -> {cote_a_cote.shape[0]} lignes, "
          f"colonnes : {list(cote_a_cote.columns)}")


# ---------------------------------------------------------------------------
# Programme principal
# ---------------------------------------------------------------------------

def joindre():
    """Enchaîne toutes les étapes de la partie C."""
    print("=" * 50)
    print(f"C.1 — Réunir les taux {DEVISE_1} et {DEVISE_2}")
    print("=" * 50)
    reunir_devises()

    print("\n" + "=" * 50)
    print("C.2 — Les quatre types de jointure")
    print("=" * 50)
    comparer_types_jointure()
    print("\n--- Attention à la duplication ---")
    montrer_duplication()

    print("\n" + "=" * 50)
    print("C.3 — merge, join ou concat ?")
    print("=" * 50)
    comparer_merge_join_concat()


if __name__ == "__main__":
    joindre()
