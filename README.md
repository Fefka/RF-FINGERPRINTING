Cechy RF Fingerprinting — Raport
## Co mierzymy, dlaczego i co to oznacza
Idea w skrócie
Każdy nadajnik radiowy, nawet jeśli jest tego samego modelu, ma drobne różnice wynikające z niedoskonałości produkcji — np. lekko inny kształt sygnału przy włączeniu, drobne odchylenia w częstotliwości, inaczej zachowująca się faza. To jest jego „odcisk palca" (RF fingerprint).

My przechwytujemy moment włączenia radia (tzw. transient startowy) za pomocą odbiornika SDR, a potem wyciągamy z tego sygnału 9 liczbowych cech, które opisują jego kształt, fazę i widmo. Te cechy trafiają do klasyfikatora (SVM), który uczy się rozpoznawać, które radio nadaje.

Kluczowy problem: odległość
Gdybyśmy mierzyli po prostu jak głośny jest sygnał (amplitudę, energię), to klasyfikator rozpoznawałby odległość radia, a nie samo radio. Radio bliżej = głośniejsze. Radio dalej = cichsze. To nie jest fingerprint.

Dlatego wszystkie nasze cechy są tak dobrane, żeby nie zależały od odległości — mierzą kształt, proporcje, fazę i widmo, a nie głośność.

Nasze 9 cech — wyjaśnienie
📐 Grupa 1: Kształt impulsu
Te cechy opisują jak wygląda impuls startowy — czy jest ostry czy płaski, równomierny czy zmienny. Są to stosunki i statystyki, więc nie zależy im od tego, czy sygnał jest głośny czy cichy.

1. Crest Factor (współczynnik szczytu)
             ▲ Amplituda
    crest    █
    factor = █ peak  ÷  ═══ RMS (średnia kwadratowa)
             █
             █▄▄▄▄▄▄▄▄▄▄
             └──────────────► Czas
Co to jest: Stosunek najwyższego punktu impulsu do jego średniej wartości.

O czym świadczy: Jak „spiczasty" jest impuls. Radio z ostrym skokiem mocy przy włączeniu będzie miało wysoki crest factor. Radio, które włącza się łagodnie — niski.

Dlaczego niezależne od odległości: To jest stosunek — jeśli radio jest dalej, zarówno peak jak i RMS maleją proporcjonalnie, a ich iloraz pozostaje taki sam.

2. Normalized Std (współczynnik zmienności)
             ▲                              ▲
             █ █   █                        █▄█▄▄█▄
             █▄█▄▄▄█▄▄                     █████████▄▄
             └────────────► Czas            └────────────► Czas
             Wysoki CV (duża zmienność)     Niski CV (równomierny)
Co to jest: Jak bardzo amplituda „skacze" w trakcie impulsu, podzielona przez średnią. Technicznie: odchylenie standardowe / średnia.

O czym świadczy: Stabilność wzmacniacza mocy. Jeśli PA nadajnika ma nieliniowości, impuls będzie bardziej „poszarpany" (wysoki CV).

3. Kurtoza obwiedni
     Wysoka kurtoza:            Niska kurtoza:
     (ostry, skupiony)          (płaski, rozpłaszczony)

          ▲█▲                      ▄████▄
         ▄███▄                   ▄████████▄
        ▄█████▄                ▄████████████▄
     ▄▄▄███████▄▄▄          ▄▄████████████████▄▄
Co to jest: Miara statystyczna mówiąca, czy rozkład wartości impulsu jest „spiczasty" (duża kurtoza) czy „rozpłaszczony" (mała kurtoza).

O czym świadczy: Charakter włączania wzmacniacza mocy. Krótki, gwałtowny skok → wysoka kurtoza. Długie, stopniowe narastanie → niska.

Wynik: W naszym eksperymencie to była najważniejsza cecha — klasyfikator SVM przypisał jej największą wagę (1.99 vs. <0.53 dla reszty). To znaczy, że radia A i B najbardziej różnią się „ostrością" impulsu.

