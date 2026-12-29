from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from .engine import Attempt, Scenario, find_scenario, score_session
from .scenarios import SCENARIOS


def _text(lang: str, fa: str, en: str) -> str:
    return fa if lang == "fa" else en


def _play(scenario: Scenario, lang: str, input_fn=input, output_fn=print) -> Attempt:
    output_fn("\n" + "═" * 72)
    output_fn(_text(lang, scenario.title_fa, scenario.title_en))
    output_fn(_text(lang, scenario.case_fa, scenario.case_en))
    output_fn(_text(lang, "درخواست ساختگی:", "Fictional request:"))
    output_fn(scenario.sample_request)
    output_fn(_text(lang, "پاسخ ساختگی:", "Fictional response:"))
    output_fn(scenario.sample_response)
    output_fn("\n" + _text(lang, scenario.prompt_fa, scenario.prompt_en))
    for choice in scenario.choices:
        output_fn(f"  {choice.key}) {_text(lang, choice.fa, choice.en)}")

    valid = {choice.key.upper() for choice in scenario.choices}
    hints = scenario.hints_fa if lang == "fa" else scenario.hints_en
    hints_used = 0
    while True:
        answer = input_fn(_text(lang, "پاسخ A/B/C/D یا H برای راهنما: ", "Answer A/B/C/D or H for a hint: ")).strip().upper()
        if answer in valid:
            break
        if answer in {"H", "?"}:
            if hints_used < len(hints):
                output_fn(_text(lang, f"راهنما {hints_used + 1}/{len(hints)}: {hints[hints_used]}", f"Hint {hints_used + 1}/{len(hints)}: {hints[hints_used]}"))
                hints_used += 1
            else:
                output_fn(_text(lang, "همهٔ راهنماها استفاده شده‌اند؛ حالا گزینه را انتخاب کن.", "All hints used; choose an option."))
            continue
        output_fn(_text(lang, "ورودی معتبر نیست؛ یک گزینه یا H را وارد کن.", "Invalid input; enter a choice or H."))

    correct = answer == scenario.answer.upper()
    output_fn(_text(lang, "درست!" if correct else f"نه؛ پاسخ درست {scenario.answer} است.", "Correct!" if correct else f"Not quite; the answer is {scenario.answer}."))
    output_fn(_text(lang, scenario.why_fa, scenario.why_en))
    output_fn(_text(lang, "الگوی ناامن (فقط متن آموزشی؛ اجرا نمی‌شود):", "Unsafe pattern (illustrative text only; never executed):"))
    output_fn(scenario.unsafe_code)
    output_fn(_text(lang, "الگوی ایمن‌تر:", "Safer pattern:"))
    output_fn(scenario.safer_code)
    return Attempt(scenario=scenario, answer=answer, hints_used=hints_used)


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
            title = item.title_fa if lang == "fa" else item.title_en
            print(f"{item.id:18} {title}")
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

    print(_text(lang, "SAFE API DOJO — پرونده‌های ساختگی؛ هیچ هدف واقعی بررسی نمی‌شود.", "SAFE API DOJO — fictional case files; no real targets are tested."))
    attempts = [_play(scenario, lang) for scenario in selected]
    correct, total, points, possible = score_session(attempts)
    print("\n" + "═" * 72)
    print(_text(lang, f"پاسخ‌های درست: {correct}/{total}", f"Correct answers: {correct}/{total}"))
    print(_text(lang, f"امتیاز: {points}/{possible}", f"Points: {points}/{possible}"))
    print(_text(lang, "راهنماها امتیاز را کم می‌کنند؛ تمرین آفلاین بود و قطعه‌کدها اجرا نشدند.", "Hints reduce points. This was offline practice; code snippets were not executed."))
    return 0
