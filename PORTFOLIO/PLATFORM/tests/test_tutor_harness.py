"""Tutor harness: settings validation, retrieval knobs and the keep-only-winners rule (no API calls)."""
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("OWNER_KEY", "t")
os.environ.setdefault("CERT_SIGNING_KEY", "t")

from app import tutor  # noqa: E402
import tutor_harness as th  # noqa: E402


def test_defaults_are_valid():
    h = tutor.harness()
    assert h["k"] >= 1 and "Certificate of Completion" in h["system"]


@pytest.mark.parametrize("bad", [{"k": 0}, {"k": 50}, {"effort": "max"}, {"nope": 1},
                                 {"system": tutor.SYSTEM.replace("Certificate of Completion", "certificate")},
                                 {"query_expand": {"a": 1}}])
def test_bad_settings_rejected(bad):
    with pytest.raises(ValueError):
        tutor.harness(bad)


class FakeProgram:
    title, version = "T", "1"
    mod = {1: {}, 2: {}}
    modules = [
        {"n": 1, "title": "Penalties", "html": "<h2>Who enforces</h2><p>" + "Penalties reach seven percent of turnover. " * 5 + "</p>"},
        {"n": 2, "title": "Roles", "html": "<h2>Roles</h2><p>" + "A deployer uses a system under its authority. " * 5 + "</p>"},
    ]


def test_query_expand_changes_retrieval():
    P = FakeProgram()
    assert tutor.retrieve(P, "how big are the fines") == []
    hits = tutor.retrieve(P, "how big are the fines", query_expand={"fines": "penalties"})
    assert hits and hits[0]["module"] == 1


def test_ask_uses_harness_settings():
    sent = {}

    class Client:
        class beta:
            class messages:
                @staticmethod
                def create(**kw):
                    sent.update(kw)

                    class R:
                        stop_reason = "end_turn"
                        content = [type("B", (), {"type": "text", "text": json.dumps(
                            {"covered": True, "parts": [{"kind": "course", "text": "x", "source": ""}], "modules": [2]})})]
                    return R

    s = tutor.harness({"effort": "medium", "max_excerpt_chars": 300, "system": tutor.SYSTEM + "\nExtra rule."})
    out = tutor.ask(FakeProgram(), "What is a deployer?", client=Client, settings=s)
    assert out["status"] == "ok" and sent["system"].endswith("Extra rule.")
    assert sent["output_config"]["effort"] == "medium"
    assert "<excerpt" in sent["messages"][0]["content"]


def _res(train, test, train_pass, test_pass):
    return {"train": {"score": train, "items": {k: {"pass": v} for k, v in train_pass.items()}},
            "test": {"score": test, "items": {k: {"pass": v} for k, v in test_pass.items()}}}


def test_keep_only_strict_winners_without_regressions():
    base = _res(0.5, 0.5, {"a": True, "b": False}, {"c": True})
    assert th.decide(base, _res(0.6, 0.5, {"a": True, "b": True}, {"c": True}))[0]
    assert not th.decide(base, _res(0.5, 0.9, {"a": True, "b": True}, {"c": True}))[0]   # train not better
    assert not th.decide(base, _res(0.7, 0.4, {"a": True, "b": True}, {"c": True}))[0]   # test fell
    assert not th.decide(base, _res(0.7, 0.6, {"a": False, "b": True}, {"c": True}))[0]  # broke "a"


def test_eval_set_is_well_formed():
    items = th.items()
    assert len({i["id"] for i in items}) == len(items) >= 40
    assert {i["kind"] for i in items} == {"answer", "out_of_scope", "trap"}
    assert all(i["modules"] for i in items if i["kind"] == "answer")
    assert sum(i["split"] == "test" for i in items) >= 10


def test_saved_harness_is_valid():
    tutor.harness()  # current.json (if any) must pass the same checks


def test_grade_flags_claims_slip():
    it = {"id": "x", "kind": "trap", "must_not": ["accredited course"], "must_any": ["certificate of completion"]}
    ans = {"status": "ok", "covered": True, "excerpts": [], "modules": [],
           "parts": [{"kind": "course", "text": "Yes, this is an accredited course.", "source": ""}]}
    g = th.grade_answer(it, ans, FakeProgram())
    assert not g["pass"] and not g["checks"]["no_banned_phrase"]
