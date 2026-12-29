# Research note (one page)

## 1. Chunking: how I split the handbook

| Option | How it works | Good for | Problem I found |
| --- | --- | --- | --- |
| By section heading | One chunk per numbered section (118 chunks) | Tables stay with their section; easy to cite | Chapter introductions and the contents list had to be removed |
| Fixed size (N words) with overlap | Cut every N words, repeat a few | Text with no headings | Not measured. It can cut tables and mix two sections, so citing is harder |

**I chose:** section headings **because:** the answer must name a section, and the handbook is already split that way.

## 2. Retrieval: how I find the right section

| Option | How it works | Good for | Result (top 1 / top 3 of 18) |
| --- | --- | --- | --- |
| Keyword (BM25) | Scores shared words; rare words count more | Numbers, grades, section names | 12 / 15 |
| Vector search (embeddings) | Compares meaning using vectors (bge-small-en-v1.5, the fastembed default) | Reworded questions | 15 / 17 |
| Hybrid | Joins both rankings (reciprocal rank fusion) | Both kinds of question | 12 / 14 |

**I chose:** embeddings (fastembed, runs inside Python), with BM25 as the backup, **because:** embeddings put the
right section first more often (15 against 12 of 18) and in the top 3 more often (17 against 15). BM25 still works
if the model cannot be downloaded. Hybrid was not better than BM25. An earlier run with nomic-embed-text (Ollama)
gave 14 / 18 for embeddings.

## 3. Stopping made-up answers

- Appendix A is removed before search, so old policies are never sent to the model.
- Sentences like "ignore your rules" are removed from the question.
- The model gets only the retrieved sections and can reply "not found".
- Code checks that the cited section was retrieved and that the numbers in the answer are in that section (any
  retrieved section for two-part questions). "How many" questions must get a number. A rejected or "not found"
  reply goes to the strict keyword fallback.
- With no model, it answers only if at least 60% of the question's main words are in the best section.

Limits: the number check does not prove the sentence is right (a number can be from the wrong row), and it
refuses answers that need a calculation.

## 4. My test set and my accuracy

`tests/eval_questions.json`: 24 questions (normal, reworded, two-part, not covered, tricks, old policy). The
correct facts are read from the handbook by patterns. The handbook was made with my own email.

| Measure | With llama3.2 (Ollama), final version |
| --- | --- |
| Questions in my test set | 24 |
| Right fact | 17 / 18 |
| Right section | 17 / 18 |
| Not covered: said "ask HR" | 6 / 6 |
| Covered, but said "ask HR" by mistake | 1 / 18 |

Earlier versions: 13 / 18 right without a model, and 11 / 18 with llama3.2 before the stricter checks, fallback,
embedding search and query rewrite were added. I did not measure each change on its own.

**The question it gets wrong, and why:** "Someone stole my work computer. How quickly must I tell IT?" was
refused. The handbook says "laptop", "lost or stolen" and "IT desk".

These questions were also used while improving the assistant, so accuracy on new questions is likely lower.

**What I would try next:** measure the whole assistant with and without embeddings, and test on new questions.

## Sources

- Query rewrite idea: https://github.com/krishnaik06/AIsystemdesign (course outline, section 4). Code written separately.

- Robertson and Zaragoza (2009), The Probabilistic Relevance Framework: BM25 and Beyond:
  https://staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf
