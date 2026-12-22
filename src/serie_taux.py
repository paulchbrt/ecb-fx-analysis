"""
Séance 4 — Partie B : la programmation orientée objet (classe SerieTaux, dataclass).
"""

from dataclasses import dataclass, field

import pandas as pd

from src.config import DEVISE_1, DEVISE_2, chemin_csv, colonne


# ============================================
# B.1 — Votre première classe
# ============================================

class SerieTaux:
    """Regroupe les taux de change d'une devise et les calculs associés."""

    # Attribut de CLASSE : partagé par toutes les séries (toutes sont en base euro)
    devise_base = "EUR"

    def __init__(self, devise, taux):
        """Crée une série à partir d'un code devise et d'une Series pandas indexée par date."""
        # Attributs d'INSTANCE : propres à chaque objet
        self.devise = devise
        self.taux = taux
        self.commentaires = []  # liste propre à chaque objet (la bonne façon de faire)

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

    def ajouter_commentaire(self, texte):
        """Ajoute un commentaire à cette série uniquement."""
        self.commentaires.append(texte)


def charger_serie(devise):
    """Lit le CSV d'une devise et renvoie un objet SerieTaux."""
    df = pd.read_csv(chemin_csv(devise), parse_dates=["date"], index_col="date")
    return SerieTaux(devise, df[colonne(devise)])


# ============================================
# B.2 — Le piège de la liste en attribut de classe
# ============================================

class SerieTauxPiege:
    """Version volontairement FAUSSE : la liste est déclarée en attribut de classe."""

    commentaires = []  # une seule liste, partagée par TOUS les objets !

    def __init__(self, devise):
        self.devise = devise

    def ajouter_commentaire(self, texte):
        self.commentaires.append(texte)


# ============================================
# B.3 — La même classe en dataclass
# ============================================

@dataclass
class SerieTauxDC:
    """Version dataclass : __init__ est écrit automatiquement par Python."""

    devise: str
    taux: pd.Series = field(repr=False)  # repr=False : on n'affiche pas les centaines de taux
    commentaires: list = field(default_factory=list)  # une nouvelle liste pour chaque objet

    def moyenne(self):
        """Renvoie le taux moyen sur la période."""
        return self.taux.mean()


if __name__ == "__main__":

    # --- B.1 : une première instance ---
    serie_1 = charger_serie(DEVISE_1)
    print(f"Devise : {serie_1.devise} (base {serie_1.devise_base})")
    print(f"Moyenne : {serie_1.moyenne():.4f}")
    print(f"Variation sur la période : {serie_1.variation():.2f} %")
    print(f"Taux le 2026-01-05 : {serie_1.taux_a_date('2026-01-05')}")
    print(f"Taux le 2026-01-03 (samedi) : {serie_1.taux_a_date('2026-01-03')}")

    # --- B.2 : plusieurs instances ---
    serie_2 = charger_serie(DEVISE_2)
    for serie in [serie_1, serie_2]:
        print(f"{serie.devise} : moyenne {serie.moyenne():.4f}, variation {serie.variation():.2f} %")

    # Attribut de classe : le même pour tout le monde
    print(f"\nDevise de base {serie_1.devise} : {serie_1.devise_base} | "
          f"{serie_2.devise} : {serie_2.devise_base}")

    # Attribut d'instance (liste créée dans __init__) : chacun la sienne
    serie_1.ajouter_commentaire(f"Commentaire sur {serie_1.devise}")
    print(f"Commentaires {serie_1.devise} : {serie_1.commentaires}")
    print(f"Commentaires {serie_2.devise} : {serie_2.commentaires}")

    # Le piège : liste déclarée en attribut de classe
    a = SerieTauxPiege(DEVISE_1)
    b = SerieTauxPiege(DEVISE_2)
    a.ajouter_commentaire(f"Commentaire ajouté sur {DEVISE_1} uniquement")
    print(f"\nPiège - commentaires {DEVISE_1} : {a.commentaires}")
    print(f"Piège - commentaires {DEVISE_2} : {b.commentaires}")  # il apparaît aussi ici !

    # --- B.3 : dataclass ---
    serie_dc = SerieTauxDC(DEVISE_1, serie_1.taux)
    print("\nDataclass :", serie_dc)
    print(f"Moyenne (dataclass) : {serie_dc.moyenne():.4f}")
