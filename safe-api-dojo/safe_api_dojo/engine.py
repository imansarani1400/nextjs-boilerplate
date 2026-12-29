from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Choice:
    key: str
    fa: str
    en: str


@dataclass(frozen=True)
class Scenario:
    id: str
    title_fa: str
    title_en: str
    prompt_fa: str
    prompt_en: str
    case_fa: str
    case_en: str
    sample_request: str
    sample_response: str
    choices: tuple[Choice, ...]
    answer: str
    why_fa: str
    why_en: str
    hints_fa: tuple[str, ...]
    hints_en: tuple[str, ...]
    unsafe_code: str
    safer_code: str


@dataclass(frozen=True)
class Attempt:
    scenario: Scenario
    answer: str
    hints_used: int = 0


def find_scenario(scenarios: Iterable[Scenario], scenario_id: str) -> Scenario:
    for scenario in scenarios:
        if scenario.id == scenario_id:
            return scenario
    raise KeyError(f"Unknown scenario: {scenario_id}")


def validate_catalog(scenarios: Iterable[Scenario]) -> None:
    items = tuple(scenarios)
    ids = [item.id for item in items]
    if not items:
        raise ValueError("Scenario catalog cannot be empty")
    if len(ids) != len(set(ids)):
        raise ValueError("Scenario IDs must be unique")
    for item in items:
        keys = [choice.key.upper() for choice in item.choices]
        if len(keys) < 2 or len(keys) != len(set(keys)):
            raise ValueError(f"Scenario {item.id} must have at least two unique choices")
        if item.answer.upper() not in keys:
            raise ValueError(f"Scenario {item.id} answer must match a choice")
        if len(item.hints_fa) != 3 or len(item.hints_en) != 3:
            raise ValueError(f"Scenario {item.id} must provide exactly three hints per language")
        required_text = (
            item.case_fa,
            item.case_en,
            item.sample_request,
            item.sample_response,
            item.unsafe_code,
            item.safer_code,
        )
        if any(not value.strip() for value in required_text):
            raise ValueError(f"Scenario {item.id} is missing case-file evidence or code examples")


def score_answers(answered: Iterable[tuple[Scenario, str]]) -> tuple[int, int]:
    """Backward-compatible count of correct answers and total questions."""
    pairs = tuple(answered)
    correct = sum(1 for scenario, answer in pairs if answer.strip().upper() == scenario.answer.upper())
    return correct, len(pairs)


def score_session(attempts: Iterable[Attempt]) -> tuple[int, int, int, int]:
    """Return correct, total, earned points, and possible points (100 per challenge)."""
    items = tuple(attempts)
    for attempt in items:
        if not 0 <= attempt.hints_used <= len(attempt.scenario.hints_en):
            raise ValueError(f"Invalid hint count for scenario {attempt.scenario.id}")
    correct = sum(
        1 for attempt in items
        if attempt.answer.strip().upper() == attempt.scenario.answer.upper()
    )
    points = sum(
        max(0, 100 - 15 * attempt.hints_used)
        for attempt in items
        if attempt.answer.strip().upper() == attempt.scenario.answer.upper()
    )
    return correct, len(items), points, len(items) * 100
