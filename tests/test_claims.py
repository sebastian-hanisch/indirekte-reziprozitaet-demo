"""Jede Zahl aus README und App wird hier über die echten Auswertungsfunktionen nachgerechnet (DEMO-PLAYBOOK §4)."""

import pytest

import ire_algorithm as A
import ire_constants as C
import ire_evaluation as E


def table(b=3.0, e=0.02):
    return {r["norm"]: r for r in E.stability_table(b, e, e)}


def test_stability_table_at_two_percent_errors():
    t = table()
    assert t["SJ"]["g"] == pytest.approx(0.962, abs=0.001) and t["SJ"]["f"] == pytest.approx(1.885, abs=0.001)
    assert t["SJ"]["allc"] == pytest.approx(-0.144, abs=0.001) and t["SJ"]["alld"] == pytest.approx(-1.717, abs=0.001)
    assert t["SS"]["g"] == pytest.approx(0.962, abs=0.001) and t["SS"]["allc"] == pytest.approx(-0.038, abs=0.001)
    assert t["IS"]["g"] == pytest.approx(0.338, abs=0.001) and t["IS"]["f"] == pytest.approx(0.662, abs=0.001)
    assert t["IS"]["allc"] == pytest.approx(1.183, abs=0.001) and t["IS"]["alld"] == pytest.approx(-0.603, abs=0.001)
    assert t["SH"]["g"] == pytest.approx(0.338, abs=0.001) and t["SH"]["allc"] == pytest.approx(-0.649, abs=0.001)


def test_only_image_scoring_is_unstable_against_always_help():
    t = table()
    unstable = [k for k, r in t.items() if r["allc"] >= -1e-9 or r["alld"] >= -1e-9]
    assert unstable == ["IS"]


def test_without_errors_two_norms_are_undetermined_and_always_help_is_neutral_elsewhere():
    t = {r["norm"]: r for r in E.stability_table(3.0, 0.0, 0.0)}
    assert not t["IS"]["determined"] and not t["SH"]["determined"]
    assert t["SJ"]["g"] == pytest.approx(1.0) and t["SJ"]["allc"] == pytest.approx(0.0, abs=1e-6)
    assert t["SS"]["allc"] == pytest.approx(0.0, abs=1e-6)


def test_ten_percent_errors():
    t = table(3.0, 0.10)
    assert t["SJ"]["g"] == pytest.approx(0.833, abs=0.001) and t["SJ"]["f"] == pytest.approx(1.500, abs=0.001)
    assert t["SJ"]["allc"] == pytest.approx(-0.474, abs=0.001)


def test_reputation_collapse_under_image_scoring_with_execution_errors_only():
    assert A.reputations(A.monomorphic("DISC"), "IS", 0.02, 0.0)[0] == pytest.approx(0.0, abs=1e-12)


def test_dynamics_end_states():
    def end(norm, e, start):
        return E.analyse(E.Settings(norm, 3.0, e, e, *start))

    assert end("SJ", 0.02, (0.05, 0.05)).winner == "DISC"
    assert end("SS", 0.02, (0.3, 0.1)).final[2] > 0.99
    im = end("IS", 0.02, (0.05, 0.05))
    assert im.final[0] == pytest.approx(0.645, abs=0.01) and im.final[2] == pytest.approx(0.355, abs=0.01) and im.final[1] < 0.01
    assert end("SJ", 0.10, (0.1, 0.5)).winner == "ALLD"                         # zu viele Nie-Helfer am Anfang kippen die Population
    assert end("IS", 0.10, (0.1, 0.5)).winner == "ALLD"
    assert end("SS", 0.10, (0.1, 0.5)).winner == "ALLD" and end("SH", 0.10, (0.1, 0.5)).winner == "ALLD"
    assert [end(n, 0.10, (0.05, 0.5)).winner for n in ("SJ", "SH", "SS", "IS")] == ["DISC", "DISC", "ALLD", "ALLD"]


def test_image_scoring_has_a_line_of_rest_points():
    b, e = 3.0, 0.02
    disc = C.COST / (b * (1 - e) * (1 - 2 * e))
    assert disc == pytest.approx(0.354, abs=0.001)
    for allc in (0.2, 0.5, 1 - disc):
        f = A.payoffs({"ALLC": allc, "ALLD": 1 - disc - allc, "DISC": disc}, "IS", b, e, e)["f"]
        assert f["ALLC"] == pytest.approx(f["ALLD"], abs=1e-9) and f["DISC"] == pytest.approx(f["ALLD"], abs=1e-9)


