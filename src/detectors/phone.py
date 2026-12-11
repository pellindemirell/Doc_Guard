import re

SEP = r"[ \t().-]*"
PATTERN = re.compile(
    rf"(?<![A-Za-z0-9+])(?:(?:\+90|0090){SEP}|0{SEP})?"
    rf"[2-5][0-9]{{2}}{SEP}[0-9]{{3}}{SEP}[0-9]{{2}}{SEP}[0-9]{{2}}"
    rf"(?![ \t().-]*[0-9]|[A-Za-z0-9])"
)


def matches(text: str):
    for match in PATTERN.finditer(text):
        # A bare local pattern must not consume the tail of a foreign international number.
        if re.search(r"(?:\+|00)[0-9]{1,3}[ \t().-]*$", text[:match.start()]):
            continue
        yield match
