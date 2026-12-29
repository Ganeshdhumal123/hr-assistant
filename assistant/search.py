"""Find the best sections for a question with BM25 keyword search."""
import math
import re
from collections import Counter

# Common words that do not help to find a section
STOP_WORDS = set(
    "a an and are as at be by can do does for from get has have how i if in is it "
    "many me much my of on or the to was what when where which who will with you your".split()
)


def tokenize(text):
    """'How many leaves?' -> ['leave']"""
    text = re.sub(r"(?<=\d),(?=\d)", "", text.lower())  # 1,500 -> 1500
    words = []
    for word in re.findall(r"[a-z0-9]+", text):
        if word in STOP_WORDS:
            continue
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]  # leaves -> leave
        words.append(word)
    return words


def search(question, sections, k=3):
    """Return up to k current sections, best first. Old ones are never returned."""
    current = [s for s in sections if not s["old"]]
    if not current:
        return []
    # The title is counted twice, because it says what the section is about
    docs = [Counter(tokenize(f"{s['section']} {s['section']} {s['text']}")) for s in current]
    average = sum(sum(d.values()) for d in docs) / len(docs)
    in_docs = Counter(word for d in docs for word in d)  # sections that have each word

    scored = []
    for section, doc in zip(current, docs):
        length = sum(doc.values())
        score = 0.0
        for word in set(tokenize(question)):
            count = doc[word]
            if count:
                # a rare word is worth more than a common word
                rarity = math.log(1 + (len(docs) - in_docs[word] + 0.5) / (in_docs[word] + 0.5))
                # 1.5 and 0.75 are the usual BM25 settings
                score += rarity * count * 2.5 / (count + 1.5 * (0.25 + 0.75 * length / average))
        if score > 0:
            scored.append((score, section))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [section for score, section in scored[:k]]
