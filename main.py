import random

#wszystkie rzeczy mogą być zmienione
# ============================================================
# SPIS TREŚCI
# 1. USTAWIENIA GRY — linie 54–96
#    - USTAWIENIA (54): balans, liczba pokoi, leczenie, szanse zdarzeń i bossowie
#    - TRUDNOSCI (80): zdrowie początkowe i liczba pięter dla każdego trybu
#    - WROGOWIE (88): zakres zdrowia i ataku każdego zwykłego przeciwnika
#
# 2. FUNKCJE POMOCNICZE — linie 99–110
#    - pobierz_liczbe() (99): sprawdza poprawność liczby wpisanej przez gracza
#
# 3. KONFIGURACJA GRY I POSTACI — linie 115–147
#    - Pobranie dodatkowego zdrowia, imienia i poziomu trudności
#    - Ustawienie trybu nieskończonego, licznika bossów i zdrowia postaci
#    - Inicjalizacja piętra, pokoju, złota, broni i zbroi
#
# 4. KATALOG PRZEDMIOTÓW I EKWIPUNEK — linie 150–267
#    - PRZEDMIOTY (150): nazwy, typy, efekty, rzadkość i ceny
#    - ekwipunek (170): liczba posiadanych sztuk każdego przedmiotu
#    - pokaz_ekwipunek() (172): wyświetla złoto, wyposażenie i przedmioty
#    - uzyj_przedmiotu() (187): używa przedmiotów lub zakłada broń i zbroję
#
# 5. ZDOBYWANIE ŁUPÓW I NAGRÓD — linie 268–303
#    - znajdz_przedmiot() (268): losuje przedmiot i przyznaje złoto
#    - nagroda_za_walke() (295): przyznaje złoto i może dodać przedmiot
#
# 6. SKLEP — linie 304–331
#    - sklep() (304): losuje cztery towary i obsługuje zakupy
#
# 7. WALKA — linie 337–418
#    - walka() (337): tury, ucieczka, atak, krytyki, obrona i nagrody
#    - rozpocznij_walke_z() (412): losuje statystyki zwykłego przeciwnika
#
# 8. EKSPLORACJA LOCHÓW — linie 424–555
#    - Główna pętla gry: status postaci i wybór akcji
#    - Losowanie sklepu, przeciwnika, apteczki, skarbu albo pustego pokoju
#    - Losowe schody na kolejne piętro; wymuszone w ostatnim pokoju
#
# 9. WALKI Z BOSSEM I TRYB NIESKOŃCZONY — linie 482–555
#    - Sprawdzenie, czy na danym piętrze ma pojawić się boss (483)
#    - Skalowanie zdrowia i ataku kolejnych bossów
#    - Po pokonaniu bossa w trybie nieskończonym przejście na następne piętro
#
# 10. ZAKOŃCZENIE GRY — linie 558–560
#    - Komunikat końca gry po przegranej
#    - Komunikat zwycięstwa po pokonaniu końcowego bossa jest w sekcji walki z bossem
# ============================================================

# USTAWIENIA GRY — tutaj najłatwiej zmieniać balans
# =========================

USTAWIENIA = {
    "pokoje_na_pietrze": 7,
    "odpoczynek_leczenie": 3,
    "szansa_zasadzki": 25,
    "szansa_sklepu": 12,
    "szansa_schodow": 25,
    "szansa_uniku": 3,  # 1 na X prób
    "szansa_krytyka": 5,  # 1 na X ataków
    "bazowy_atak_min": 2,
    "bazowy_atak_max": 5,
    "bonus_runy": 5,
    "szansa_przedmiotu_po_walce": 40,
    "maks_szansa_przedmiotu": 80,
    "boss_co_ile_pieter": 5,
    "mnoznik_bossa": 1.25,
    "boss_bazowe_zycie": 60,
    "boss_bazowy_atak_min": 5,
    "boss_bazowy_atak_max": 10,
    # Progi spotkań na skali 1–100 (kolejne zdarzenia zajmują pozostały zakres).
    "prog_zombie": 40,
    "prog_orka": 62,
    "prog_smoka": 69,
    "prog_apteczki": 82,
    "prog_skarbu": 96,
}

