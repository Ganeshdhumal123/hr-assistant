"""Split the handbook into one chunk per section."""
import re

HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
SECTION = re.compile(r"(\d+|[A-Z])\.\d+\s")  # "4.2 ..." or "A.1 ..."


def split_sections(text):
    """Return a list of {"section": str, "text": str, "old": bool}."""
    chunks = []
    title, level, lines = None, 0, []
    old_level = None  # heading level of "Appendix A" while we are inside it
    old = False

    def save():
        body = "\n".join(lines).strip()
        # Skip the contents list and chapter introductions
        if title and body and SECTION.match(title):
            chunks.append({"section": title, "text": body, "old": old})

    for line in text.splitlines():
        match = HEADING.match(line)
        if not match:
            lines.append(line)  # normal text and table rows
            continue

        new_level = len(match.group(1))
        new_title = match.group(2).strip()
        numbered = re.match(r"(\d+|[A-Z])\.\d+|\d+\.|Appendix\b", new_title)

        # A smaller, unnumbered heading belongs to the current section
        if title and not numbered and new_level > level:
            lines.append(line)
            continue

        save()
        title, level, lines = new_title, new_level, []

        if re.match(r"Appendix A\b", new_title, re.IGNORECASE):
            old_level = new_level
        elif old_level is not None and new_level <= old_level:
            old_level = None
        # "A.1" style headings are also part of Appendix A
        old = old_level is not None or bool(re.match(r"A\.\d", new_title))

    save()
    return chunks
