"""Tests de l'extraction : une réponse sans taux ne doit pas écraser les données (aucun accès internet)."""

import pytest

from src import appel_api
from src.config import DEVISE_1, DEVISE_2, chemin_csv


@pytest.mark.parametrize("reponse", [{"rates": {}}, {"message": "not found"}])
def test_reponse_sans_taux_ne_remplace_pas_le_csv(tmp_path, monkeypatch, reponse):
    # On travaille dans un dossier temporaire : les vrais fichiers du projet ne sont pas touchés
    monkeypatch.chdir(tmp_path)
    (tmp_path / "donnees").mkdir()
    contenu = "date,taux\n2026-01-02,1.0350\n"
    for devise in [DEVISE_1, DEVISE_2]:
        (tmp_path / chemin_csv(devise)).write_text(contenu)

    # On remplace l'appel réseau par une fausse réponse sans taux
    monkeypatch.setattr(appel_api, "appeler_api", lambda url: reponse)

    appel_api.extraire()

    for devise in [DEVISE_1, DEVISE_2]:
        assert (tmp_path / chemin_csv(devise)).read_text() == contenu
        assert not (tmp_path / f"cache/reponse_{devise.lower()}.json").exists()
