"""Tests des indicateurs de risque, sur des séries construites à la main."""

import math

import numpy as np
import pandas as pd
import pytest

from src.risque import correlation, rendements_log, volatilite_annualisee, volatilite_glissante


def test_volatilite_annualisee():
    taux = pd.Series([1.10, 1.12, 1.09, 1.11, 1.15, 1.13])
    rendements = rendements_log(taux)

    # Calcul de référence fait « à la main » avec numpy
    attendus = np.log(taux.values[1:] / taux.values[:-1])
    assert rendements.values == pytest.approx(attendus)
    assert volatilite_annualisee(rendements) == pytest.approx(
        np.std(attendus, ddof=1) * math.sqrt(252)
    )


def test_volatilite_glissante():
    rendements = pd.Series([0.01, -0.01, 0.02, 0.00, -0.02])
    vol = volatilite_glissante(rendements, fenetre=3)

    assert vol.iloc[:2].isna().all()  # pas assez de jours pour une fenêtre de 3
    assert vol.iloc[-1] == pytest.approx(np.std([0.02, 0.00, -0.02], ddof=1) * math.sqrt(252))


def test_correlation_series_proportionnelles():
    # Deux taux qui évoluent exactement dans les mêmes proportions : corrélation de 1
    taux_1 = pd.Series([1.10, 1.12, 1.09, 1.11, 1.15])
    taux_2 = taux_1 * 0.75
    assert correlation(rendements_log(taux_1), rendements_log(taux_2)) == pytest.approx(1.0)
