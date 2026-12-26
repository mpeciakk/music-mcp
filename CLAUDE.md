## Dokumentacja projektu

`spec.md` opisuje, czym projekt jest teraz: cel, zachowanie, kontrakty,
inwarianty, punkty otwarte i jak to zweryfikować. Przeczytaj go w całości
przed zmianą i zanim zapytasz użytkownika o coś, co spec może rozstrzygać.
`decisions.md` obok niego to log decyzji: dlaczego tak, co odrzucono.

- Zmiana zachowania opisanego w specu aktualizuje spec razem z kodem (w runie:
  jednym commitem po ostatnim tasku); nieaktualny spec szkodzi bardziej niż brak.
- „(D7)” w specu odsyła do wpisu w `decisions.md` – przeczytaj go, zanim
  zmienisz to miejsce. Zmianę sprzeczną z decyzją najpierw uzgodnij
  z użytkownikiem, potem dopisz nowy wpis (następny numer po ostatnim
  `## D`) i zmień status starego; treści starego wpisu nie przepisuj.
- Spec opisuje stan, nie historię ani pracę: bez uzasadnień, changelogu, TODO.
- Numery sekcji (§N) i decyzji (DN) są stałe. Kod cytuj ścieżką i symbolem.

## Katalog `.flow/`

`.flow/` to warsztat autora: plany zmian przygotowane z Claude Code. To
historia; źródłem prawdy o stanie projektu jest spec. Repo jest publiczne,
więc cały katalog zostaje na dysku autora, poza gitem.

- `.flow/plans/RRRR-MM-DD-<zmiana>.md` – plan jednej zmiany według stanu
  z chwili planowania: decyzje, zadania i sekcja `## Rulings` z rozstrzygnięciami
  z pracy. Czytaj go, gdy szukasz, dlaczego zmianę zrobiono. Może opisywać
  stan, którego już nie ma.
- `.flow/probes/`, `.flow/reviews/` – sondy i recenzje: dowody dla decyzji.
- `.flow/run/` – lokalny stan narzędzia autora.

Nie edytuj tych plików i nie twórz tam własnych planów.
