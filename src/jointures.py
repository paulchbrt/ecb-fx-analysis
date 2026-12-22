"""
Réunit les taux des deux devises en un seul DataFrame (jointure sur la date).

Entrée : les CSV des deux devises (créés par l'étape d'extraction : python main.py extraire).
"""

from pathlib import Path

import pandas as pd

from src.config import DEVISE_1, DEVISE_2, chemin_csv


def charger_devise(devise):
    """Renvoie un DataFrame (colonnes : date, taux_<devise>) pour une devise."""
    chemin = chemin_csv(devise)
    if not Path(chemin).exists():
        raise FileNotFoundError(
            f"{chemin} introuvable : lancez d'abord 'python main.py extraire'."
        )
    return pd.read_csv(chemin, parse_dates=["date"])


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

    return fusion