⏱️ Grupa 2: Czasy narastania i opadania
Te cechy mierzą jak szybko radio przechodzi od ciszy do pełnej mocy i z powrotem. To zależy od fizycznych właściwości wzmacniacza mocy (PA), nie od odległości.

4. Rise Time (czas narastania)
             ▲ Amplituda
    100% ────█████████████
     90% ···█·············    ┐
             █                │ Rise Time
     10% ·█··················· │ (liczba próbek)
          ▄█                  ┘
     0%  ██───────────────────►  Czas
Co to jest: Ile próbek (= ile czasu) mija od momentu, gdy sygnał osiąga 10% swojego maksimum, do momentu osiągnięcia 90%.

O czym świadczy: Szybkość reakcji wzmacniacza mocy. Każdy egzemplarz tranzystora PA ma lekko inną charakterystykę przejściową — jedne włączają się błyskawicznie, inne wolniej.

Dlaczego niezależne od odległości: Progi 10% i 90% są względne do peaku konkretnego impulsu. Dalej czy bliżej — proporcje się nie zmieniają.

5. Fall Time (czas opadania)
Analogicznie do rise time, ale mierzy jak szybko amplituda spada po osiągnięciu szczytu (od 90% do 10% peak).

O czym świadczy: Charakterystyka wyłączania PA — jak szybko tranzystor się „wycisza". Razem z rise time tworzą „podpis czasowy" nadajnika.

🌀 Grupa 3: Cechy fazowe
Faza sygnału to coś, czego nie słychać i nie widać na wykresie amplitudy, ale niesie informacje o oscylatorze i syntezyzerze częstotliwości wewnątrz nadajnika. Każdy oscylator ma unikalne niedoskonałości.

6. Phase Jitter (drganie fazy — percentyl 95)
    Idealna faza:               Realna faza (z jitterem):
    (nie istnieje)              (każdy nadajnik inaczej)

    ──────────────►             ─~─~──~──~─~──~──►
    gładka, stała               drobne wahania
Co to jest: Bierzemy zmiany fazy między kolejnymi próbkami (Δφ), bierzemy ich wartości bezwzględne i patrzymy na percentyl 95 — czyli „jak duże są wahania fazy w 95% przypadków".

O czym świadczy: Jakość oscylatora (PLL — Phase-Locked Loop) w nadajniku. Idealny oscylator miałby jitter = 0. Każdy realny oscylator ma swój unikalny poziom szumu fazowego.

Dlaczego niezależne od odległości: Faza sygnału nie zmienia się z odległością (w przeciwieństwie do amplitudy). Radio 1 metr dalej ma tę samą fazę — tylko cichszy sygnał.

7. Phase Diff Std (rozrzut zmian fazy)
Co to jest: Odchylenie standardowe zmian fazy (Δφ) — jak bardzo te zmiany są nieregularne.

O czym świadczy: Podobnie jak jitter, ale mierzy ogólny rozrzut zamiast skrajnych wartości. Dwa oscylatory mogą mieć podobny jitter P95, ale różny rozrzut — to daje dodatkową informację.

📊 Grupa 4: Cechy widmowe (częstotliwościowe)
Każdy nadajnik ma lekko inną odpowiedź częstotliwościową — jego filtry, wzmacniacz i antena razem tworzą unikalny „kształt" widma.

8. Spectral Flatness (płaskość widma)
    Płaskie widmo (≈1.0):       Spiczaste widmo (≈0.0):
    (szerokopasmowy szum)       (wyraźna częstotliwość)

    ████████████████             ▄
    ████████████████            ▄██▄
    ████████████████          ▄██████▄
    ──────────────────►     ─────────────────►
        Częstotliwość           Częstotliwość
Co to jest: Stosunek średniej geometrycznej widma do średniej arytmetycznej. Wartość bliska 1 = „biały szum" (wszystkie częstotliwości równo). Bliska 0 = wyraźne skupienie energii w konkretnych częstotliwościach.

