"""
Paramètres communs à tout le projet.

C'est le SEUL fichier à modifier pour changer de devises ou de période :
tous les autres fichiers lisent leurs réglages ici.
"""

DEVISE_1 = "USD"
DEVISE_2 = "GBP"  

DEBUT = "2026-01-01"
FIN = "2026-09-01"


def chemin_csv(devise):
    """Renvoie le chemin du CSV d'une devise, par exemple donnees/taux_usd.csv."""
    return f"donnees/taux_{devise.lower()}.csv"


def colonne(devise):
    """Renvoie le nom de la colonne des taux d'une devise, par exemple taux_usd."""
    return f"taux_{devise.lower()}"
