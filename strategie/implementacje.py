from .strategia_transmisji import StrategiaTransmisji

class TransmisjaStandardowa(StrategiaTransmisji):
    def oblicz_nowe_zakazenia(self, podatni: float, zakazeni: float, populacja: int, wspolczynnik_beta: float) -> float:
        return (wspolczynnik_beta * podatni * zakazeni) / populacja

class TransmisjaZKwarantanna(StrategiaTransmisji):
    def __init__(self, prog_zakazen: float = 0.2):
        self._prog_zakazen = prog_zakazen

    def oblicz_nowe_zakazenia(self, podatni: float, zakazeni: float, populacja: int, wspolczynnik_beta: float) -> float:
        # Po przekroczeniu progu zakażeń współczynnik transmisji spada o połowę
        aktywne_beta = wspolczynnik_beta * 0.5 if (zakazeni / populacja) > self._prog_zakazen else wspolczynnik_beta
        return (aktywne_beta * podatni * zakazeni) / populacja