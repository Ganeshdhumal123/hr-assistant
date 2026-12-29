from assistant.search import search

# Made-up sections, only to test the search
SECTIONS = [
    {"section": "4.2 Earned leave", "text": "You get some days of earned leave.", "old": False},
    {"section": "7.4 Mobile phone allowance", "text": "A monthly amount for your phone.", "old": False},
    {"section": "A.2 Earned leave 2022", "text": "Old earned leave rule.", "old": True},
]


def test_best_section_comes_first():
    assert search("How much earned leave do I get?", SECTIONS)[0]["section"] == "4.2 Earned leave"


def test_old_sections_are_never_returned():
    assert all(not s["old"] for s in search("old earned leave 2022", SECTIONS))


def test_no_matching_words_gives_nothing():
    assert search("gym membership", SECTIONS) == []
