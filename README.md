# music-mcp

Serwer MCP, przez który asystent (Claude Code) pyta o brzmienie utworu. Audio to około 30-sekundowy podgląd z Deezera; embeddingi i tagi liczy CLAP (`laion/larger_clap_music_and_speech`), BPM i tonację Essentia, tekst Whisper `small`, a spektrogram asystent ogląda sam jako obraz. Wszystko na CPU, tylko na `pc` (Essentia nie ma kół dla Linuksa aarch64).

## Narzędzia

Utwór to napis „wykonawca – tytuł”. Żeby dostać dokładnie jedno nagranie, poprzedź go kodem ISRC: `isrc:GB45A1901419 Peter Sandberg – Deep` (sama nazwa po kodzie jest opcjonalna). Serwer bierze wtedy podgląd z Deezera po ISRC i niczego nie zgaduje; gdy Deezer nie zna kodu, szuka po nazwie i dopisuje `(ISRC not on Deezer, matched by name)`, a bez nazwy pomija utwór.

Bez ISRC odpowiedź pokazuje, który utwór Deezer dopasował. Wykonawcę wyznacza pierwszy wynik z podglądem; spośród jego nagrań w pierwszych pięciu wynikach wygrywa to, którego dopiski w nawiasie zgadzają się z zapytaniem: bez „(Live)” w zapytaniu wersja studyjna przed koncertową, z „(Edit)” w zapytaniu wersja „(Edit)”. Dopiski „(feat. …)” i „(Remastered …)” nie liczą się jako inna wersja. Gdy każde nagranie ma niechciany dopisek, zostaje pierwsze. Gdy zapytanie nie zwraca nic, serwer szuka samym tytułem i oznacza wynik dopiskiem `(matched by title only)`: wykonawca może wtedy być inny.

| Narzędzie | Parametry | Wynik |
|---|---|---|
| `describe_track` | `track` | BPM, tonacja, po trzy najmocniejsze tagi z grup: gatunek, instrumenty, wokal |
| `find_similar` | `track`, `candidates` (do 50) | kandydaci malejąco po podobieństwie brzmienia do utworu wzorcowego |
| `match_description` | `description` (po angielsku), `candidates` (do 50) | kandydaci malejąco po dopasowaniu do opisu |
| `transcribe_lyrics` | `track` | język i tekst podglądu z czasami; przy każdej linii średnie prawdopodobieństwo tokenu z Whispera |
| `render_spectrogram` | `track` | spektrogram mel podglądu jako obraz PNG 1600×600 |

Tekst jest czytelny przy rapie i czystym wokalu, z pojedynczymi przekręconymi słowami; śpiew w gęstym miksie bywa zmyślony, a na muzyce bez wokalu Whisper potrafi wypisać „Music”, „You” albo „I” z niskim prawdopodobieństwem. Oba narzędzia pobierają podgląd przy każdym wywołaniu i niczego nie zapisują; transkrypcja trwa 5–20 s.

Tagi to zgadywanie zero-shot CLAP-a na 30-sekundowym wycinku. Instrumenty są wiarygodne, gdy jeden dominuje (pianino, smyczki, saksofon); przy zespole z wokalem wynik często wskazuje „electric guitar” niezależnie od składu. Ocena każdego instrumentu osobno („jest” kontra „nie ma”) wypadła gorzej, bo CLAP nie rozumie przeczenia. Gatunek zależy od sformułowania etykiet i jest wskazówką.

Kandydat, którego Deezer nie zna albo dla którego nie ma podglądu, trafia na listę `Skipped` z powodem.

Pierwsze wywołanie na nowym utworze trwa od około 4 s na utwór na wolnej maszynie do około 12 s przy obciążonym procesorze, plus 5–10 s ładowania modelu; wynik zostaje w `~/.cache/music-mcp` (embedding i liczby, bez audio). Wagi CLAP-a pobierają się przy pierwszym użyciu do `~/.cache/huggingface`.

## Wpis do `.mcp.json`

```json
"music": {
  "command": "uv",
  "args": ["run", "--directory", "/home/m/projects/music-mcp", "music-mcp"]
}
```

## Testy

```
uv run pytest              # logika, bez sieci i modeli
uv run pytest -m live      # Deezer i modele: BPM i tonacja znanych utworów
uv run python scripts/smoke.py   # serwer przez stdio w czystym środowisku, trzy narzędzia
```

Wynik sondy środowiska (wersje, sposób liczenia embeddingu, czasy): `.flow/probes/2026-12-17-env.md`.

## Licencje

Narzędzie prywatne. Wagi CLAP-a: apache-2.0 według karty `larger_clap_music`; Essentia: AGPL, modele CC BY-NC-SA; podglądy należą do Deezera i nie są zapisywane.
