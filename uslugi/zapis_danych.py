from abc import ABC, abstractmethod
from datetime import datetime
import json
import os
from typing import Any, Dict


class RepozytoriumWynikow(ABC):
    """Interfejs abstrakcyjny definiujący kontrakt zapisu wyników symulacji."""

    @abstractmethod
    def zapisz(self, dane_symulacji: Dict[str, Any]) -> str:
        pass


class RepozytoriumJSON(RepozytoriumWynikow):
    """Implementacja zapisująca wyniki każdej symulacji do osobnego pliku JSON."""

    def __init__(self, katalog: str = "wyniki"):
        self._katalog = katalog
        os.makedirs(self._katalog, exist_ok=True)

    def zapisz(self, dane_symulacji: Dict[str, Any]) -> str:
        znacznik_czasu = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        nazwa_pliku = f"symulacja_{znacznik_czasu}.json"
        sciezka = os.path.join(self._katalog, nazwa_pliku)

        with open(sciezka, mode="w", encoding="utf-8") as plik:
            json.dump(dane_symulacji, plik, ensure_ascii=False, indent=4)

        return sciezka