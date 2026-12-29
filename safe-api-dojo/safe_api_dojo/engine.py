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
    choices: tuple[Choice, ...]
    answer: str
    why_fa: str
    why_en: str
    unsafe_code: str
    safer_code: str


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
        if not item.unsafe_code.strip() or not item.safer_code.strip():
            raise ValueError(f"Scenario {item.id} must explain both unsafe and safer patterns")


def score_answers(answered: Iterable[tuple[Scenario, str]]) -> tuple[int, int]:
    pairs = tuple(answered)
    correct = sum(1 for scenario, answer in pairs if answer.strip().upper() == scenario.answer.upper())
    return correct, len(pairs)
