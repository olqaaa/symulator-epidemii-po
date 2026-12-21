import io
import logging
import os
from typing import List, Literal

import matplotlib
matplotlib.use("Agg")  # tryb bezokienkowy, wymagany dla serwera
import matplotlib.pyplot as plt
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from modele.model_sir import ModelSIR
from modele.model_sis import ModelSIS
from strategie.implementacje import TransmisjaStandardowa, TransmisjaZKwarantanna
from uslugi.silnik_symulacji import SilnikSymulacji
from uslugi.zapis_danych import RepozytoriumJSON
from wyjatki.bledy_symulacji import NiepoprawnyParametrError

os.makedirs("logi", exist_ok=True)
logger = logging.getLogger("symulator")
logger.setLevel(logging.ERROR)
if not logger.handlers:
    handler_pliku = logging.FileHandler("logi/aplikacja.log", encoding="utf-8")
    format_logu = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler_pliku.setFormatter(format_logu)
    logger.addHandler(handler_pliku)

app = FastAPI(title="Symulator Modelu Epidemicznego")
repozytorium = RepozytoriumJSON("wyniki")
silnik = SilnikSymulacji(repozytorium)

DOSTEPNE_MODELE = {
    "SIR": ModelSIR,
    "SIS": ModelSIS,
}

DOSTEPNE_STRATEGIE = {
    "standardowa": TransmisjaStandardowa,
    "kwarantanna": TransmisjaZKwarantanna,
}


class DaneSymulacji(BaseModel):
    nazwa: str = "Domyślny"
    model: Literal["SIR", "SIS"] = "SIR"
    strategia: Literal["standardowa", "kwarantanna"] = "standardowa"
    populacja: int = Field(default=1000, gt=0)
    poczatkowi_zakazeni: int = Field(default=10, ge=0)
    beta: float = Field(default=0.3, gt=0, le=1)
    gamma: float = Field(default=0.1, gt=0, le=1)
    dni: int = Field(default=60, gt=0)
    prog_zakazen: float = Field(default=0.2, gt=0, le=1)


def stworz_model(dane: DaneSymulacji):
    nazwa_modelu = dane.model.upper()
    nazwa_strategii = dane.strategia.lower()

    if nazwa_modelu not in DOSTEPNE_MODELE:
        raise NiepoprawnyParametrError("Nieznany model: " + dane.model)

    if nazwa_strategii not in DOSTEPNE_STRATEGIE:
        raise NiepoprawnyParametrError("Nieznana strategia: " + dane.strategia)

    if nazwa_strategii == "kwarantanna":
        strategia = TransmisjaZKwarantanna(prog_zakazen=dane.prog_zakazen)
    else:
        klasa_strategii = DOSTEPNE_STRATEGIE[nazwa_strategii]
        strategia = klasa_strategii()

    klasa_modelu = DOSTEPNE_MODELE[nazwa_modelu]
    model = klasa_modelu(
        populacja=dane.populacja,
        poczatkowi_zakazeni=dane.poczatkowi_zakazeni,
        beta=dane.beta,
        gamma=dane.gamma,
        strategia=strategia,
    )
    return model


@app.exception_handler(NiepoprawnyParametrError)
async def obsluz_blad_parametru(request: Request, blad: NiepoprawnyParametrError):
    logger.error("Niepoprawny parametr: %s", str(blad))
    return JSONResponse(
        status_code=400,
        content={"blad": str(blad)},
    )


@app.exception_handler(Exception)
async def obsluz_inny_blad(request: Request, blad: Exception):
    logger.error("Nieoczekiwany błąd: %s", str(blad))
    return JSONResponse(
        status_code=500,
        content={"blad": "Wystąpił wewnętrzny błąd serwera."},
    )


@app.post("/symuluj")
def uruchom_symulacje(dane: DaneSymulacji):
    model = stworz_model(dane)
    wynik = silnik.uruchom_pojedyncza(
        model=model,
        dni=dane.dni,
        nazwa_scenariusza=dane.nazwa,
    )
    return wynik


@app.post("/symuluj/wsadowo")
def uruchom_symulacje_wsadowo(lista_danych: List[DaneSymulacji]):
    if len(lista_danych) == 0:
        raise NiepoprawnyParametrError("Lista scenariuszy nie może być pusta.")

    zadania = []
    for dane in lista_danych:
        model = stworz_model(dane)
        zadanie = {
            "model": model,
            "dni": dane.dni,
            "nazwa": dane.nazwa,
        }
        zadania.append(zadanie)

    wyniki = silnik.uruchom_wiele_rownolegle(zadania)
    return wyniki


@app.post("/symuluj/wykres")
def uruchom_symulacje_wykres(dane: DaneSymulacji = Depends()):
    wynik = uruchom_symulacje(dane)
    przebieg = wynik["przebieg"]

    dni = [krok["dzien"] for krok in przebieg]
    podatni = [krok["podatni"] for krok in przebieg]
    zakazeni = [krok["zakazeni"] for krok in przebieg]
    wyzdrowiali = [krok["wyzdrowiali"] for krok in przebieg]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(dni, podatni, label="Podatni (S)", linewidth=2)
    ax.plot(dni, zakazeni, label="Zakażeni (I)", linewidth=2)
    ax.plot(dni, wyzdrowiali, label="Wyzdrowiali (R)", linewidth=2)

    ax.set_title(f"Model {dane.model.upper()} | Strategia: {dane.strategia} ({dane.nazwa})")
    ax.set_xlabel("Dzień symulacji")
    ax.set_ylabel("Liczba osób")
    ax.legend()
    ax.grid(True, alpha=0.3)

    bufor = io.BytesIO()
    fig.savefig(bufor, format="png", bbox_inches="tight", dpi=150)
    plt.close(fig)
    bufor.seek(0)

    return Response(content=bufor.getvalue(), media_type="image/png")