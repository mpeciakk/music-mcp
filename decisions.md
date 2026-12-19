# Decyzje – music-mcp

## D1 – Najpierw CLAP i Essentia na CPU (2026-12-17) · changed by D18 (Music Flamingo)
Kontekst: Claude nie przyjmuje audio; do wyboru były embeddingi CLAP-a i audio-LLM Music Flamingo na GPU.
Decyzja: wziąć oba, zaczynając od CLAP-a (embeddingi, tagi zero-shot) i Essentii (BPM, tonacja).
Dlaczego: Maciej: „chodzi o to czy zamisat wybierać między jednym a drugim nie wziąc obu”; „tak, ale najpierw sam CLAP + essentia (tanie, dziala od reki), flamingo dokladamy jak tamto siedzi”.
Odrzucone: Music Flamingo w pierwszym etapie.
Źródło: Maciej w sesji vaulta (tam D1 i D2), plan 2026-12-17-music-mcp-v1.

## D2 – Osobne repo, serwer stdio w Pythonie (2026-12-17) · accepted
Decyzja: repo `~/projects/music-mcp`, serwer MCP `music` w Pythonie uruchamiany przez `uv`, wpisany do `.mcp.json` vaulta obok `spotify`.
Dlaczego: Maciej: „nowe repo ~/projects/music-mcp (nazwa do zmiany): osobny serwer mcp w pythonie, CLAP + essentia, podpiety do .mcp.json vaulta obok spotify”.
Odrzucone: dopisanie do `spotify-mcp-server` (Node, a modele są w Pythonie).
Źródło: Maciej w sesji vaulta (tam D3); nazwa serwera `music` to propozycja z planu, zatwierdzona z planem.

## D3 – Utwór jako napis, luźne zapytanie do Deezera (2026-12-17) · changed by D13, D14 (wybór wyniku, brak wyników), D17 (ISRC jako wejście)
Kontekst: serwer `spotify` nie zwraca ISRC; ścisłe zapytanie `artist:"…" track:"…"` nie znalazło 5 z 10 utworów w teście z notatki vaulta.
Decyzja: utwór to napis „wykonawca – tytuł”, szukany luźnym zapytaniem; pierwszy wynik z podglądem wygrywa, a odpowiedź pokazuje dopasowanie.
Odrzucone: ISRC albo ID Spotify jako wejście (sesja vaulta ich nie ma; potwierdzone ponownie 2026-12-19, `spotify-mcp-server` nie wypisuje `external_ids`).
Źródło: Maciej, odpowiedź „1” w panelu sesji projektu; plan 2026-12-17-music-mcp-v1.

## D4 – Audio z podglądu Deezera (2026-12-17) · accepted
Decyzja: źródłem audio jest podgląd z Deezera, około 30 s.
Dlaczego: Spotify nie daje audio ani `preview_url`.
Odrzucone: librespot (ryzyko bana konta, kopie utworów na dysku).
Konsekwencje: BPM, tonacja i tagi dotyczą wycinka, nie całego utworu.
Źródło: propozycja sesji vaulta, zatwierdzona z planem.

## D5 – Trzy narzędzia, odpowiedź po angielsku (2026-12-17) · changed by D19, D20 (dwa nowe narzędzia, obraz w odpowiedzi)
Decyzja: `describe_track`, `find_similar`, `match_description`; tylko odczyt; jeden blok tekstu po angielsku.
Dlaczego: trzy pytania z briefu mają różne wejścia; angielski jak w `wow-mcp`.
Odrzucone: jedno narzędzie z trybem.
Źródło: Maciej, odpowiedź „1” na kształt narzędzi; język odpowiedzi to propozycja z planu.

## D6 – Tagi ze stałych grup (2026-12-17) · changed by D15, D16 (etykiety gatunku, szablon instrumentów)
Decyzja: tagi z trzech stałych grup (gatunek ogólny, instrumenty, wokal kontra instrumental), softmax w obrębie grupy, etykiety jako zdania „This is {} music”.
Dlaczego: w tych grupach CLAP trafiał w teście z notatki; nastrój i podgatunek mylił.
Odrzucone: parametr `labels` z własnymi etykietami klienta.
Źródło: Maciej, odpowiedź „1”.

## D7 – Do 50 utworów na wywołanie (2026-12-17) · accepted
Decyzja: lista do 50 utworów, podobieństwo liczone na żywo z podanej listy; dłuższa lista to błąd.
Odrzucone: trwały indeks całej biblioteki z indeksowaniem w tle (większy etap).
Konsekwencje: pierwsze wywołanie 50 nowych utworów trwa minuty; mieści się w limicie 30 min bez postępu dla stdio w Claude Code.
Źródło: Maciej, odpowiedź „1”.

## D8 – Cache wyniku per utwór (2026-12-17) · accepted
Decyzja: wynik analizy w `~/.cache/music-mcp`, klucz to ID z Deezera i wersja analizy; bez audio i bez adresu podglądu.
Dlaczego: bez cache każde wywołanie liczy listę od nowa; adres podglądu ma token z terminem ważności.
Odrzucone: brak cache; cache audio (kopie utworów na dysku).
Źródło: propozycja z planu, zatwierdzona z planem.