TRUDNOSCI = {
    1: {"nazwa": "ŁATWY", "bazowe_zdrowie": 15, "liczba_pieter": 4},
    2: {"nazwa": "NORMALNY", "bazowe_zdrowie": 10, "liczba_pieter": 7},
    3: {"nazwa": "TRUDNY", "bazowe_zdrowie": 7, "liczba_pieter": 10},
    4: {"nazwa": "NIESKOŃCZONY", "bazowe_zdrowie": 10, "liczba_pieter": None},
}

# Statystyki przeciwników: aby dodać nowego wroga, dodaj kolejny wpis.
WROGOWIE = {
    "Zombie": {"zycie": (4, 8), "atak": (1, 3)},
    "Ork": {"zycie": (6, 10), "atak": (2, 5)},
    "Smok": {"zycie": (15, 22), "atak": (4, 8)},
    "Wilk jaskiniowy": {"zycie": (5, 9), "atak": (2, 4)},
}

# =========================
# FUNKCJE POMOCNICZE
# =========================

def pobierz_liczbe(tekst, minimum, maksimum):
    """Pobiera liczbę całkowitą z podanego zakresu."""
    while True:
        try:
            wartosc = int(input(tekst))
            if minimum <= wartosc <= maksimum:
                return wartosc
            print(f"Podaj liczbę od {minimum} do {maksimum}.")
        except ValueError:
            print("Musisz wpisać liczbę!")


# =========================
# KONFIGURACJA GRY
# =========================

dodatkowe_zdrowie = pobierz_liczbe(
    "Ile chcesz dodać życia postaci? (limit +5): ", 0, 5
)
imie_postaci = input("Podaj imię postaci: ").strip() or "Podróżnik"

print("\nWYBIERZ TRUDNOŚĆ")
print("1 - ŁATWY")
print("2 - NORMALNY")
print("3 - TRUDNY")
print("4 - NIESKOŃCZONY")
trudnosc = pobierz_liczbe(">>> ", 1, 4)

nieskonczony = trudnosc == 4
bossowie_pokonani = 0
ustawienia_trudnosci = TRUDNOSCI[trudnosc]
bazowe_zdrowie = ustawienia_trudnosci["bazowe_zdrowie"]
liczba_pieter = ustawienia_trudnosci["liczba_pieter"]

max_zdrowie = bazowe_zdrowie + dodatkowe_zdrowie
zdrowie = max_zdrowie

# Każde piętro ma maksymalnie tyle odwiedzonych pokoi.
pokoje_na_pietrze = USTAWIENIA["pokoje_na_pietrze"]
pietro = 1
pokoje_na_obecnym_pietrze = 0

gra_dziala = True
wygrana = False
unik_szansa = USTAWIENIA["szansa_uniku"]

# Ekwipunek zostanie utworzony automatycznie z katalogu PRZEDMIOTY.
zloto = 0
bron = None
zbroja = None

