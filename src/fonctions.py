"""
Séance 2 — Partie A : découper le traitement en fonctions.

A.1 : lire le CSV, calculer la moyenne, le minimum et le maximum.
A.2 : comparer avec la fonction mean du module statistics.
"""

import csv
from statistics import mean

from src.config import DEVISE_1, chemin_csv


def lire_taux(chemin_fichier):
    """Lit un fichier CSV de taux et renvoie une liste de couples (date, taux)."""
    donnees = []
    with open(chemin_fichier, "r") as fichier:
        lecteur = csv.reader(fichier)
        next(lecteur)  # on saute la ligne d'en-tête
        for ligne in lecteur:
            date = ligne[0]
            taux = float(ligne[1])
            donnees.append((date, taux))
    return donnees


def calculer_moyenne(liste_taux):
    """Calcule la moyenne d'une liste de taux."""
    somme = 0
    for taux in liste_taux:
        somme += taux
    return somme / len(liste_taux)


def min_max_taux(liste_taux):
    """Renvoie un couple (taux_min, taux_max) à partir d'une liste de taux."""
    taux_min = min(liste_taux)
    taux_max = max(liste_taux)
    return taux_min, taux_max


if __name__ == "__main__":
    # Ce bloc ne s'exécute que si on lance ce fichier directement,
    # pas quand un autre fichier importe ses fonctions.

    # On lit le fichier CSV créé à l'étape d'extraction
    donnees = lire_taux(chemin_csv(DEVISE_1))

    # On extrait uniquement les taux (sans les dates)
    taux_seuls = [taux for (date, taux) in donnees]

    # Notre propre fonction de moyenne
    moyenne_maison = calculer_moyenne(taux_seuls)
    print(f"Moyenne (fonction maison) : {moyenne_maison}")

    # A.2 — Comparaison avec la fonction mean() du module statistics
    moyenne_statistics = mean(taux_seuls)
    print(f"Moyenne (module statistics) : {moyenne_statistics}")

    # Min et max
    taux_min, taux_max = min_max_taux(taux_seuls)
    print(f"Taux minimum : {taux_min}")
    print(f"Taux maximum : {taux_max}")
