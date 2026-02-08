# Symulator Zderzeń Kulistych Obiektów

## Dane autora
**Autor:** Bartosz Grzanka
---

## Cel i opis projektu

### Główny cel projektu
Celem projektu jest zaprojektowanie i implementacja graficznego symulatora zderzeń nienachodzących na siebie kulistych obiektów na ograniczonej dwuwymiarowej płaszczyźnie, uwzględniającego masę, prędkość oraz stałe siły działające na obiekty. Symulacja powinna być wykonywana krokami, gdzie pojedynczy krok odpowiada niewielkiej, możliwej do konfiguracji przez użytkownika jednostce czasu.

### Dodatkowy cel projektu (jakościowy)
Docelowo cała symulacja powinna być jak najbardziej dokładna i zapewniać stabilność silnika fizycznego nawet w skrajnych warunkach brzegowych i przy nietypowych danych wejściowych.

### Opis projektu
Symulator pozwala na dokładne przedstawienie ruchu dowolnej liczby kulistych obiektów na konfigurowalnej planszy dwuwymiarowej. Użytkownik ma pełną kontrolę nad tym, jak przebiega symulacja. Może dodać nieograniczoną liczbę obiektów, skonfigurować ich średnice, masę, pozycje, siłę, prędkość i kolor, bądź je usunąć. Również umożliwiona jest pełna kontrola nad symulacją poprzez konfigurowalny skok oraz czas symulacji (ile sekund chcemy zasymulować).
Fizyka projektu, została możliwie jak najbardziej dopracowana, tak aby zagwarantować największą precyzję i stabilność działania nawet przy skrajnych danych wejściowych.

---

## Podział programu na klasy i opis klas

### 1. `object.py` - Klasa `Ball`
**Odpowiedzialność:** Reprezentuje pojedynczy kulisty obiekt w symulacji wraz z jego podstawowymi właściwościami (średnica, masa, prędkość, siła, pozycja, kolor).

### 2. `board.py` - Klasa `Board`
**Odpowiedzialność:**  Zarządza obszarem symulacji i wizualizacją kul. Odpowiada za prawidłowe dodanie kuli na jej powierzchnię – sprawdza, czy nowa kula nie nachodzi na inną oraz czy mieści się w granicach obszaru symulacji. Jest to **Układ współrzędnych:** plansza posiada układ współrzędnych z punktem (0,0) w centrum. Konwertuje pozycje fizyczne (metry) na pozycje ekranowe (piksele).

### 3. `physic_engine.py` - Klasa `PhysicEngine`
**Odpowiedzialność:** Silnik obliczeniowy symulacji. Implementuje fizykę – ruch kul, wykrywanie kolizji i rozwiązywanie zderzeń. Wykorzystuje **Adaptive Substepping** i **Continuous Collision Detection (CCD)** do precyzyjnego wykrywania kolizji i zapobiegania tunelowaniu. Implementuje standardową formułę zderzeń sprężystych 2D z zachowaniem pędu i energii. Wszystkie obliczenia są wykonywane na typie `Decimal`.

### 4. `buttons.py` - Klasy GUI
**Odpowiedzialność:** Zestaw klas odpowiedzialnych za interfejs użytkownika, umożliwiających interakcję z symulacją (dodawanie/usuwanie kul, konfiguracja parametrów, sterowanie).
Klasy:

**Klasy:**
* **`Button`** – Tworzy klikalny przycisk z efektem hover do nawigacji.
* **`BallModal`** – Modalne okno do tworzenia nowych kul. Zbiera dane: średnica, masa, prędkość, siła, pozycja, kolor.
* **`SingleInput`** – Okno dialogowe do wprowadzania pojedynczej wartości.
* **`ObjectInspector`** – Panel do zarządzania obiektami. Umożliwia przeglądanie listy aktywnych kul oraz usuwanie ich bez konieczności ręcznego wpisywania indeksu.

### 5. `userinput.py` - Klasa `InputBox`
**Odpowiedzialność:** Pole tekstowe umożliwiające wprowadzanie danych przez użytkownika do symulacji.

### 6. `simulation.py` - Klasa `SimulationGame`
**Odpowiedzialność:** Koordynuje działanie wszystkich komponentów (fizyka, plansza, GUI), zarządza pętlą gry, interfejsem użytkownika i renderowaniem grafiki. Używa stałego kroku czasowego dla deterministycznej symulacji. Obsługuje wszystkie zdarzenia GUI.
---

## Instrukcja użytkownika

### Wymagania systemowe
* Python 3.8 lub nowszy
* Biblioteki: `pygame`, [`pytest` dla testów]
* Zainstalowane zależności z `requirements.txt`:
    ```bash
    pip install -r requirements.txt
    ```

### Uruchomienie programu
1.  Zainstaluj zależności (jeśli nie są zainstalowane).
2.  Uruchom program:
    ```bash
    python simulation.py
    ```

### Interfejs użytkownika
Program otwiera okno z planszą symulacji i panelem przycisków po prawej stronie.

#### Przyciski i funkcje:
    Aby zamknąć okno dialogowe, kliknij ponownie przycisk służący do jego otwierania.


