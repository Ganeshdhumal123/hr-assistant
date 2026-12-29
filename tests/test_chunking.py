from assistant.chunking import split_sections

# Made-up text, only to test the splitter
SAMPLE = """# Handbook

## Contents
- 4. Leave

## 4. Leave
Chapter introduction.

### 4.2 Earned leave
You get some leave.

| Grade | Days |
| --- | --- |
| L1 | 10 |

#### Example
A worked example.

### 4.3 Sick leave
Sick leave text.

## Appendix A: Old policies

### A.1 Old leave rule
Old text.

## Appendix B: Forms
Form text.
"""


def by_title():
    return {c["section"]: c for c in split_sections(SAMPLE)}


def test_table_and_example_stay_with_section():
    text = by_title()["4.2 Earned leave"]["text"]
    assert "| L1 | 10 |" in text
    assert "A worked example." in text


def test_only_appendix_a_is_old():
    old = {title for title, c in by_title().items() if c["old"]}
    assert old == {"A.1 Old leave rule"}


def test_only_numbered_sections_are_kept():
    assert list(by_title()) == ["4.2 Earned leave", "4.3 Sick leave", "A.1 Old leave rule"]