def test_verdicts():
    stable = E.Settings("SJ")
    assert E.verdict(E.analyse(stable), stable)[0] == "success"
    unstable = E.Settings("IS")
    level, text = E.verdict(E.analyse(unstable), unstable)
    assert level == "warning" and "nicht stabil" in text and "Immer-helfen" in text
    undetermined = E.Settings("IS", 3.0, 0.0, 0.0)
    level, text = E.verdict(E.analyse(undetermined), undetermined)
    assert level == "warning" and "unbestimmt" in text


def test_verdict_names_a_neutral_invader_without_calling_it_an_advantage():
    neutral = E.Settings("SH", 3.0, 0.02, 0.0)                       # guter Ruf null: Nie helfen weder im Vor- noch im Nachteil
    level, text = E.verdict(E.analyse(neutral), neutral)
    assert level == "warning" and "Nie-helfen ist weder im Vor- noch im Nachteil" in text and "Vorteil von 0" not in text
    assert "steht" not in text and "Auszahlung bei" in text
    knapp = E.Settings("SJ", 1.5, 0.02, 0.16)                        # Vorteil 0,0003: darf nicht als „0,000“ erscheinen
    level, text = E.verdict(E.analyse(knapp), knapp)
    assert level == "warning" and "Nie-helfen hat einen Vorteil von 0,0003" in text


def test_reputation_vs_error_curves():
    g = {}
    for key in C.NORM_KEYS:
        g[key] = [A.payoffs(A.monomorphic("DISC"), key, 3.0, e, e)["g"] for e in (0.01, 0.05, 0.1)]
    assert g["SJ"][0] > 0.9 and g["SJ"] == sorted(g["SJ"], reverse=True)
    assert all(0.30 < v < 0.40 for v in g["IS"]) and all(0.30 < v < 0.40 for v in g["SH"])


def test_trajectory_start_points_are_inside_the_simplex():
    pts = E.start_points()
    assert pts and all(x > 0 and y > 0 and x + y < 0.95 for x, y in pts)
    trajs = E.trajectories(E.Settings("SJ"))
    assert len(trajs) == len(pts) and all(abs(sum(t["end"]) - 1.0) < 1e-9 for t in trajs)


def test_signs_of_the_invaders_follow_the_b_over_c_threshold():
    """Ganzes Reglerraster mit Fehlern (ohne e1 = e2 = 0): Nie helfen bleibt genau dann draußen, wenn b/c > 1/((1 − e1)(1 − 2e2)) (Ausnahme: Image Scoring und Shunning mit e2 = 0,
    dort neutral); Immer helfen dringt nur bei Image Scoring ein, und nur oberhalb derselben Schwelle."""
    fehler = [round(0.01 * i, 2) for i in range(21)]
    for b in [1.5 + 0.5 * i for i in range(18)]:
        for e1 in fehler:
            for e2 in fehler:
                if e1 == 0 and e2 == 0:
                    continue
                schwelle = 1.0 / ((1.0 - e1) * (1.0 - 2.0 * e2))
                for norm in C.NORM_KEYS:
                    allc = A.invasion_fitness("DISC", "ALLC", norm, b, e1, e2)
                    alld = A.invasion_fitness("DISC", "ALLD", norm, b, e1, e2)
                    if e2 == 0 and norm in ("IS", "SH"):
                        assert alld == pytest.approx(0.0, abs=1e-9), (norm, b, e1, alld)      # guter Ruf null: Diskriminierer helfen niemandem
                    else:
                        assert (alld < 0) == (b > schwelle), (norm, b, e1, e2, alld)
                    if norm == "IS":
                        assert (allc > 0) == (b > schwelle), (b, e1, e2, allc)
                    else:
                        assert allc < 0, (norm, b, e1, e2, allc)
    assert A.invasion_fitness("DISC", "ALLD", "SJ", 1.5, 0.2, 0.2) > 0
    # Simple Standing und Shunning: die Größe ist sogar von b unabhängig (gleicher Ruf wie Diskriminierer, nur die Kosten unterscheiden sich)
    assert A.invasion_fitness("DISC", "ALLC", "SS", 1.2, 0.02, 0.02) == pytest.approx(A.invasion_fitness("DISC", "ALLC", "SS", 10.0, 0.02, 0.02), abs=1e-6)
