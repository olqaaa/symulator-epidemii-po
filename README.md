# Symulator Modelu Epidemicznego

Projekt zaliczeniowy z przedmiotu **Programowanie Obiektowe** (Politechnika Poznańska — Instytut Informatyki).  
Aplikacja realizuje **Temat nr 7: Symulator modelu epidemicznego**, umożliwiając symulację rozprzestrzeniania się chorób zakaźnych (modele SIR oraz SIS) z wykorzystaniem wymiennych strategii transmisji, REST API oraz wielowątkowości.

---

## Zespół projektowy
* **olqaaa** — architektura klas, wyjątki, strategie transmisji, modele epidemiczne (SIR, SIS), dokumentacja.
* **Współautor** — warstwa usług (silnik symulacji, wielowątkowość), trwałość danych (JSON), REST API (FastAPI) i logowanie.

---

## Architektura i struktura projektu

```text
symulator-epidemii-po/
├── main.py                      # Punkt startowy aplikacji, REST API (FastAPI) oraz logowanie błędów
├── test_symulator.py            # Testy jednostkowe (pytest)
├── requirements.txt             # Lista zależności projektu
├── wyjatki/
│   ├── __init__.py
│   └── bledy_symulacji.py       # Własny wyjątek: NiepoprawnyParametrError
├── strategie/
│   ├── __init__.py
│   ├── strategia_transmisji.py  # Interfejs: StrategiaTransmisji (ABC)
│   └── implementacje.py         # Implementacje: TransmisjaStandardowa, TransmisjaZKwarantanna
├── modele/
│   ├── __init__.py
│   ├── model_bazowy.py          # Klasa abstrakcyjna: ModelEpidemiczny (ABC)
│   ├── model_sir.py             # Model SIR (Podatni -> Zarażeni -> Wyzdrowiali)
│   └── model_sis.py             # Model SIS (Podatni -> Zarażeni -> Podatni)
├── uslugi/
│   ├── __init__.py
│   ├── silnik_symulacji.py      # Silnik obliczeniowy + przetwarzanie równoległe (ThreadPoolExecutor)
│   └── zapis_danych.py          # Warstwa trwałości danych (RepozytoriumJSON)
├── wyniki/                      # Wygenerowane raporty z symulacji w formacie JSON
└── logi/
    └── aplikacja.log            # Trwały dziennik błędów aplikacji
```

---

## Realizacja kryteriów oceny

| Kryterium projektowe | Sposób realizacji w projekcie | Plik / Klasa |
| :--- | :--- | :--- |
| **1a. Hermetyzacja** | Prywatne/chronione atrybuty (`_populacja`, `_podatni`, `_zakazeni`, `_wyzdrowiali`) udostępniane na zewnątrz wyłącznie przez właściwość `@property def stan`. | `modele/model_bazowy.py` (`ModelEpidemiczny`) |
| **1b. Klasa abstrakcyjna** | Klasa `ModelEpidemiczny(ABC)` przechowująca wspólny stan populacji, walidację danych oraz abstrakcyjną metodę `wykonaj_krok()`. | `modele/model_bazowy.py` |
| **1c. Interfejs i min. 2 implementacje** | Klasa abstrakcyjna `StrategiaTransmisji(ABC)` (pełniąca rolę interfejsu) oraz dwie klasy implementujące: `TransmisjaStandardowa` i `TransmisjaZKwarantanna`. | `strategie/strategia_transmisji.py`<br>`strategie/implementacje.py` |
| **1d. Polimorfizm (Wzorzec Strategii)** | Dynamiczny dobór modelu epidemicznego oraz strategii transmisji na etapie wywołania symulacji bez ingerencji w kod silnika. | `uslugi/silnik_symulacji.py`<br>`main.py` |
| **1e. Organizacja w pakiety** | Logiczny podział kodu na pakiety z plikami `__init__.py`: `modele`, `strategie`, `uslugi`, `wyjatki`. | Struktura katalogów |
| **1f. Zasady SOLID** | **SRP** (rozdzielenie matematyki modeli, zapisu plików i API), **OCP** (rozszerzanie przez dziedziczenie), **DIP** (`SilnikSymulacji` operuje na abstrakcjach `ModelEpidemiczny` i `RepozytoriumWynikow`). | Cały projekt |
| **1g. Rozszerzalność bez zmiany przebiegu** | Dodanie nowego modelu (np. SEIR) lub strategii wymaga jedynie utworzenia nowej klasy dziedziczącej po bazowej i zarejestrowania jej w fabryce, bez modyfikacji pętli symulacji. | `modele/`, `strategie/`, `main.py` |
| **2. Poprawność funkcjonalna** | Weryfikacja obliczeń (zachowanie liczebności populacji, wpływ kwarantanny, obsługa błędów) za pomocą testów jednostkowych. | `test_symulator.py` |
| **3. Trwałość danych** | Automatyczny zapis pełnego przebiegu każdej symulacji do plików `.json` w katalogu `wyniki/`. | `uslugi/zapis_danych.py` (`RepozytoriumJSON`) |
| **4. Interfejs (REST API)** | Endpointy `POST /symuluj` oraz `POST /symuluj/wsadowo` w FastAPI z interaktywną dokumentacją Swagger UI (`/docs`). | `main.py` |
| **5. Wyniki ustrukturyzowane** | Zwracanie wyników dzień po dniu w ustrukturyzowanym formacie JSON gotowym do odczytu przez systemy zewnętrzne. | `main.py` |
| **6. Obsługa błędów i logowanie** | Własny wyjątek `NiepoprawnyParametrError`, globalny handler HTTP 400 w API oraz trwały zapis błędów do pliku `logi/aplikacja.log`. | `wyjatki/bledy_symulacji.py`<br>`main.py` |
| **8. Wielowątkowość (bonus)** | Równoległe uruchamianie wielu scenariuszy symulacji jednocześnie przy użyciu puli wątków `ThreadPoolExecutor`. | `uslugi/silnik_symulacji.py` |

---

## Uruchomienie aplikacji

1. **Utworzenie i aktywacja środowiska wirtualnego:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux / macOS:
   source .venv/bin/activate
   ```

2. **Instalacja zależności:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Uruchomienie serwera REST API:**
   ```bash
   uvicorn main:app --reload
   ```
   Interaktywny panel testowy (Swagger UI) jest dostępny w przeglądarce pod adresem:  
   **`http://127.0.0.1:8000/docs`**

4. **Uruchomienie testów jednostkowych:**
   ```bash
   pytest
   ```