PRZEDMIOTY = {
    "mikstura": {"nazwa": "Mikstura leczenia", "typ": "leczenie", "wartosc": 8, "rzadkosc": "Zwykły", "cena": 8},
    "super_mikstura": {"nazwa": "Duża mikstura", "typ": "leczenie", "wartosc": 18, "rzadkosc": "Rzadki", "cena": 20},
    "amulet": {"nazwa": "Amulet ochronny", "typ": "ochrona", "rzadkosc": "Zwykły", "cena": 12},
    "wzmocnienie": {"nazwa": "Runa ataku", "typ": "atak", "rzadkosc": "Zwykły", "cena": 12},
    "bomba": {"nazwa": "Bomba alchemiczna", "typ": "bomba", "wartosc": 10, "rzadkosc": "Rzadki", "cena": 18},
    "miecz_zelazny": {"nazwa": "Żelazny miecz", "typ": "bron", "atak": 2, "rzadkosc": "Zwykły", "cena": 18},
    "miecz_stalowy": {"nazwa": "Stalowy miecz", "typ": "bron", "atak": 4, "rzadkosc": "Rzadki", "cena": 40},
    "miecz_ksiezycowy": {"nazwa": "Księżycowy miecz", "typ": "bron", "atak": 7, "rzadkosc": "Legendarny", "cena": 90},
    "zbroja_skorzana": {"nazwa": "Skórzana zbroja", "typ": "zbroja", "obrona": 1, "rzadkosc": "Zwykły", "cena": 18},
    "zbroja_lancuchowa": {"nazwa": "Kolczuga", "typ": "zbroja", "obrona": 2, "rzadkosc": "Rzadki", "cena": 42},
    "zbroja_plytowa": {"nazwa": "Pancerz płytowy", "typ": "zbroja", "obrona": 4, "rzadkosc": "Legendarny", "cena": 95},
    "mikstura_mistrzowska": {"nazwa": "Mistrzowska mikstura", "typ": "leczenie", "wartosc": 30, "rzadkosc": "Legendarny", "cena": 38},
    "bomba_wybuchowa": {"nazwa": "Bomba wybuchowa", "typ": "bomba", "wartosc": 18, "rzadkosc": "Legendarny", "cena": 32},
    "eliksir_mocy": {"nazwa": "Eliksir mocy", "typ": "atak", "rzadkosc": "Rzadki", "cena": 24},
    "krysztal_ochrony": {"nazwa": "Kryształ ochrony", "typ": "ochrona", "rzadkosc": "Rzadki", "cena": 24}
}

# Każdy nowy przedmiot z PRZEDMIOTY automatycznie trafia do ekwipunku.
# Postać zaczyna z jedną zwykłą miksturą leczenia.
ekwipunek = {klucz: (1 if klucz == "mikstura" else 0) for klucz in PRZEDMIOTY}

def pokaz_ekwipunek():
    print("\n--- EKWIPUNEK ---")
    print(f"Złoto: {zloto}")
    print(f"Broń: {PRZEDMIOTY[bron]['nazwa'] if bron else 'brak'}")
    print(f"Zbroja: {PRZEDMIOTY[zbroja]['nazwa'] if zbroja else 'brak'}")
    print("\nPrzedmioty:")
    znaleziono = False
    for klucz, ilosc in ekwipunek.items():
        if ilosc > 0:
            znaleziono = True
            dane = PRZEDMIOTY[klucz]
            print(f"- {dane['nazwa']} x{ilosc} [{dane['rzadkosc']}]")
    if not znaleziono:
        print("Pusto")

