"""The hand-in cell with a stand-in Rakiura helper: the notebook itself, the answers and the figures go on
the step. test_portal.py runs the same path through the real helper against a fake portal."""

import json
import sys
import types
from pathlib import Path

import matplotlib.pyplot as plt
import pytest

import nmrtrain as nt

PART = "capstone-verdict"
NOTEBOOK = "notebooks/01_capstone_ala_ala_vs_gly_gly.ipynb"


@pytest.fixture
def helper(monkeypatch, tmp_path):
    """A stand-in for the Rakiura helper (0.4.0, with hand_in) that records every call it gets."""
    calls = []
    module = types.ModuleType("rakiura")
    module._session = types.SimpleNamespace(quiet=False, run_id="run-1")
    module.started = True
    module.handed_in = True

    def record(name):
        def call(*args, **kwargs):
            calls.append((name, args, kwargs))
            return True

        return call

    def start(**kwargs):
        calls.append(("start", (), kwargs))
        return module.started

    def hand_in(**kwargs):
        calls.append(("hand_in", (), kwargs))
        return module.handed_in

    def stage(body):
        calls.append(("stage", (body,), {"quiet": module._session.quiet}))
        return True

    module.start = start
    module.done = record("done")
    module.stage_text = record("stage_text")
    module.submit = record("submit")
    module.hand_in = hand_in
    module._artifacts = types.SimpleNamespace(stage=stage)
    module.me = lambda show: {"member": {"name": "Ada"}}
    module._colab_secret = lambda: None
    module._credentials_path = lambda: str(tmp_path / "no-credentials")
    module.calls = calls
    monkeypatch.setitem(sys.modules, "rakiura", module)
    steps = tmp_path / "steps.json"  # no step ids: files go on the part's step
    steps.write_text(json.dumps({"notebooks": {}}))
    monkeypatch.setenv("NMRTRAIN_STEPS", str(steps))
    return module


def _fig():
    fig, ax = plt.subplots(figsize=(2, 2))
    ax.plot([0, 1], [0, 1])
    return fig


def hand_in_capstone(figures: dict | None = None) -> None:
    nt.record.handin(
        PART,
        figures=figures,
        verdict={"AA": {"call": "degrades", "left": "most"}, "note": "acid peak moved | a little"},
        numbers={"AA_call": "degrades"},
    )


def names(helper) -> list[str]:
    return [name for name, _, _ in helper.calls]


def backup_folder() -> Path:
    return Path(nt.portal.state.handin_dir, PART)


def test_the_answers_table_flattens_the_verdict():
    table = nt.record.answers_table({"AA": {"call": "degrades", "peaks": [1.5, 2]}, "note": "a | b", "x": None})
    assert table.splitlines() == [
        "| Question | Your answer |",
        "|---|---|",
        "| AA call | degrades |",
        "| AA peaks | 1.5, 2 |",
        "| note | a / b |",
        "| x | (empty) |",
    ]


def test_connected_hands_in_the_notebook_answers_and_figures(helper, monkeypatch, capsys):
    monkeypatch.setenv("RAKIURA_LIVE", "1")
    nt.portal.connect(NOTEBOOK)
    capsys.readouterr()
    fig = _fig()
    hand_in_capstone({"stack": fig})
    assert names(helper) == ["start", "done", "stage", "stage", "hand_in"]
    assert helper.calls[1][2]["figures"] == [fig]
    staged = [call[1][0] for call in helper.calls if call[0] == "stage"]
    assert [body["title"] for body in staged] == [f"{PART} results.md", f"{PART} verdict.json"]
    assert all(body["checkpoint"] == PART and body["runId"] == "run-1" for body in staged)
    assert "| AA call | degrades |" in staged[0]["fileText"]
    assert json.loads(staged[1]["fileText"])["verdict"]["AA"]["call"] == "degrades"
    assert all(call[2]["quiet"] for call in helper.calls if call[0] == "stage")
    assert helper._session.quiet is False
    assert helper.calls[-1] == ("hand_in", (), {"part": PART})
    printed = capsys.readouterr().out
    assert nt.record.HANDED_IN in printed
    assert "Saved for your hand-in" not in printed
    assert not backup_folder().exists()


