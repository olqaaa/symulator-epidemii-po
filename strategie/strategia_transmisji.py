from abc import ABC, abstractmethod

class StrategiaTransmisji(ABC):
    @abstractmethod
    def oblicz_nowe_zakazenia(self, podatni: float, zakazeni: float, populacja: int, wspolczynnik_beta: float) -> float:
        pass