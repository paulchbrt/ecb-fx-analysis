"""Tests des calculs d'analyse, sur de petites séries fictives (aucun accès internet)."""

import pandas as pd
import pytest

from src.analyse import COLONNE, combler_jours_ouvres
from src.graphiques import base_100
from src.serie_taux import SerieTaux


def creer_df(dates, taux):
    """Construit un DataFrame au même format que celui lu depuis les CSV."""
    df = pd.DataFrame({COLONNE: taux}, index=pd.to_datetime(dates))
    df.index.name = "date"
    return df


def test_serie_taux_moyenne_et_variation():
    taux = pd.Series(
        [1.00, 0.95, 1.10],
        index=pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07"]),
    )
    serie = SerieTaux("USD", taux)

    # (1,00 + 0,95 + 1,10) / 3 = 1,0167
    assert serie.moyenne() == pytest.approx(3.05 / 3)
    # De 1,00 à 1,10 : +10 %, quelles que soient les valeurs intermédiaires
    assert serie.variation() == pytest.approx(10.0)


def test_forward_fill_jour_ferie():
    # Le mardi 6 janvier manque (jour férié fictif) ; le week-end du 10-11 janvier
    # ne doit pas être ajouté, car la BCE ne publie jamais le samedi ni le dimanche.
    df = creer_df(
        ["2026-01-05", "2026-01-07", "2026-01-08", "2026-01-09", "2026-01-12"],
        [1.10, 1.12, 1.13, 1.14, 1.15],
    )
    complet = combler_jours_ouvres(df)

    assert len(complet) == 6  # 5 jours publiés + 1 jour férié comblé
    assert complet.loc["2026-01-06", COLONNE] == 1.10  # valeur du lundi recopiée
    assert pd.Timestamp("2026-01-10") not in complet.index  # samedi absent
    assert not complet[COLONNE].isna().any()


def test_base_100():
    taux = pd.Series([0.80, 0.84, 0.76])
    indice = base_100(taux)

    assert indice.iloc[0] == pytest.approx(100)
    assert indice.iloc[1] == pytest.approx(105)  # +5 %
    assert indice.iloc[2] == pytest.approx(95)   # -5 %
