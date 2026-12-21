import json
import os
import pytest

from modele.model_sir import ModelSIR
from modele.model_sis import ModelSIS
from strategie.implementacje import TransmisjaStandardowa, TransmisjaZKwarantanna
from uslugi.silnik_symulacji import SilnikSymulacji
from uslugi.zapis_danych import RepozytoriumJSON
from wyjatki.bledy_symulacji import NiepoprawnyParametrError


def test_model_sir_zachowuje_populacje():
    strategia = TransmisjaStandardowa()
    model = ModelSIR(1000, 10, 0.3, 0.1, strategia)

    for _ in range(20):
        stan = model.wykonaj_krok()
        suma = stan["podatni"] + stan["zakazeni"] + stan["wyzdrowiali"]
        assert abs(suma - 1000) < 0.1


def test_model_sis_zachowuje_populacje():
    strategia = TransmisjaStandardowa()
    model = ModelSIS(1000, 10, 0.3, 0.1, strategia)

    for _ in range(20):
        stan = model.wykonaj_krok()
        suma = stan["podatni"] + stan["zakazeni"]
        assert stan["wyzdrowiali"] == 0
        assert abs(suma - 1000) < 0.1


def test_kwarantanna_zmniejsza_liczbe_zakazen():
    model_bez = ModelSIR(1000, 300, 0.4, 0.1, TransmisjaStandardowa())
    model_z = ModelSIR(1000, 300, 0.4, 0.1, TransmisjaZKwarantanna(0.2))

    stan_bez = model_bez.wykonaj_krok()
    stan_z = model_z.wykonaj_krok()

    assert stan_z["zakazeni"] < stan_bez["zakazeni"]


def test_blad_dla_zlych_parametrow():
    strategia = TransmisjaStandardowa()

    with pytest.raises(NiepoprawnyParametrError):
        ModelSIR(0, 0, 0.3, 0.1, strategia)

    with pytest.raises(NiepoprawnyParametrError):
        ModelSIR(1000, 1500, 0.3, 0.1, strategia)

    with pytest.raises(NiepoprawnyParametrError):
        ModelSIR(1000, 10, -0.2, 0.1, strategia)


def test_silnik_blad_dla_zlej_liczby_dni(tmp_path):
    repo = RepozytoriumJSON(str(tmp_path))
    silnik = SilnikSymulacji(repo)
    model = ModelSIR(1000, 10, 0.3, 0.1, TransmisjaStandardowa())

    with pytest.raises(NiepoprawnyParametrError):
        silnik.uruchom_pojedyncza(model, 0, "Test")


def test_zapis_wyniku_do_json(tmp_path):
    repo = RepozytoriumJSON(str(tmp_path))
    silnik = SilnikSymulacji(repo)
    model = ModelSIR(1000, 10, 0.3, 0.1, TransmisjaStandardowa())

    wynik = silnik.uruchom_pojedyncza(model, 5, "Scenariusz_Test")
    sciezka = wynik["zapisano_w"]

    assert os.path.exists(sciezka)
    assert len(wynik["przebieg"]) == 6 

    with open(sciezka, "r", encoding="utf-8") as plik:
        dane_z_pliku = json.load(plik)

    assert dane_z_pliku["scenariusz"] == "Scenariusz_Test"
    assert dane_z_pliku["model"] == "ModelSIR"
    assert dane_z_pliku["liczba_dni"] == 5


def test_uruchomienie_rownolegle(tmp_path):
    repo = RepozytoriumJSON(str(tmp_path))
    silnik = SilnikSymulacji(repo)

    zadania = [
        {
            "model": ModelSIR(1000, 10, 0.3, 0.1, TransmisjaStandardowa()),
            "dni": 5,
            "nazwa": "A",
        },
        {
            "model": ModelSIS(1000, 10, 0.3, 0.1, TransmisjaZKwarantanna(0.2)),
            "dni": 5,
            "nazwa": "B",
        },
    ]

    wyniki = silnik.uruchom_wiele_rownolegle(zadania)

    assert len(wyniki) == 2
    assert wyniki[0]["scenariusz"] == "A"
    assert wyniki[1]["scenariusz"] == "B"