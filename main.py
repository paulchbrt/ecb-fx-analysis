"""
Point d'entrée du projet : une commande unique avec des sous-commandes.

Exemples :
    python3 main.py extraire     # télécharge les taux depuis l'API de la BCE
    python3 main.py analyser     # analyse des taux avec pandas (séance 3)
    python3 main.py graphiques   # crée les graphiques PNG (séance 4)
"""

import argparse

from src.analyse import analyser
from src.appel_api import extraire
from src.graphiques import generer_graphiques


def main():
    """Lit la sous-commande tapée par l'utilisateur et lance l'étape correspondante."""
    parser = argparse.ArgumentParser(
        description="Analyse des taux de change de référence de la BCE"
    )
    sous_commandes = parser.add_subparsers(dest="commande", required=True)
    sous_commandes.add_parser("extraire", help="Télécharge les taux depuis l'API Frankfurter")
    sous_commandes.add_parser("analyser", help="Calcule les statistiques avec pandas")
    sous_commandes.add_parser("graphiques", help="Crée les graphiques PNG dans graphiques/")

    args = parser.parse_args()

    if args.commande == "extraire":
        extraire()
    elif args.commande == "analyser":
        analyser()
    elif args.commande == "graphiques":
        generer_graphiques()


if __name__ == "__main__":
    main()