def test_not_connected_the_hand_in_cell_signs_in_first(helper, monkeypatch, capsys):
    monkeypatch.delenv("RAKIURA_LIVE")
    assert nt.portal.connect(NOTEBOOK) == "offline"  # no key: no click asked
    assert helper.calls == []
    hand_in_capstone()
    assert helper.calls[0] == ("start", (), {"notebook": NOTEBOOK, "repo": nt.portal.DEFAULT_REPO, "quiet": False})
    assert names(helper)[1:] == ["done", "stage", "stage", "hand_in"]
    assert nt.record.HANDED_IN_NO_PLOTS in capsys.readouterr().out


def test_a_sign_in_that_does_not_happen_in_colab_hands_in_nothing_and_writes_nothing(helper, monkeypatch, capsys):
    monkeypatch.delenv("RAKIURA_LIVE")
    monkeypatch.setattr(nt.portal, "in_colab", lambda: True)
    helper.started = False
    hand_in_capstone({"stack": _fig()})
    assert names(helper) == ["start"]
    printed = capsys.readouterr().out
    assert nt.record.NOT_HANDED_IN in printed
    assert "backup" not in printed
    assert not backup_folder().exists()


def test_offline_outside_colab_keeps_a_backup_that_says_it_is_not_the_hand_in(capsys):
    hand_in_capstone({"stack": _fig()})
    assert sorted(p.name for p in backup_folder().iterdir()) == ["stack.png", "verdict.json"]
    printed = capsys.readouterr().out
    assert "It is not the hand-in" in printed
    assert nt.record.NOT_HANDED_IN in printed
    assert "Saved for your hand-in" not in printed
    assert "attach these files" not in printed


@pytest.mark.parametrize(("colab", "says"), [(True, "File > Download"), (False, "Save the notebook")])
def test_a_hand_in_that_fails_says_what_to_do_and_never_stops_the_cell(helper, monkeypatch, capsys, colab, says):
    monkeypatch.setenv("RAKIURA_LIVE", "1")
    monkeypatch.setattr(nt.portal, "in_colab", lambda: colab)
    nt.portal.connect(NOTEBOOK)
    helper.handed_in = False
    hand_in_capstone()
    printed = capsys.readouterr().out
    assert "Your notebook did not reach the step." in printed
    assert says in printed


def test_a_hand_in_that_raises_never_stops_the_cell(helper, monkeypatch, capsys):
    monkeypatch.setenv("RAKIURA_LIVE", "1")
    nt.portal.connect(NOTEBOOK)

    def broken(**kwargs):
        raise RuntimeError

    helper.hand_in = broken
    helper._artifacts = None  # and a helper whose staging call moved
    hand_in_capstone()
    assert "Your notebook did not reach the step." in capsys.readouterr().out
    assert helper._session.quiet is False


def test_an_older_helper_without_hand_in_says_so(helper, monkeypatch, capsys):
    monkeypatch.setenv("RAKIURA_LIVE", "1")
    nt.portal.connect(NOTEBOOK)
    del helper.hand_in
    hand_in_capstone()
    printed = capsys.readouterr().out
    assert "too old to hand in the notebook itself" in printed
    assert "Your notebook did not reach the step." in printed


def test_shared_table_rows_go_on_the_step_when_connected(helper, monkeypatch, capsys):
    monkeypatch.setenv("RAKIURA_LIVE", "1")
    nt.portal.connect(NOTEBOOK)
    nt.record.save_rows([{"row_id": "AA-98"}], "dipeptide-verdict")
    body = helper.calls[-1][1][0]
    assert body["title"] == "dipeptide-verdict replication_rows.csv"
    assert body["mimeType"] == "text/csv"
    assert body["fileText"].splitlines()[1].startswith("AA-98")
    assert "on the step too" in capsys.readouterr().out
    assert not Path(nt.portal.state.handin_dir, "dipeptide-verdict").exists()


def test_shared_table_rows_offline_outside_colab_are_a_backup(capsys):
    nt.record.save_rows([{"row_id": "AA-98"}], "dipeptide-verdict")
    assert Path(nt.portal.state.handin_dir, "dipeptide-verdict", "replication_rows.csv").exists()
    assert "(backup)" in capsys.readouterr().out
