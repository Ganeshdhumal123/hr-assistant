# HR Policy Assistant

This is my Level 4 project for the AZ4C Campus Challenge.

The assistant answers employee questions **only from the HR handbook** and shows the section it used.
If the handbook does not cover a question, it says **"Please ask HR"**, because a wrong answer is worse
than no answer.

## How to run (Windows PowerShell)

I used Python 3.13. The embedding library does not install on Python 3.15.

```powershell
git clone https://github.com/Ganeshdhumal123/hr-assistant.git
cd hr-assistant
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python data/generate.py --me your.email@example.com
.venv\Scripts\python -m pytest
.venv\Scripts\python app.py
```

Then open http://127.0.0.1:8000.

For the model, I used Ollama (`ollama pull llama3.2`). Without a model, the assistant uses a simple keyword
fallback, and it gets fewer answers right. The first run needs internet to download the embedding model.

To check the accuracy and compare search methods:

```powershell
.venv\Scripts\python evaluate.py
.venv\Scripts\python compare_search.py
```

## How it works

1. `chunking.py` splits the handbook into numbered sections. Old policies in Appendix A are not searched.
2. `embeddings.py` finds the sections closest in meaning. `search.py` (BM25) is the backup.
3. `qa.py` asks the model to answer from those sections only, then checks the section and the numbers.
4. If that fails, it rewrites the question and tries once more.
5. `fallback.py` tries a strict keyword answer. If it is not sure, the reply is "Please ask HR".

The web page also lets you upload a text PDF and ask questions about it. This is an extra feature.

## My results

On 24 test questions with llama3.2: 17 of 18 covered questions were right, and all 6 uncovered questions
were refused. These questions were also used to improve the assistant, so new questions may score lower.
The comparison of search methods is in `RESEARCH.md`.

## What was hard

- Questions worded differently from the handbook, for example "present" for a gift.
- The model once gave a wrong number of work-from-home days, so the number check had to be stricter.
- Setup on my laptop: Python versions, virtual environments and Ollama.

## Limits and next steps

- Answers are slow on my laptop, sometimes about 2 minutes. I would try to reduce the model calls.
- Questions that need a calculation are not handled well.
- Scanned PDFs do not work, and tables in PDFs become plain text.
- I would add more test questions that were not used during development.

## How I used AI

I used Claude (an AI assistant). It wrote the code, the tests, the 24 test questions, and the drafts of this
README and `RESEARCH.md`. I set up and ran the project on my laptop, ran the comparisons, reported the
errors and results, and pushed it to GitHub.

The handbook idea for query rewriting came from the outline of https://github.com/krishnaik06/AIsystemdesign.
