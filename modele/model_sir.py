from .model_bazowy import ModelEpidemiczny

class ModelSIR(ModelEpidemiczny):
    def wykonaj_krok(self) -> dict:
        nowe_zakazenia = self._strategia.oblicz_nowe_zakazenia(
            self._podatni, self._zakazeni, self._populacja, self._beta
        )
        nowe_wyzdrowienia = self._gamma * self._zakazeni

        self._podatni -= nowe_zakazenia
        self._zakazeni += nowe_zakazenia - nowe_wyzdrowienia
        self._wyzdrowiali += nowe_wyzdrowienia
        return self.stan