O czym świadczy: Jak „wąskopasmowy" lub „szerokopasmowy" jest transient. Zależy od filtru wyjściowego i dopasowania impedancji anteny — unikalnych dla egzemplarza.

9. Spectral Centroid (środek ciężkości widma)
             ▲ Moc
             █
            ███
           █████
          ███████
         █████████
    ─────────┼──────────► Częstotliwość
             ↑
         centroid
    (znormalizowany 0-1)
Co to jest: „Środek ciężkości" widma — w której częstotliwości skupia się większość energii sygnału. Znormalizowany do zakresu 0–1.

O czym świadczy: Niedoskonałości w filtrze wyjściowym i oscylatorze mogą przesuwać centrum widma w lewo lub prawo. To subtelna, ale powtarzalna różnica między egzemplarzami.

Podsumowanie — tabela zbiorcza
#	Cecha	Jedna linijka	Źródło fizyczne	Waga SVM
1	Crest Factor	Jak ostry jest impuls	Wzmacniacz mocy	0.28
2	Normalized Std	Jak poszarpany jest impuls	Wzmacniacz mocy	0.03
3	Kurtoza	Jak spiczasty jest rozkład	Wzmacniacz mocy	1.99 ⭐
4	Rise Time	Jak szybko rośnie sygnał	Wzmacniacz mocy	0.23
5	Fall Time	Jak szybko spada sygnał	Wzmacniacz mocy	0.33
6	Phase Jitter	Ile „drga" faza	Oscylator (PLL)	0.00
7	Phase Diff Std	Jak chaotyczne są zmiany fazy	Oscylator (PLL)	0.37
8	Spectral Flatness	Czy widmo jest płaskie czy spiczaste	Filtr wyjściowy	0.53
9	Spectral Centroid	Gdzie jest centrum widma	Filtr wyjściowy	0.42
Co jeszcze moglibyśmy sprawdzić?
Nasz obecny zestaw to solidna baza, ale do rozważenia jest kilka dodatkowych cech:

Cechy z literatury RF fingerprinting
Cecha	Co mierzy	Dlaczego warto
Skewness obwiedni	Asymetria impulsu (szybki start vs. wolny)	Uzupełnia kurtozę — osobna informacja o kształcie
I/Q Imbalance	Niedopasowanie kanałów I i Q w nadajniku	Bardzo unikalny „odcisk" — zależy od mikserów
I/Q Offset	Przesunięcie DC w kanałach I/Q	Niedoskonałość DAC — unikalna per nadajnik
Carrier Frequency Offset	Odchylenie od nominalnej częstotliwości nośnej	Tolerancja kwarcu — każdy inaczej
Higher-order moments of phase	Kurtoza fazy, skewness fazy	Głębsza analiza szumu oscylatora
Podejścia zaawansowane (do rozważenia w przyszłości)
Metoda	Opis
CNN na surowych IQ	Sieć neuronowa sama „uczy się" cech z surowego sygnału
Wavelet features	Analiza czasowo-częstotliwościowa — łączy informacje z grupy 2 i 4
Bispectrum	Widmo wyższego rzędu — wyciąga nieliniowości PA
Dlaczego właśnie te 9 cech?
Są niezależne od odległości — każda to stosunek, statystyka kształtu lub wartość fazowa. Żadna nie mierzy „jak głośno".

Pokrywają 3 różne źródła fizyczne — wzmacniacz mocy (kształt), oscylator (faza), filtr wyjściowy (widmo). Dzięki temu łapiemy odciski palca z różnych komponentów nadajnika.

Są obliczeniowo proste — nie wymagają GPU ani skomplikowanych modeli. Można je liczyć w czasie rzeczywistym.

Są interpretowalne — wiemy, co każda cecha oznacza fizycznie. W przeciwieństwie do podejścia „CNN na surowych IQ", gdzie sieć robi coś, ale nie wiemy co.