def uzyj_przedmiotu(walka_aktywna=False):
    global zdrowie, bron, zbroja, zloto
    pokaz_ekwipunek()
    print("\n1 - użyj przedmiotu")
    print("2 - załóż broń lub zbroję")
    print("3 - wróć")
    wybor = pobierz_liczbe(">>> ", 1, 3)
    if wybor == 3:
        return 0
    posiadane = [k for k, v in ekwipunek.items() if v > 0]
    if not posiadane:
        print("Nie masz żadnych przedmiotów w plecaku.")
        return 0
    if wybor == 1:
        dozwolone = ("leczenie", "ochrona", "atak", "bomba") if walka_aktywna else ("leczenie", "ochrona", "atak")
        uzywalne = [k for k in posiadane if PRZEDMIOTY[k]["typ"] in dozwolone]
        if not uzywalne:
            print("Nie masz przedmiotów, których można teraz użyć.")
            return 0
        for i, k in enumerate(uzywalne, 1):
            print(f"{i} - {PRZEDMIOTY[k]['nazwa']} x{ekwipunek[k]}")
        nr = pobierz_liczbe("Wybierz przedmiot (0 = anuluj): ", 0, len(uzywalne))
        if nr == 0:
            return 0
        k = uzywalne[nr - 1]
        typ = PRZEDMIOTY[k]["typ"]
        if typ == "leczenie":
            if zdrowie >= max_zdrowie:
                print("Masz pełne zdrowie — zachowaj miksturę.")
                return 0
            odzysk = min(PRZEDMIOTY[k]["wartosc"], max_zdrowie - zdrowie)
            zdrowie += odzysk
            print(f"Odzyskujesz {odzysk} zdrowia.")
        elif typ == "ochrona":
            ekwipunek[k] -= 1
            ekwipunek["amulet"] += 1
            print("Ochrona zablokuje następny atak przeciwnika.")
            return 0
        elif typ == "atak":
            ekwipunek[k] -= 1
            ekwipunek["wzmocnienie"] += 1
            print("Eliksir/runa wzmocni następny atak.")
            return 0
        elif typ == "bomba":
            ekwipunek[k] -= 1
            obrazenia_bomby = PRZEDMIOTY[k]["wartosc"]
            print(f"Rzucasz {PRZEDMIOTY[k]['nazwa']}! Zadaje {obrazenia_bomby} obrażeń.")
            return obrazenia_bomby
        ekwipunek[k] -= 1
        return 0
    else:
        sprzet = [k for k in posiadane if PRZEDMIOTY[k]["typ"] in ("bron", "zbroja")]
        if walka_aktywna:
            print("Podczas walki możesz używać tylko przedmiotów jednorazowych.")
            return 0
        if not sprzet:
            print("Nie masz broni ani zbroi do założenia.")
            return 0
        for i, k in enumerate(sprzet, 1):
            bonus = PRZEDMIOTY[k].get("atak", PRZEDMIOTY[k].get("obrona"))
            etykieta = "atak" if PRZEDMIOTY[k]["typ"] == "bron" else "obrona"
            print(f"{i} - {PRZEDMIOTY[k]['nazwa']} (+{bonus} {etykieta})")
        nr = pobierz_liczbe("Wybierz sprzęt (0 = anuluj): ", 0, len(sprzet))
        if nr == 0:
            return 0
        k = sprzet[nr - 1]
        typ = PRZEDMIOTY[k]["typ"]
        aktualny = bron if typ == "bron" else zbroja
        if aktualny == k:
            print("Ten przedmiot jest już założony.")
            return
        if aktualny:
            ekwipunek[aktualny] += 1
        ekwipunek[k] -= 1
        if typ == "bron":
            bron = k
        else:
            zbroja = k
        print(f"Założono: {PRZEDMIOTY[k]['nazwa']}.")
    return 0

def znajdz_przedmiot():
    global zloto
    znalezione_zloto = random.randint(3, 10)
    zloto += znalezione_zloto
    los = random.randint(1, 100)
    if los <= 20:
        k = "mikstura"
    elif los <= 30:
        k = "amulet"
    elif los <= 38:
        k = "wzmocnienie"
    elif los <= 48:
        k = "bomba"
    elif los <= 60:
        k = "super_mikstura"
    elif los <= 78:
        k = random.choice(["miecz_zelazny", "zbroja_skorzana"])
    elif los <= 92:
        k = random.choice(["miecz_stalowy", "zbroja_lancuchowa", "eliksir_mocy", "krysztal_ochrony"])
    elif los <= 98:
        k = random.choice(["miecz_ksiezycowy", "zbroja_plytowa", "bomba_wybuchowa"])
    else:
        k = "mikstura_mistrzowska"
    ekwipunek[k] += 1
    print(f"\nZnalazłeś {PRZEDMIOTY[k]['nazwa']}! [{PRZEDMIOTY[k]['rzadkosc']}]")
    print(f"Zdobywasz też {znalezione_zloto} szt. złota.")

