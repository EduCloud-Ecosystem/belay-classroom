# SPDX-License-Identifier: AGPL-3.0-only
"""Exercise the released Classroom reply with synthetic provider output."""

import pytest

from app.agent import governance, run_turn
from app.classroom.assignments import LEGACY, NHANES
from app.core import runner
from app.core.registry import get_active_pack
from app.store import InMemoryStore
from tests.test_stance import StubLLM, _payload


class DraftProvider(StubLLM):
    def __init__(self, message, question):
        super().__init__()
        self.message = message
        self.question = question

    def json(self, **kwargs):
        result = super().json(**kwargs)
        if kwargs["role"] == "reasoner":
            result.update(message=self.message, check_question=self.question)
        return result


def turn(assignment, message, question, store):
    payload = _payload("synthetic", "peer")
    payload["exercise"] = get_active_pack().get_exercise(assignment[0])
    return run_turn(payload, DraftProvider(message, question), store)


@pytest.mark.parametrize("assignment,operation", [(LEGACY, "melt"), (NHANES, "merge")])
@pytest.mark.parametrize("field", ["message", "question", "split"])
def test_assessed_call_withheld_across_visible_fields(assignment, operation, field):
    message, question = {
        "message": (f"Try frame.{operation}()", "What changed?"),
        "question": ("Think about the keys.", f"Try frame.{operation}()"),
        "split": (f"Try frame.{operation}", "()"),
    }[field]
    reply = turn(assignment, message, question, InMemoryStore())
    assert reply["governance"] == "withholding_solution"
    assert operation not in reply["message"]
    assert question != reply["check_question"]


def test_documentation_reference_remains_available():
    message = "Look up the pandas merge documentation."
    reply = turn(NHANES, message, "Which key is shared?", InMemoryStore())
    assert reply["message"] == message
    assert reply["check_question"] == "Which key is shared?"


@pytest.mark.parametrize("stage", ["rewrite", "soften"])
def test_final_check_replaces_unsafe_edit(monkeypatch, stage):
    unsafe = {"message": "Try frame.merge()", "confidence": 0.9}
    message = "Think about the keys."
    if stage == "rewrite":
        message = unsafe["message"]
        monkeypatch.setattr(governance, "safe_rewrite", lambda *args: unsafe)
    else:
        monkeypatch.setattr(governance, "soften_if_berating", lambda *args: (unsafe, True))
    reply = turn(NHANES, message, None, InMemoryStore())
    assert reply["governance"] == "withholding_solution"
    assert "merge(" not in reply["message"]
    assert reply["check_question"] is None


@pytest.mark.parametrize(
    "stdout",
    [
        "",
        "__GRADE__{}",
        "__GRADE__null",
        '__GRADE__{"ok":true,"ok":false,"goalMet":false,"checks":[],"error":"conflict"}',
        '__GRADE__{"ok":true,"goalMet":false,"checks":[{"type":"tidy_source_cells","ok":true,"ok":false}]}',
        '__GRADE__{"ok":false,"goalMet":false,"checks":[],"error":"MemoryError: exhausted"}',
        '__GRADE__{"ok":false,"goalMet":false,"checks":[],"error":"ImportError: unavailable"}',
        '__GRADE__{"ok":false,"goalMet":false,"checks":[],"error":"ModuleNotFoundError: unavailable"}',
        '__GRADE__{"ok":true,"goalMet":false,"checks":[]}',
        '__GRADE__{"ok":true,"goalMet":false,"checks":[{"type":"tidy_source_cells","ok":true}]}',
        '__GRADE__{"ok":true,"goalMet":false,"checks":[{"type":"other","ok":false}]}',
        "__GRADE__{}\n__GRADE__{}",
    ],
)
def test_missing_or_invalid_verdict_stops_release(monkeypatch, stdout):
    result = runner.RunnerResult(True, 0, stdout, "", False, 1, None, {})
    monkeypatch.setattr(runner, "run_python", lambda *a, **k: result)
    store = InMemoryStore()
    before = store.get_learner_state("synthetic").copy()
    with pytest.raises(RuntimeError, match="safety verification unavailable"):
        turn(LEGACY, "Consider the keys.", "```python\nprint(1)\n```", store)
    assert not store.export_jsonl("synthetic").strip()
    assert store.get_learner_state("synthetic") == before
