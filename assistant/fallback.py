"""Used when the model cannot be called: copy the best lines from the best section."""
import re

from .search import search, tokenize

ASK_HR = "The handbook does not cover this. Please ask HR."

# Words that say little about the topic
FILLER = set("am we our there any about company employee office year day long tell please "
             "need allowed take give still like".split())


def lines_of(text):
    """Split a section into sentences. A table row becomes 'Grade: G2, Hotel limit: ...'."""
    units, header = [], None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if header is None:
                header = cells
            elif not set(line) <= set("|-: "):
                units.append(", ".join(f"{h}: {c}" for h, c in zip(header, cells)))
            continue
        header = None
        # Worked examples are skipped: their numbers are not the rule
        if line and not line.startswith("Example:"):
            units += re.split(r"(?<=[.!?])\s+", line)
    return units


def answer_part(part, sections):
    """Return (answer, section title), or None when we are not sure."""
    words = set(tokenize(part)) - FILLER
    found = search(part, sections, k=1)
    if not words or not found:
        return None
    section = found[0]
    # Sure only if most of the question's words are in the section
    known = words & set(tokenize(section["section"] + " " + section["text"]))
    if len(known) / len(words) < 0.6:
        return None

    units = lines_of(section["text"])
    wants_number = re.search(r"\bhow (many|much|long)\b|\bwhat is\b", part, re.IGNORECASE)

    def score(i):
        shared = len(words & set(tokenize(units[i])))
        return shared + (0.5 if wants_number and re.search(r"\d", units[i]) else 0)

    best = sorted(sorted(range(len(units)), key=score, reverse=True)[:2])
    return " ".join(units[i] for i in best), section["section"]


def answer_without_model(parts, sections):
    results = [answer_part(part, sections) for part in parts]
    good = [r for r in results if r]
    if not good:
        return {"answer": ASK_HR, "section": None}
    text = " ".join(dict.fromkeys(r[0] for r in good))
    limit = 799
    if len(good) < len(results):
        note = " For the other part, please ask HR."
        text = text[: limit - len(note)] + note
    return {"answer": text[:limit], "section": good[0][1]}