## D9 – Brakujący kandydat trafia do Skipped (2026-12-17) · accepted
Decyzja: kandydat bez dopasowania, bez podglądu albo z błędem pobrania trafia na listę `Skipped` z powodem, reszta jest rankowana; niedopasowany utwór wzorcowy to błąd narzędzia.
Dlaczego: lista 50 pozycji prawie zawsze ma brak; jeden błąd sieci nie może kosztować kilku minut liczenia.
Odrzucone: błąd całego wywołania.
Źródło: propozycja z planu; błędy pobrania dopisane po recenzji gałęzi 2026-12-18.

## D10 – Tylko pc (2026-12-17) · accepted
Decyzja: serwer działa tylko na `pc`.
Dlaczego: Essentia na PyPI nie ma kół dla Linuksa aarch64.
Odrzucone: librosa na `laptop` (druga implementacja tych samych liczb).
Źródło: Maciej, odpowiedź „1”.

## D11 – Checkpoint larger_clap_music_and_speech (2026-12-17) · accepted
Decyzja: `laion/larger_clap_music_and_speech`, audio 48 kHz mono.
Dlaczego: jedyny muzyczny checkpoint, który w teście z notatki rozróżniał etykiety.
Odrzucone: `laion/larger_clap_music` (ten sam wektor tekstu dla wszystkich etykiet), `laion/clap-htsat-unfused` (model ogólny).
Źródło: notatka vaulta „Modele AI do analizy muzyki”.

## D12 – BPM i tonacja z Essentii bez TensorFlow (2026-12-17) · accepted
Decyzja: `RhythmExtractor2013` (multifeature) i `KeyExtractor`, jak w harmonii.
Odrzucone: głowy TensorFlow Essentii (nastrój, danceability).
Źródło: plan 2026-12-17-music-mcp-v1.

## D13 – Wybór wersji nagrania (2026-12-19) · accepted
Kontekst: „LemON – Ptaki” trafiało w „Ptaki (Live)”, choć studyjne „Ptaki” było drugie.
Decyzja: spośród nagrań wykonawcy z pierwszego wyniku wygrywa to, którego dopiski w nawiasie zgadzają się z dopiskami zapytania; „feat.” i „Remastered” nie są inną wersją.
Dlaczego: ograniczenie do wykonawcy i wyjątek dla remasterów doszły po recenzji: bez nich cover wygrywał z „Yesterday (Remastered 2015)”, a „Alive” trafiało w „Alive (Live)”.
Odrzucone: dopasowanie po ISRC (D3).
Źródło: Maciej: „tak, wszystkie trzy” w sesji vaulta, „ok” na kształt w panelu sesji projektu; commit c0f8bbb.

## D14 – Drugie zapytanie samym tytułem (2026-12-19) · accepted
Kontekst: „DAVID FERREIRA SOUZA – Deep Force Cello” nie miało wyników; Deezer ma utwór pod współwykonawcą.
Decyzja: przy braku wyników serwer szuka samym tytułem i oznacza wynik „(matched by title only)”.
Konsekwencje: przy pospolitym tytule może trafić utwór innego wykonawcy; dopisek to sygnalizuje.
Źródło: jak D13.

## D15 – Etykiety gatunku: rap, ambient, film soundtrack (2026-12-19) · accepted
Kontekst: „Peter Sandberg – Deep” (pianino i smyczki) dostawał „hip hop 40%”.
Decyzja: „rap” zamiast „hip hop”, dodane „ambient” i „film soundtrack”.
Odrzucone: usunięcie grupy gatunku.
Źródło: jak D13.

## D16 – Instrumenty: szablon i zastrzeżenie (2026-12-19) · accepted
Kontekst: przy zespole z wokalem tag instrumentów prawie zawsze wskazywał „electric guitar”.
Decyzja: szablon „This music features {}” dla instrumentów i zastrzeżenie w opisie narzędzia `describe_track`.
Dlaczego: sześć sformułowań na 17 utworach nie usuwa błędu; ten szablon poprawia kilka wyników.
Odrzucone: ocena każdego instrumentu osobno, „jest” kontra „nie ma” (CLAP nie rozumie przeczenia: Einaudi „piano 18%”); samo zastrzeżenie; usunięcie grupy.
Źródło: Maciej: „tak” w sesji vaulta, „2” w panelu sesji projektu; commit 7fbd160.