def nagroda_za_walke():
    global zloto
    zdobyte = random.randint(3 + pietro, 12 + pietro * 2)
    zloto += zdobyte
    print(f"Łup: {zdobyte} szt. złota.")
    if random.randint(1, 100) <= min(USTAWIENIA["maks_szansa_przedmiotu"], USTAWIENIA["szansa_przedmiotu_po_walce"] + pietro * 5):
        print("Przeciwnik upuścił przedmiot!")
        znajdz_przedmiot()

def sklep():
    global zloto
    print("\n=== WĘDROWNY KUPIEC ===")
    print("Kupiec rozkłada swój towar. Masz", zloto, "szt. złota.")
    dostepne = random.sample(list(PRZEDMIOTY.keys()), 4)
    while True:
        print("\nTowary:")
        for i, k in enumerate(dostepne, 1):
            dane = PRZEDMIOTY[k]
            print(f"{i} - {dane['nazwa']} | {dane['cena']} złota")
        print("0 - odejdź")
        wybor = pobierz_liczbe("Co chcesz kupić? >>> ", 0, len(dostepne))
        if wybor == 0:
            print("Odchodzisz od kupca.")
            return
        k = dostepne[wybor - 1]
        cena = PRZEDMIOTY[k]["cena"]
        if zloto < cena:
            print("Nie masz wystarczająco złota.")
            continue
        zloto -= cena
        ekwipunek[k] += 1
        print(f"Kupiono: {PRZEDMIOTY[k]['nazwa']}!")
        dostepne.pop(wybor - 1)
        if not dostepne:
            print("Kupiec sprzedał cały towar.")
            return


# =========================
# FUNKCJA WALKI
# =========================

def walka(nazwa, hp_przeciwnika, min_atak, max_atak, mozna_uciec=True):
    global zdrowie, gra_dziala

    print(f"\nPojawił się {nazwa}!")
    print(f"{nazwa} ma {hp_przeciwnika} życia.")

    while hp_przeciwnika > 0 and gra_dziala:
        print(f"\nTwoje zdrowie: {zdrowie}/{max_zdrowie}")
        print(f"Życie przeciwnika: {hp_przeciwnika}")

        if mozna_uciec:
            print("1 - ucieczka")
            print("2 - atak")
            print("3 - plecak / użyj przedmiotu")
            akcja = pobierz_liczbe(">>> ", 1, 3)
        else:
            print("Nie możesz uciec z tej walki!")
            print("1 - atak")
            print("2 - plecak / użyj przedmiotu")
            akcja = pobierz_liczbe(">>> ", 1, 2) + 1

        if mozna_uciec and akcja == 1:
            if random.randint(1, 3) == 1:
                print(f"{imie_postaci} ucieka z walki!")
                return False
            obrazenia = random.randint(1, 4)
            zdrowie = max(0, zdrowie - obrazenia)
            print(f"Nie udało się uciec! Tracisz {obrazenia} zdrowia.")
        else:
            if akcja == 3:
                obrazenia_przedmiotu = uzyj_przedmiotu(walka_aktywna=True)
                hp_przeciwnika = max(0, hp_przeciwnika - obrazenia_przedmiotu)
                if hp_przeciwnika == 0:
                    print(f"Pokonałeś przeciwnika: {nazwa}!")
                    nagroda_za_walke()
                    return True
            else:
                atak_gracza = random.randint(USTAWIENIA["bazowy_atak_min"], USTAWIENIA["bazowy_atak_max"]) + (PRZEDMIOTY[bron]["atak"] if bron else 0)
                if ekwipunek["wzmocnienie"] > 0:
                    ekwipunek["wzmocnienie"] -= 1
                    atak_gracza += USTAWIENIA["bonus_runy"]
                    print("Runa wzmocnienia dodaje 5 obrażeń!")
                if random.randint(1, USTAWIENIA["szansa_krytyka"]) == 1:
                    atak_gracza *= 2
                    print("KRYTYCZNE TRAFIENIE!")
                hp_przeciwnika = max(0, hp_przeciwnika - atak_gracza)
                print(f"Zadajesz {atak_gracza} obrażeń.")
                if hp_przeciwnika == 0:
                    print(f"Pokonałeś przeciwnika: {nazwa}!")
                    nagroda_za_walke()
                    return True

            atak_przeciwnika = max(0, random.randint(min_atak, max_atak) - (PRZEDMIOTY[zbroja]["obrona"] if zbroja else 0))

            if ekwipunek["amulet"] > 0:
                ekwipunek["amulet"] -= 1
                atak_przeciwnika = 0
                print("Amulet ochronny blokuje atak!")

            elif random.randint(1, unik_szansa) == 1:
                atak_przeciwnika = 0
                print("UNIKNĄŁEŚ ATAKU!")

            zdrowie = max(0, zdrowie - atak_przeciwnika)
            print(f"{nazwa} zadaje ci {atak_przeciwnika} obrażeń.")

        if zdrowie <= 0:
            print(f"\n{imie_postaci} nie ma już zdrowia.")
            print(f"Przegrywasz na piętrze {pietro}.")
            gra_dziala = False
            return False

    return hp_przeciwnika <= 0


