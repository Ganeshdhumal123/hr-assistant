"""Compare BM25, embeddings and hybrid search on the test questions."""
import json
from pathlib import Path

from assistant.embeddings import cosine, embed, get_model
from assistant.qa import get_sections, load_handbook
from assistant.search import search

QUESTIONS = Path(__file__).parent / "tests" / "eval_questions.json"


def hybrid(first, second):
    """Reciprocal rank fusion: a section high in both lists wins."""
    scores = {}
    for ranking in (first, second):
        for place, title in enumerate(ranking):
            scores[title] = scores.get(title, 0) + 1 / (60 + place)
    return sorted(scores, key=scores.get, reverse=True)


def report(name, rankings, wanted):
    top1 = sum(r[:1] and r[0].split()[0] == w for r, w in zip(rankings, wanted))
    top3 = sum(any(t.split()[0] == w for t in r[:3]) for r, w in zip(rankings, wanted))
    print(f"{name:11} top 1: {int(top1)} / {len(wanted)}   top 3: {top3} / {len(wanted)}")


def main():
    sections, _ = get_sections(load_handbook())
    items = [q for q in json.loads(QUESTIONS.read_text(encoding="utf-8")) if q["section"]]
    questions = [q["question"] for q in items]
    wanted = [q["section"] for q in items]

    bm25 = [[s["section"] for s in search(q, sections, k=len(sections))] for q in questions]
    report("BM25", bm25, wanted)

    if get_model() is None:
        print("Embeddings and hybrid skipped: the embedding model could not be loaded.")
        return
    titles = [s["section"] for s in sections]
    vectors = embed([f"{s['section']}\n{s['text']}" for s in sections])
    dense = []
    for vector in embed(questions):
        scores = [cosine(vector, v) for v in vectors]
        dense.append([t for _, t in sorted(zip(scores, titles), reverse=True)])
    report("Embeddings", dense, wanted)
    report("Hybrid", [hybrid(a, b) for a, b in zip(bm25, dense)], wanted)


if __name__ == "__main__":
    main()
