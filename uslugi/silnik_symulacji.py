from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List

from modele.model_bazowy import ModelEpidemiczny
from uslugi.zapis_danych import RepozytoriumWynikow
from wyjatki.bledy_symulacji import NiepoprawnyParametrError


class SilnikSymulacji:
    """Klasa zarządzająca przebiegiem pojedynczych oraz równoległych symulacji."""

    def __init__(self, repozytorium: RepozytoriumWynikow):
        self._repozytorium = repozytorium

    def uruchom_pojedyncza(
        self,
        model: ModelEpidemiczny,
        dni: int,
        nazwa_scenariusza: str = "Domyślny",
    ) -> Dict[str, Any]:
        if dni <= 0:
            raise NiepoprawnyParametrError(
                "Liczba dni symulacji musi być większa od zera."
            )

        historia = [{"dzien": 0, **model.stan}]

        for dzien in range(1, dni + 1):
            nowy_stan = model.wykonaj_krok()
            historia.append({"dzien": dzien, **nowy_stan})

        wynik: Dict[str, Any] = {
            "scenariusz": nazwa_scenariusza,
            "model": model.__class__.__name__,
            "liczba_dni": dni,
            "przebieg": historia,
        }

        sciezka_pliku = self._repozytorium.zapisz(wynik)
        wynik["zapisano_w"] = sciezka_pliku
        return wynik

    def uruchom_wiele_rownolegle(
        self, zadania: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Uruchamia wiele scenariuszy symulacji równolegle w puli wątków."""
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [
                executor.submit(
                    self.uruchom_pojedyncza,
                    zadanie["model"],
                    zadanie["dni"],
                    zadanie.get("nazwa", f"Scenariusz_{indeks + 1}"),
                )
                for indeks, zadanie in enumerate(zadania)
            ]
            return [future.result() for future in futures]