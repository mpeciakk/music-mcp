| date | plan | finding | severity | changed D | behaviour |
|---|---|---|---|---|---|
| 2026-12-17 | music-mcp-v1 | tagi liczone z osobnych embeddingów bez `logit_scale` dają prawie równe prawdopodobieństwa, a sonda i testy sprawdzały tylko ranking i sumę | serious | no (akceptacja zadań 1 i 3) | yes |
| 2026-12-17 | music-mcp-v1 | Weryfikacja nie wymieniała listy utworów, a wymyślony tytuł przy luźnym zapytaniu może dostać dopasowanie zamiast trafić do Skipped | serious | no (sekcja Weryfikacja) | yes |
| 2026-12-17 | music-mcp-v1 | dekodowanie MP3 z Deezera do 48 kHz i 44,1 kHz nigdzie nieustalone | minor | no (punkt sondy) | yes |
| 2026-12-17 | music-mcp-v1 | ładowanie modelu przy starcie serwera liczy się do limitu połączenia MCP | minor | no (akceptacja zadania 3) | yes |
| 2026-12-17 | music-mcp-v1 | sprawdzenie cache w Weryfikacji bez warunku zaliczenia | minor | no (linia zastąpiona odesłaniem do testu) | no |
| 2026-12-17 | music-mcp-v1 | niejasne, który wariant torch (CPU czy CUDA) | minor | no (odrzucone: bez przypadku błędnego zachowania) | no |
