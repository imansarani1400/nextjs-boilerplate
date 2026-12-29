from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from .engine import Scenario, find_scenario, score_answers
from .scenarios import SCENARIOS


def _text(lang: str, fa: str, en: str) -> str:
    return fa if lang == "fa" else en


def _play(scenario: Scenario, lang: str, input_fn=input, output_fn=print) -> str:
    output_fn("\n" + "═" * 64)
    output_fn(_text(lang, scenario.title_fa, scenario.title_en))
    output_fn(_text(lang, scenario.prompt_fa, scenario.prompt_en))
    for choice in scenario.choices:
        output_fn(f"  {choice.key}) {_text(lang, choice.fa, choice.en)}")

    valid = {choice.key.upper() for choice in scenario.choices}
    while True:
        answer = input_fn(_text(lang, "پاسخ (A/B/C/D): ", "Your answer (A/B/C/D): ")).strip().upper()
        if answer in valid:
            break
        output_fn(_text(lang, "گزینه معتبر نیست؛ یکی از حروف فهرست را وارد کن.", "Invalid choice; enter one of the listed letters."))

    correct = answer == scenario.answer.upper()
    output_fn(_text(lang, "درست!" if correct else f"نه؛ پاسخ درست {scenario.answer} است.", "Correct!" if correct else f"Not quite; the answer is {scenario.answer}."))
    output_fn(_text(lang, scenario.why_fa, scenario.why_en))
    output_fn(_text(lang, "الگوی ناامن (فقط متن آموزشی؛ اجرا نمی‌شود):", "Unsafe pattern (illustrative text only; never executed):"))
    output_fn(scenario.unsafe_code)
    output_fn(_text(lang, "الگوی ایمن‌تر:", "Safer pattern:"))
    output_fn(scenario.safer_code)
    return answer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="safe-api-dojo",
        description="Offline API security lessons with fictional examples; no network targets are supported.",
    )
    parser.add_argument("--lang", choices=("fa", "en"), default="fa", help="Interface language")
    parser.add_argument("--list", action="store_true", help="List challenge IDs and titles")
    parser.add_argument("--challenge", metavar="ID", help="Play one challenge by ID")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    lang = args.lang

    if args.list:
        for item in SCENARIOS:
            output = item.title_fa if lang == "fa" else item.title_en
            print(f"{item.id:18} {output}")
        return 0

    if args.challenge:
        try:
            selected = (find_scenario(SCENARIOS, args.challenge),)
        except KeyError:
            print(_text(lang, f"شناسهٔ ناشناخته: {args.challenge}", f"Unknown challenge ID: {args.challenge}"), file=sys.stderr)
            print(_text(lang, "از --list برای دیدن شناسه‌ها استفاده کن.", "Use --list to see available IDs."), file=sys.stderr)
            return 2
    else:
        selected = SCENARIOS

    print(_text(lang, "SAFE API DOJO — تمرین آفلاین؛ هیچ هدف واقعی بررسی نمی‌شود.", "SAFE API DOJO — offline practice; no real targets are tested."))
    answers: list[tuple[Scenario, str]] = []
    for scenario in selected:
        answers.append((scenario, _play(scenario, lang)))

    correct, total = score_answers(answers)
    print("\n" + "═" * 64)
    print(_text(lang, f"امتیاز: {correct}/{total}", f"Score: {correct}/{total}"))
    print(_text(lang, "تمرین تمام شد. قطعه‌کدها نمایشی‌اند و اجرا نشده‌اند.", "Practice complete. Code snippets were illustrative and were not executed."))
    return 0
