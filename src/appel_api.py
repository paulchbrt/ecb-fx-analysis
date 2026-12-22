"""
Récupération des taux de change de la BCE (séances 1 et 2, réunies et mises en fonction).

Pour chaque devise : appel à l'API Frankfurter protégé par try/except, journalisation
dans app.log, réponse brute enregistrée dans cache/ et CSV simple dans donnees/.
"""

import csv
import json
import logging
import urllib.error
import urllib.request
from pathlib import Path

from src.config import DEBUT, DEVISE_1, DEVISE_2, FIN, chemin_csv, colonne


def appeler_api(url):
    """Envoie la requête à l'API et renvoie la réponse sous forme de dictionnaire."""
    # L'en-tête User-Agent évite le refus (erreur 403) de certaines requêtes Python
    requete = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(requete) as reponse:
        return json.loads(reponse.read())


def enregistrer(devise, donnees):
    """Enregistre la réponse brute dans cache/ et un CSV simple dans donnees/."""
    with open(f"cache/reponse_{devise.lower()}.json", "w") as f:
        json.dump(donnees, f, indent=2)

    chemin = chemin_csv(devise)
    with open(chemin, "w", newline="") as f:
        ecrivain = csv.writer(f)
        ecrivain.writerow(["date", colonne(devise)])
        for date, valeurs in donnees["rates"].items():
            ecrivain.writerow([date, valeurs[devise]])
    return chemin


def extraire():
    """Télécharge et enregistre les taux des deux devises du groupe."""
    # Configuré ici (et non en haut du fichier) pour que seules les étapes
    # d'extraction écrivent dans app.log
    logging.basicConfig(
        filename="app.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )
    Path("cache").mkdir(exist_ok=True)
    Path("donnees").mkdir(exist_ok=True)

    for devise in [DEVISE_1, DEVISE_2]:
        url = f"https://api.frankfurter.app/{DEBUT}..{FIN}?from=EUR&to={devise}"
        try:
            logging.info(f"Appel à l'API pour {devise} : {url}")
            donnees = appeler_api(url)

        except urllib.error.HTTPError as erreur:
            logging.error(f"Erreur HTTP {erreur.code} pour {devise}")
            print(f"Erreur : le serveur a refusé la requête pour {devise} (code {erreur.code})")

        except urllib.error.URLError as erreur:
            logging.error(f"Pas de connexion au serveur : {erreur.reason}")
            print("Erreur : impossible de joindre l'API. Vérifie la connexion internet.")

        except json.JSONDecodeError:
            logging.warning(f"Réponse illisible (JSON invalide) pour {devise}")
            print(f"Erreur : la réponse reçue pour {devise} est illisible.")

        else:
            # Exécuté seulement si aucune erreur n'a eu lieu dans le try
            if not donnees.get("rates"):
                logging.warning(f"Réponse vide pour {devise}")
            chemin = enregistrer(devise, donnees)
            logging.info(f"{len(donnees['rates'])} taux {devise} enregistrés dans {chemin}")
            print(f"{devise} : {len(donnees['rates'])} taux enregistrés dans {chemin}")


if __name__ == "__main__":
    extraire()
