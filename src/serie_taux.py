"""
Classe SerieTaux : les taux d'une devise et les calculs associés.
"""

import pandas as pd

from src.config import chemin_csv, colonne


class SerieTaux:
    """Regroupe les taux de change d'une devise et les calculs associés."""

    # Toutes les séries sont exprimées en devise pour 1 euro
    devise_base = "EUR"

    def __init__(self, devise, taux):
        """Crée une série à partir d'un code devise et d'une Series pandas indexée par date."""
        self.devise = devise
        self.taux = taux

    def moyenne(self):
        """Renvoie le taux moyen sur la période."""
        return self.taux.mean()

    def variation(self):
        """Renvoie la variation en % entre le premier et le dernier taux."""
        premier = self.taux.iloc[0]
        dernier = self.taux.iloc[-1]
        return (dernier / premier - 1) * 100

    def taux_a_date(self, date):
        """Renvoie le taux à une date donnée ('AAAA-MM-JJ'), ou None si pas de publication."""
        try:
            return self.taux.loc[pd.Timestamp(date)]
        except KeyError:
            return None


def charger_serie(devise):
    """Lit le CSV d'une devise et renvoie un objet SerieTaux."""
    df = pd.read_csv(chemin_csv(devise), parse_dates=["date"], index_col="date")
    return SerieTaux(devise, df[colonne(devise)])