1.  **"Add Ball"** – Otwiera okno do dodawania nowej kuli:
    * `diameter` – średnica w centymetrach (np. "100" = 1 metr).
    * `weight` – masa w kilogramach (np. "10").
    * `speed (x, y)` – prędkość w m/s (np. "5", "3").
    * `force (x, y)` – siła w Newtonach (np. "0", "-9.81" dla grawitacji).
    * `position (x, y)` – pozycja w metrach (np. "0", "0" dla środka).
    * `color` – kolor RGB (np. "255,0,0" dla czerwonego).
    * Kliknij "INSERT", aby dodać kulę.

2.  **"Remove Ball"** – Otwiera okno do usuwania kuli:
    * Wybierz strzałkami kulę, którą chcesz usunąć.
    * Kliknij "REMOVE".

3.  **"Start"** – Rozpoczyna symulację.
4.  **"Stop"** – Zatrzymuje symulację.
5.  **"Reset"** – Resetuje symulację (usuwa wszystkie kule).
6.  **"Time Step"** – Konfiguruje krok czasowy (mniejsze wartości = większa precyzja, ale wolniejsza symulacja).
7.  **"Total Time"** – Konfiguruje całkowity czas symulacji (symulacja zatrzyma się po osiągnięciu tego czasu).
8.  **"PPM"** – Zmienia skalę planszy (Pixels Per Meter). Większe PPM = mniejszy obszar fizyczny, większa precyzja wizualna.
9.  **"Quit"** – Zamyka program.

### Format danych wejściowych
* **Wartości numeryczne:** Mogą być całkowite lub dziesiętne (separator: kropka).
* **Kolor:** Format "r,g,b" (np. "255,0,0").
* **Pozycja, prędkość, siła:** Pary (x, y) w osobnych polach. Jednostki: metry (pozycja), m/s (prędkość), N (siła)
* **Średnica:** Wprowadzana jest w centymetrach dla łatwiejszego definiowania obiektów.
* **Masa:** W kilogramach
* **PPM:** Pixele na metr (50 = 50pixelów to 1 metr)
* **Czas:** Sekundy

---

## Część refleksyjna

### Podsumowanie
Projekt został zrealizowany zgodnie z wymaganiami. Zaimplementowano symulację zderzeń sprężystych dowolnej liczby obiektów kulistych w przestrzeni dwuwymiarowej, z uwzględnieniem masy, prędkości oraz stałych sił. System umożliwia konfigurację parametrów symulacji (krok czasowy, czas trwania, skala). Aplikacja posiada interfejs graficzny oparty na bibliotece Pygame oraz pełną walidację danych.

Dodatkowo zaimplementowano mechanizmy zwiększające stabilność i precyzję obliczeń: CCD, Adaptive Substepping, deterministyczny krok czasowy oraz wysoką precyzję dzięki typowi `Decimal` aby aplikacja była jak najdokładniejsza i jak najstabilniejsza.

### Przyszłość projektu
W przyszłości projektu, chciałbym dodać możliwość zmieniania wymiarów planszy a nie tylko PPM (aby można było robić symulacje na prostokącie, kole etc). NIe zostało to teraz wykonane, ponieważ jest to rzecz bardzo kosmetyczna i nie starczyło mi na to czasu.

### Napotkane problemy i ich rozwiązania
Najistotniejszym problemem okazała się detekcja kolizji, która przy dużych prędkościach prowadziła do zjawiska tunelowania obiektów. Problem ten rozwiązano poprzez zastosowanie mechanizmu **Continuous Collision Detection**, umożliwiającego obliczenie momentu kolizji w obrębie kroku czasowego.

Kolejnym wyzwaniem była niestabilność symulacji przy dużych krokach czasowych oraz dużych przyspieszeniach. W celu zapewnienia stabilności zastosowano **Adaptive Substepping**, który dynamicznie dostosowuje krok symulacji do aktualnych warunków ruchu.

W trakcie implementacji pojawiły się również problemy związane błędami zaokrągleń. Rozwiązaniem było zastosowanie mechanizmu anti-stick (separacja obiektów) oraz obliczeń na typie `Decimal`.

### Zmiany względem pierwotnego planu
Początkowy projekt zakładał prostą, dyskretną detekcję kolizji oraz obliczenia w oparciu o typ `float`. W trakcie realizacji okazało się jednak, że dla zapewnienia poprawności fizycznej konieczne było zastosowanie bardziej zaawansowanych rozwiązań (CCD, Substepping, Decimal). Zmiany te znacząco poprawiły jakość oraz wiarygodność symulacji.

### Wnioski
Projekt pokazał, że implementacja fizyki w symulacji komputerowej wymaga rozważenia wielu scenariuszy i pójścia na kompromisy. Od mojego pierwszego pomysłu zmienił się praktycznie cały koncept projektu – od prostej detekcji styku kul do (według mnie) zaawansowanego silnika.

Zrozumiałem, że silnik fizyczny w komputerze a czysta matematyka nie zawsze idą w parze. Przykładowo, aby CCD było matematycznie idealne, należałoby stosować skomplikowane wielomiany 4. stopnia, co obciążyłoby komputer. Czasami trzeba wybrać kompromis między dokładnością a wydajnością, nawet jeśli chcemy być jak najdokładniejsi.

Ponadto, część testów (głównie w `PhysicEngine`) została napisana przy wsparciu AI. Zewnętrzne, "bezduszne" spojrzenie pozwoliło znaleźć luki w zabezpieczeniach silnika, które dla mnie wydawały się nieoczywiste. Była to cenna lekcja pokory.