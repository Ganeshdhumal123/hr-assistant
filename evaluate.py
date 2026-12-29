"""Run answer() on tests/eval_questions.json and print the accuracy.

The correct facts are read from your handbook with a pattern, so no numbers are typed in here.
"""
import json
import re
from pathlib import Path

from assistant import answer
from assistant.chunking import split_sections
from assistant.llm import chat
from assistant.qa import load_handbook

QUESTIONS = Path(__file__).parent / "tests" / "eval_questions.json"


def simple(text):
    return re.sub(r"(?<=\d),(?=\d)", "", text.lower())


def main():
    try:
        chat([{"role": "user", "content": "Say OK"}], max_tokens=5)
        print("Mode: with model")
    except RuntimeError:
        print("Mode: NO MODEL (fallback only)")

    texts = {s["section"].split()[0]: s["text"] for s in split_sections(load_handbook())}
    items = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    fact_ok = section_ok = refused_ok = wrong_refusal = covered = 0

    for item in items:
        got = answer(item["question"])
        number = got["section"].split()[0] if got["section"] else None
        if item["section"] is None:
            ok = number is None
            refused_ok += ok
        else:
            covered += 1
            facts = [re.search(p, texts[s])[1] for s, p in item["facts"]]
            has_facts = number is not None and all(
                re.search(rf"(?<![\d.]){re.escape(simple(f))}(?!\d)", simple(got["answer"])) for f in facts)
            right = number == item["section"]
            fact_ok += has_facts if facts else right
            section_ok += right
            wrong_refusal += number is None
            ok = right and has_facts if facts else right
        if not ok:
            print(f"WRONG [{item['type']}] {item['question']}")
            print(f"      want {item['section']}, got {number}: {got['answer'][:150]}")

    missing = len(items) - covered
    print(f"\nQuestions: {len(items)}")
    print(f"Right fact: {fact_ok} / {covered}")
    print(f"Right section: {section_ok} / {covered}")
    print(f"Not covered, said ask HR: {refused_ok} / {missing}")
    print(f"Covered, but said ask HR by mistake: {wrong_refusal} / {covered}")


if __name__ == "__main__":
    main()
