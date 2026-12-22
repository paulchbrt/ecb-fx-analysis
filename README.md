# Analyse des taux de change de la BCE (EUR/USD, EUR/GBP)

Outil en ligne de commande, écrit en Python, qui :

1. **récupère** les taux de change de référence publiés chaque jour ouvré par la Banque centrale européenne, via l'API [Frankfurter](https://frankfurter.dev) ;
2. **nettoie** les données : calendrier des jours ouvrés, jours fériés comblés par forward-fill ;
3. **analyse** les tendances : variation sur la période, moyenne mobile, statistiques mensuelles ;
4. **mesure le risque** : volatilité annualisée, volatilité glissante, corrélation entre devises ;
5. **produit des graphiques** en PNG.

Période étudiée : du 1er janvier au 1er septembre 2026 (171 jours de publication), pour l'euro face au dollar américain et à la livre sterling.

Outils : Python 3.11+, pandas, numpy, matplotlib, pytest, argparse et logging.

## Installation

```bash
git clone https://github.com/paulchbrt/ecb-fx-analysis.git
cd ecb-fx-analysis
python3 -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Utilisation

Lancez toutes les commandes depuis la racine du projet :

```bash
python main.py extraire     # télécharge les taux (cache/, donnees/, journal dans app.log)
python main.py analyser     # statistiques, jours fériés comblés, moyenne mobile, moyennes mensuelles
python main.py graphiques   # crée les figures PNG dans graphiques/
python main.py risque       # volatilité annualisée, volatilité glissante 30 j, corrélation
```

Les données de la période étudiée sont déjà incluses dans `donnees/`. `extraire` n'est utile que pour les télécharger à nouveau. Elle demande une connexion internet. `python main.py --help` liste les commandes.

Les devises et la période se règlent à un seul endroit, `src/config.py` (`DEVISE_1`, `DEVISE_2`, `DEBUT`, `FIN`).

### Tests

```bash
pytest -v
```

Les tests n'utilisent pas internet. Ils vérifient la variation sur la période, le comblement des jours fériés, la base 100, la volatilité annualisée, la volatilité glissante et la corrélation, sur de petites séries construites à la main.

## Méthode

| Indicateur | Calcul |
|---|---|
| Variation sur la période | (dernier taux / premier taux − 1) × 100 |
| Jours fériés | calendrier lundi-vendredi, jours manquants comblés avec le dernier taux connu (forward-fill) |
| Base 100 | taux / premier taux × 100, pour comparer deux devises de niveaux différents |
| Rendement quotidien | rₜ = ln(Pₜ / Pₜ₋₁) (rendement logarithmique) |
| Volatilité annualisée | écart-type des rₜ × √252 (252 jours de cotation par an) |
| Volatilité glissante | même calcul, sur les 30 derniers jours publiés |
| Corrélation | coefficient de Pearson entre les rendements quotidiens des deux devises |

Les indicateurs de risque sont calculés **uniquement sur les jours réellement publiés**. Un jour férié comblé recopierait le taux de la veille et créerait un faux rendement nul, ce qui ferait baisser artificiellement la volatilité.

## Résultats

Période : 31/12/2025 → 01/09/2026, 171 jours publiés. Le 31/12/2025 est le dernier taux publié avant la date de début, et l'API le renvoie comme point de départ. 4 jours ouvrés n'ont pas eu de publication (1er janvier, Vendredi saint, lundi de Pâques, 1er mai).

| | EUR/USD | EUR/GBP |
|---|---|---|
| Premier taux (31/12/2025) | 1,1750 | 0,8726 |
| Dernier taux (01/09/2026) | 1,1590 | 0,8566 |
| Variation sur la période | −1,36 % | −1,84 % |
| Taux moyen | 1,1624 | 0,8640 |
| Minimum | 1,1340 (24/06) | 0,8487 (16/07) |
| Maximum | 1,1974 (28/01) | 0,8763 (27/02) |
| Volatilité quotidienne | 0,36 % | 0,20 % |
| **Volatilité annualisée** | **5,78 %** | **3,12 %** |
| Volatilité glissante 30 j (min – max) | 3,97 % – 8,55 % | 1,66 % – 4,71 % |

**Corrélation des rendements quotidiens EUR/USD – EUR/GBP : 0,05**

Lecture :
- **Change** : l'euro s'est légèrement déprécié face aux deux devises sur la période, car on obtient moins de dollars et de livres pour 1 euro.
- **Volatilité** : EUR/USD a été près de deux fois plus volatil qu'EUR/GBP, avec un pic au printemps (avril-mai).
- **Corrélation** : elle est quasi nulle. Sur cette période, les mouvements quotidiens des deux paires ont été presque indépendants.

## Graphiques

Évolution du taux EUR/USD :

![Évolution EUR/USD](graphiques/evolution_usd.png)

Comparaison des deux devises en base 100 :

![Comparaison en base 100](graphiques/comparaison_devises.png)

Distribution des variations quotidiennes :

![Histogrammes des variations](graphiques/variations.png)

Volatilité annualisée glissante sur 30 jours :

![Volatilité glissante](graphiques/volatilite_glissante.png)

## Limites

- **Période courte** : 8 mois et 170 rendements quotidiens. Les estimations sont donc bruitées. Par exemple, l'erreur type d'une corrélation est d'environ 1/√170 ≈ 0,08, donc 0,05 ne se distingue pas statistiquement de 0.
- **Un taux par jour** : ce sont les taux de référence de la BCE, fixés vers 14 h 10. Ils ne reflètent ni les mouvements intrajournaliers, ni les cotations de marché (bid/ask).
- **Hypothèses de l'annualisation** : la règle du √252 suppose des rendements indépendants et de même loi d'un jour à l'autre. Le nombre de 252 jours est une convention.
- **Pas de volatilité de week-end** : les rendements après un week-end ou un jour férié couvrent plusieurs jours calendaires, mais ils sont traités comme des rendements quotidiens.
- **Données figées** : les résultats correspondent aux CSV inclus dans le dépôt, avec des données au 01/09/2026. Relancer `extraire` avec une autre période change les chiffres.
- **Analyse détaillée sur une seule devise** : `analyser` et la courbe d'évolution portent sur la première devise (USD). La seconde n'apparaît que dans les comparaisons et l'analyse de risque.

## Structure du dépôt

```
├── main.py              Point d'entrée (sous-commandes argparse)
├── requirements.txt     Dépendances, versions figées
├── pytest.ini           Configuration des tests
├── src/
│   ├── config.py        Devises et période étudiées
│   ├── appel_api.py     Appel à l'API, cache, CSV et journalisation
│   ├── analyse.py       Statistiques, forward-fill, moyenne mobile, moyennes mensuelles
│   ├── serie_taux.py    Classe SerieTaux (taux d'une devise)
│   ├── jointures.py     Réunion des deux devises sur la date
│   ├── graphiques.py    Graphiques matplotlib
│   └── risque.py        Volatilité et corrélation
├── tests/               Tests pytest (sans accès internet)
├── donnees/             CSV des taux
├── cache/               Réponses brutes de l'API
└── graphiques/          Figures PNG
```

## Contexte

Projet réalisé en groupe (Isabelle Boumansour, Axel Billotta, Paul Chabert) dans le cours de Python du Magistère BFA (Université Paris Dauphine-PSL), puis extrait et prolongé par Paul Chabert (analyse de risque, tests).

## Licence

Voir [LICENSE](LICENSE).
