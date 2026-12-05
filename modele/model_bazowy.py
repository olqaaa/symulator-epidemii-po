from abc import ABC, abstractmethod
from strategie.strategia_transmisji import StrategiaTransmisji
from wyjatki.bledy_symulacji import NiepoprawnyParametrError

class ModelEpidemiczny(ABC):
    def __init__(self, populacja: int, poczatkowi_zakazeni: int, beta: float, gamma: float, strategia: StrategiaTransmisji):
        if populacja <= 0 or poczatkowi_zakazeni < 0 or poczatkowi_zakazeni > populacja:
            raise NiepoprawnyParametrError("Nieprawidłowa liczebność populacji lub początkowa liczba zakażonych.")
        if beta < 0 or gamma < 0:
            raise NiepoprawnyParametrError("Współczynniki beta i gamma nie mogą być ujemne.")

        self._populacja = populacja
        self._podatni = float(populacja - poczatkowi_zakazeni)
        self._zakazeni = float(poczatkowi_zakazeni)
        self._wyzdrowiali = 0.0
        self._beta = beta
        self._gamma = gamma
        self._strategia = strategia

    @property
    def stan(self) -> dict:
        return {
            "podatni": round(self._podatni, 2),
            "zakazeni": round(self._zakazeni, 2),
            "wyzdrowiali": round(self._wyzdrowiali, 2)
        }

    @abstractmethod
    def wykonaj_krok(self) -> dict:
        """Oblicza jeden dzień symulacji i zwraca aktualny stan."""
        pass