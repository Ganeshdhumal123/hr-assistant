"""Show the top 3 sections:  python try_search.py "your question" """
import sys

from assistant.chunking import split_sections
from assistant.qa import load_handbook
from assistant.search import search

sections = split_sections(load_handbook())
print(len(sections), "sections,", sum(s["old"] for s in sections), "old")
for found in search(" ".join(sys.argv[1:]), sections):
    print(found["section"])