## D17 – ISRC jako wejście (2026-12-19) · accepted
Kontekst: szukanie po nazwie zgaduje wersję nagrania; Spotify zna ISRC granego nagrania, a Deezer oddaje utwór po ISRC. `spotify-mcp-server` zaczyna wypisywać ISRC w osobnej zmianie.
Decyzja: napis utworu może zaczynać się od `isrc:<ISRC>`, z nazwą opcjonalną po spacji; wtedy podgląd idzie z Deezera po ISRC. Gdy Deezer nie zna ISRC: z nazwą szukanie po nazwie z dopiskiem, bez nazwy `Skipped`. Klucz cache zostaje przy ID z Deezera (D8).
Dlaczego: Maciej: „dobra to deezer moze zostac, mozemy zrobic isrc”; przedrostek nie zmienia parametrów narzędzi.
Odrzucone: obiekty `{name, isrc}` w `candidates` (zmiana schematu trzech narzędzi); zawsze `Skipped` przy nieznanym ISRC (klient musiałby ponawiać po nazwie); klucz cache po ISRC (zmienia D8 i unieważnia cache).
Konsekwencje: to samo nagranie może mieć dwa wpisy w cache pod różnymi ID (spec §7, flaga 8).
Źródło: Maciej w sesji vaulta; „tak” na trzy rekomendacje w panelu sesji projektu.

## D18 – Bez Music Flamingo (2026-12-19) · accepted
Kontekst: D1 zakładało dołożenie Music Flamingo po CLAP-ie i Essentii. Koszt: 16,5 GB wag, około 70 s na utwór na GPU z zamkniętą grą, obejścia NixOS. W teście mylił instrumenty; podobieństwa i doboru nie robi, a BPM i tonację pewniej daje Essentia.
Decyzja: Music Flamingo nie wchodzi do projektu.
Dlaczego: Maciej, na pytanie „a flamingo realnie cos da?” i odpowiedź sesji vaulta: „imo bez sensu”.
Odrzucone: druga warstwa z opisem słownym (argument za: niszowe utwory z wokalem, o których model językowy nic nie wie).
Źródło: Maciej w sesji vaulta, przekazane przez sesję vaulta; warunku powrotu nie podał.

## D19 – Tekst utworu z Whispera (2026-12-19) · accepted
Kontekst: sesja vaulta zaproponowała trzy dodatki: tekst z Whispera, spektrogram i akordy. W jej teście Whisper `small` czytał rap i czysty wokal, a śpiewu w gęstym miksie nie.
Decyzja: narzędzie `transcribe_lyrics`: Whisper `small` przez `faster-whisper` na całym miksie podglądu, bez cache; każdy segment z `exp(avg_logprob)`, żaden nie jest odrzucany. Akordów i melodii nie ma.
Dlaczego: Maciej wybrał wariant „a” (tekst i spektrogram, bez akordów). Wagi `small` były już na dysku, a zestaw był sprawdzony na `pc`.
Odrzucone: Whisper z `transformers` (sonda na 4 podglądach nie skończyła się w 9 minut, przyczyna niesprawdzona; pewność języka trzeba liczyć ręcznie); filtr VAD (z 10 utworów z wokalem zostawił tekst w 2); odrzucanie segmentów progiem (zmyślone „You” i prawdziwy wers z „HUMBLE.” mają tę samą liczbę 0,45); tekst w cache (zmienia D8, fragmenty tekstów na dysku).
Konsekwencje: nowa zależność `faster-whisper`; każde wywołanie liczy od nowa.
Źródło: Maciej: „a” w sesji vaulta; „2 tak”, „3 tak” w panelu sesji projektu.

## D20 – Spektrogram jako obraz (2026-12-19) · accepted
Kontekst: Claude przyjmuje obrazy; w ślepym teście sesji vaulta dopasował 5 z 5 spektrogramów do tytułów.
Decyzja: narzędzie `render_spectrogram` zwraca PNG 1600×600 w odpowiedzi MCP, z parametrami obrazu z tamtego testu; bez pliku na dysku i bez cache.
Dlaczego: obraz w odpowiedzi dociera do modelu bez dodatkowego kroku (sprawdzone w Claude Code 2.1.332).
Odrzucone: ścieżka do pliku PNG (dodatkowy odczyt i pliki do sprzątania); `librosa` (pasma mel liczy zainstalowany `transformers.audio_utils`).
Konsekwencje: nowa zależność `matplotlib`.
Źródło: jak D19.

## D21 – Publiczne repo na AGPL-3.0, README po angielsku (2026-12-19) · accepted
Decyzja: repo publiczne `mpeciakk/music-mcp` na GitHubie z całą historią commitów; README po angielsku; `spec.md`, `decisions.md` i `CLAUDE.md` zostają po polsku; licencja kodu AGPL-3.0.
Dlaczego: Maciej: „readme ma być po angielsku, repo ogólnie publiczne”. AGPL, bo serwer importuje Essentię, która jest na AGPL-3.0. Historia bez zmian, jak w publicznym `wow-mcp`.
Odrzucone: jeden świeży commit bez `.flow/` (traci historię i dowody decyzji); tłumaczenie speca i decyzji; licencja MIT (uruchomienie z Essentią i tak podlega AGPL).
Konsekwencje: w publicznej historii są ścieżki `/home/m/…`, odwołania do vaulta, cytaty Macieja i jego adres e-mail w commitach.
Źródło: Maciej w sesji vaulta; „tak” na cztery punkty w panelu sesji projektu.