def rozpocznij_walke_z(wrog):
    """Losuje statystyki wroga z tabeli WROGOWIE i rozpoczyna walkę."""
    dane = WROGOWIE[wrog]
    hp = random.randint(*dane["zycie"])
    atak_min, atak_max = dane["atak"]
    return walka(wrog, hp, atak_min, atak_max)


# =========================
# EKSPLORACJA LOCHÓW
# =========================

while gra_dziala:
    print("\n" + "=" * 35)
    print(f"PIĘTRO {pietro}/{'∞' if nieskonczony else liczba_pieter}")
    print(f"Pokój {pokoje_na_obecnym_pietrze}/{pokoje_na_pietrze}")
    print(f"Zdrowie: {zdrowie}/{max_zdrowie}")

    print(f"\n1 - odpoczynek (+{USTAWIENIA['odpoczynek_leczenie']} zdrowia)")
    print("2 - lewo")
    print("3 - prawo")
    print("4 - plecak / ekwipunek")

    akcja = pobierz_liczbe(">>> ", 1, 4)

    if akcja == 1:
        poprzednie_zdrowie = zdrowie
        zdrowie = min(max_zdrowie, zdrowie + USTAWIENIA["odpoczynek_leczenie"])
        print(f"Odpoczywasz. Odzyskano {zdrowie - poprzednie_zdrowie} zdrowia.")
        if random.randint(1, 100) <= USTAWIENIA["szansa_zasadzki"]:
            print("\nNiebezpieczeństwo! Wróg zaskakuje cię podczas odpoczynku!")
            typ_wroga = random.choice(["Zombie", "Ork", "Wilk jaskiniowy"])
            rozpocznij_walke_z(typ_wroga)
        else:
            print("Tym razem nikt ci nie przeszkodził.")
        continue

    if akcja == 4:
        uzyj_przedmiotu()
        continue

    if akcja == 2:
        print("Idziesz w lewo.")
    elif akcja == 3:
        print("Idziesz w prawo.")

    pokoje_na_obecnym_pietrze += 1

    # Losowe spotkania: sklepy, przeciwnicy, leczenie lub skarb.
    spotkanie = random.randint(1, 100)

    if spotkanie <= USTAWIENIA["szansa_sklepu"]:
        sklep()
    elif spotkanie <= USTAWIENIA["prog_zombie"]:
        rozpocznij_walke_z("Zombie")
    elif spotkanie <= USTAWIENIA["prog_orka"]:
        rozpocznij_walke_z("Ork")
    elif spotkanie <= USTAWIENIA["prog_smoka"]:
        rozpocznij_walke_z("Smok")
    elif spotkanie <= USTAWIENIA["prog_apteczki"]:
        print("\nZnalazłeś starą apteczkę. Odzyskujesz całe zdrowie!")
        zdrowie = max_zdrowie
    elif spotkanie <= USTAWIENIA["prog_skarbu"]:
        znajdz_przedmiot()
    else:
        print("Trafiłeś na pusty pokój.")

    if not gra_dziala:
        break

    # OSTATNI POKÓJ OSTATNIEGO PIĘTRA — BOSS
    czy_boss = (nieskonczony and pietro % USTAWIENIA["boss_co_ile_pieter"] == 0) or (not nieskonczony and pietro == liczba_pieter)
    if czy_boss and pokoje_na_obecnym_pietrze >= pokoje_na_pietrze:
        print("\n" + "=" * 40)
        print("DOTARŁEŚ DO KOMNATY BOSSА!")
        print("Strażnik lochów blokuje wyjście!")
        print("=" * 40)

        if nieskonczony:
            # Każdy kolejny boss ma 1.25x statystyk poprzedniego.
            skala_bossa = USTAWIENIA["mnoznik_bossa"] ** bossowie_pokonani
            boss_hp = round(USTAWIENIA["boss_bazowe_zycie"] * skala_bossa)
            boss_min_atak = max(1, round(USTAWIENIA["boss_bazowy_atak_min"] * skala_bossa))
            boss_max_atak = max(boss_min_atak, round(USTAWIENIA["boss_bazowy_atak_max"] * skala_bossa))
            nazwa_bossa = f"STRAŻNIK LOCHÓW #{bossowie_pokonani + 1}"
            print(f"To boss numer {bossowie_pokonani + 1}. Mnożnik siły: {skala_bossa:.2f}x")
        else:
            boss_hp = 35 + (pietro * 5)
            boss_min_atak = 3 + trudnosc
            boss_max_atak = 6 + trudnosc * 2
            nazwa_bossa = "STRAŻNIK LOCHÓW"

        pokonano_bossa = walka(
            nazwa_bossa,
            boss_hp,
            boss_min_atak,
            boss_max_atak,
            mozna_uciec=False
        )

        if pokonano_bossa and gra_dziala:
            if nieskonczony:
                bossowie_pokonani += 1
                print(f"\nPokonałeś bossa numer {bossowie_pokonani}!")
                print("Lochy ciągną się dalej. Przygotuj się na kolejne piętra.")
                pietro += 1
                pokoje_na_obecnym_pietrze = 0
                continue
            else:
                print("\nStrażnik upada, a ogromne wrota otwierają się!")
                print(f"Gratulacje, {imie_postaci}! Pokonałeś bossa i uciekłeś z lochów!")
                print(f"Pozostałe zdrowie: {zdrowie}/{max_zdrowie}")
                print("WYGRAŁEŚ!")
                wygrana = True
        break

    # LOSOWE SCHODY NA KOLEJNE PIĘTRO.
    # Jeśli nie pojawią się wcześniej, zostają odkryte w ostatnim pokoju.
    if nieskonczony or pietro < liczba_pieter:
        znaleziono_schody = random.randint(1, 100) <= USTAWIENIA["szansa_schodow"]

        if pokoje_na_obecnym_pietrze >= pokoje_na_pietrze:
            znaleziono_schody = True

        if znaleziono_schody:
            print("\nZnalazłeś schody prowadzące na następne piętro!")
            print("1 - wejść po schodach")
            print("2 - zostać i dalej eksplorować")

            decyzja = pobierz_liczbe(">>> ", 1, 2)

            if decyzja == 1:
                pietro += 1
                pokoje_na_obecnym_pietrze = 0
                print(f"\nWchodzisz na piętro {pietro}!")
            else:
                print("Postanawiasz jeszcze trochę poeksplorować.")
                # Przy pełnym limicie pokoi schody pozostają dostępne.
                if pokoje_na_obecnym_pietrze >= pokoje_na_pietrze:
                    print("Schody nadal tu są — możesz do nich wrócić po kolejnym ruchu.")


# =========================
# KONIEC GRY
# =========================

if not wygrana:
    print("\nKONIEC GRY")
    print("Nie udało ci się pokonać wszystkich przeciwności i uciec z lochów.")
