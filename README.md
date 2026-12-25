# Indirekte Reziprozität: Reputation statt Gedächtnis – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-indirekte-reziprozitaet-demo.streamlit.app/)**

Achtes Stück der **Wiederholte-Spiele-Linie** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“.
Nachfolger von [replikator-demo](https://sebastianhanisch-replikator-demo.streamlit.app/) und [tit-for-tat-demo](https://sebastianhanisch-tit-for-tat-demo.streamlit.app/): dort
trafen sich dieselben Partner wieder, hier **wechseln die Partner**, und Kooperation gelingt nur über eine öffentliche **Reputation**. Die Kante ist ein `fix`: direkte Reziprozität
braucht Wiederbegegnung, die indirekte nicht.

Vehikel: Spediteure und Subunternehmer auf einer Frachtbörse; jede Woche trifft jeder einen zufälligen anderen und kann ihm helfen (Kosten 1, Nutzen b). Eigennutz und Imitation sind
Modellannahmen.

## Warum dieses Problem

Wer einem Fremden hilft, der nie zurückhilft, braucht einen Dritten, der das sieht und danach hilft. Das gelingt nur, wenn es eine Regel gibt, **wer als gut gilt**. Unter der naheliegenden
Regel (wer hilft, ist gut) bricht der gute Ruf ein, sobald Fehler passieren. Die Demo rechnet das exakt in einer großen Population und zeigt, welche Regeln stabil sind.

## Modell

Drei Strategien: Immer helfen, Nie helfen, Diskriminierer (hilft nur Empfängern mit gutem Ruf). Vier Bewertungsregeln: Image Scoring (erster Ordnung, nur die Handlung zählt), Stern Judging,
Simple Standing und Shunning (zweiter Ordnung, auch der Ruf des Empfängers zählt). Öffentliche Bewertung, Ausführungsfehler e1 und Bewertungsfehler e2. Die stationäre Reputation je Strategie ist eine **affine Gleichung** in g und exakt lösbar; daraus
folgen Auszahlungen, der Invasionsvorteil seltener Strategien und die Replikatordynamik.

## Methodik

- **Reputation:** `reputations`: g = A/(1 − B) aus der affinen Gleichung; unbestimmt (Fehlermeldung), wenn B = 1.
- **Auszahlung:** `payoffs`: b · (erhaltene Hilfe) − c · (geleistete Hilfe).
- **Stabilität:** `invasion_fitness`: Vorteil eines seltenen Eindringlings gegenüber der residenten Strategie.
- **Dynamik:** `integrate`: Replikatordynamik auf dem Simplex (Runge-Kutta 4. Ordnung).

## Befunde (gemessen, keine Behauptungen)

b/c = 3, e1 = e2 = 0,02, reine Diskriminierer-Population.

| Regel | guter Ruf | Auszahlung | Vorteil Immer helfen | Vorteil Nie helfen | Befund |
|---|---|---|---|---|---|
| Stern Judging | 96,2 % | 1,885 | −0,144 | −1,717 | stabil |
| Simple Standing | 96,2 % | 1,885 | −0,038 | −1,717 | stabil, Immer helfen fast neutral |
| Image Scoring | 33,8 % | 0,662 | **+1,183** | −0,603 | **instabil**, guter Ruf bricht ein |
| Shunning | 33,8 % | 0,662 | −0,649 | −0,603 | stabil, aber kaum Kooperation |

Test: `test_stability_table_at_two_percent_errors`, `test_only_image_scoring_is_unstable_against_always_help`.

| Frage | Befund | Test |
|---|---|---|
| Was passiert ohne Fehler? | Bei Image Scoring und Shunning ist die Reputation **unbestimmt**: jedes g ist stationär. Stern Judging und Standing: g = 1, Immer helfen ein neutraler Eindringling (Vorteil 0). | `test_without_errors_two_norms_are_undetermined_and_always_help_is_neutral_elsewhere` |
| Image Scoring nur mit Ausführungsfehlern? | Der gute Ruf ist stationär **null**: gut wird nur, wer wirklich hilft, und Diskriminierer helfen nur Guten; der Anteil Guter schrumpft so jede Runde um den Faktor 1 − e1. | `test_reputation_collapse_under_image_scoring_with_execution_errors_only` |
| Zehn Prozent Fehler? | Stern Judging: guter Ruf 83,3 %, Auszahlung 1,50, Immer helfen −0,474. | `test_ten_percent_errors` |
| Wo enden die Dynamiken (b/c = 3)? | Stern Judging mit 2 % Fehlern aus (5 % Immer helfen, 5 % Nie helfen): 100 % Diskriminierer. Image Scoring mit 2 % Fehlern vom selben Start: am Ende der Rechnung (t = 150) 64,5 % Immer helfen und 35,5 % Diskriminierer. Das ist ein Punkt auf einer ganzen Linie von Ruhepunkten: bei einem Diskriminierer-Anteil von c/(b(1 − e1)(1 − 2e2)) = 35,4 % sind alle drei Strategien gleich gut, egal wie sich der Rest aufteilt; welcher Punkt erreicht wird, hängt vom Start ab. Mit 10 % Fehlern und 50 % Nie helfen am Anfang kippt auch Stern Judging zu Nie helfen. | `test_dynamics_end_states`, `test_image_scoring_has_a_line_of_rest_points` |
| Hängt die Stabilität am Nutzen b/c? | Ja, über eine Schwelle: Sobald Fehler vorkommen, ist Nie helfen als Eindringling genau dann im Nachteil, wenn b/c > 1/((1 − e1)(1 − 2e2)) (in allen vier Regeln; bei b = 1,5 und je 20 % Fehlern dringt Nie helfen ein). Der Vorteil von Immer helfen ist bei Stern Judging, Standing und Shunning bei jedem b/c negativ, bei Image Scoring oberhalb derselben Schwelle positiv und darunter negativ. Ausnahme: bei Image Scoring und Shunning ohne Bewertungsfehler (e2 = 0) ist der gute Ruf null und Nie helfen weder im Vor- noch im Nachteil. Geprüft auf dem ganzen Reglerraster (ohne die Zellen ohne Fehler). | `test_signs_of_the_invaders_follow_the_b_over_c_threshold` |

### Befunde gegenüber dem Plan

Der Plan erwartete „Image Scoring instabil, Leading Eight stabil bei öffentlicher Bewertung“. Das bestätigt sich für die zwei der acht „Leading Eight“, die hier enthalten sind (Stern
Judging, Simple Standing, beide zweiter Ordnung; Pacheco u. a. 2006); die anderen sechs sind Regeln dritter Ordnung (die Bewertung hängt auch vom Ruf des Spenders ab) und nicht enthalten. Zusätzlich
zeigt die Rechnung: Shunning ist **stabil**, aber mit nur 34 % gutem Ruf und 0,66 Punkten ein schlechtes Gleichgewicht; Stabilität ist also nicht dasselbe wie Wohlfahrt. Und bei
vielen Fehlern (10 %) kippt ein hoher Anfangsanteil von Nie helfen die Population: Vom Start 10 % Immer helfen und 50 % Nie helfen enden alle vier Regeln bei Nie helfen; mit 5 % Immer helfen statt 10 % enden Stern Judging und Shunning bei Diskriminierern, Simple Standing und Image Scoring bei Nie helfen (b/c = 3; die Regler der App reichen nur bis 45 %). Stabilität gegen **seltene** Eindringlinge ist keine globale Aussage.

## Ehrliche Grenzen

- **Öffentliche Bewertung:** alle teilen dieselbe Reputation. Bei privater Bewertung können Wahrnehmungsfehler die Kooperation untergraben (Nowak und Sigmund 2005); hier nicht gerechnet.
- **Unendliche, durchmischte Population:** Drift in kleinen Populationen und Netzwerke ändern die Ergebnisse.
- **Nur Regeln bis zur zweiten Ordnung, drei Strategien:** sechs der acht „Leading Eight“ (dritte Ordnung) sind nicht enthalten.
- **Gleichverteilte, unabhängige Fehler**, Imitation nach Auszahlung als einzige Lernregel.
- **Literatur:** Nowak und Sigmund, [IIASA IR-98-040](https://pure.iiasa.ac.at/id/eprint/5608/) (1998) und [IR-05-079](https://pure.iiasa.ac.at/id/eprint/7763/) (2005); Pacheco, Santos und Chalub, [PLoS Computational Biology 2, e178](https://doi.org/10.1371/journal.pcbi.0020178) (2006). Die Arbeit von Ohtsuki und Iwasa zu den „Leading Eight“ ist nach den beiden letzten zitiert.

## Verifikation

- **Kern:** je Einheit eine Handrechnung (Reputation je Regel und Strategie, mit und ohne Fehler, Auszahlungen, Invasionsvorteile, Replikatordynamik).
- **Orakel** (`tests/test_oracle_indirekte_reziprozitaet.py`): (1) eine **agentenbasierte Simulation** einer Population von 6000 Spielern über 160 Runden gegen die exakte Reputation je
  Strategie und die Auszahlung, für alle vier Regeln; (2) die Reputation als Fixpunkt gegen die Iteration g ← F(g); (3) die Replikatordynamik gegen `scipy.integrate.solve_ivp`.
- **Claims:** jede Zahl dieses READMEs in `tests/test_claims.py`.
- **Oberfläche:** AppTest (jeder Button, jeder Regler am Minimum und Maximum, Permalink begrenzt und rastet ein, Strategien und Regeln erklärt, Fall ohne Fehler warnt) und Footer-Test.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App |
| `ire_algorithm.py` | Kern: Reputation, Auszahlung, Invasionsvorteil, Replikatordynamik |
| `ire_constants.py` | Regler-Grenzen, Regeln, Farben, Presets |
| `ire_evaluation.py` | Analyse, Stabilitätstabelle, Trajektorien, Verdikt |
| `ire_presets.py` | Permalink (Begrenzen und Einrasten), Presets |
| `ire_visualization.py` | Plotly-Abbildungen (Simplex, Achsen gesperrt) |
| `requirements-dev.txt` | Laufzeit plus pytest und scipy (nur Orakel) |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Handrechnung, Orakel, Claims, Presets, AppTest-Smoke-Test, Footer |

## Bewusst nicht umgesetzt

- **Private Bewertung (jeder hat eine eigene Meinung):** eigenes Modell, deutlich aufwendiger.
- **Die sechs „Leading Eight“ dritter Ordnung:** eigener Regelraum.
- **Endliche Populationen und Netzwerke:** siehe replikator-demo für die endliche Population.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
