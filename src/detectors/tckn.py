import re

PATTERN = re.compile(r"(?<![A-Za-z0-9])[1-9](?:[ \t]*[0-9]){10}(?![ \t]*[0-9])")


def valid_checksum(value: str) -> bool:
    if not re.fullmatch(r"[1-9][0-9]{10}", value):
        return False
    digits = [int(char) for char in value]
    return ((sum(digits[:9:2]) * 7 - sum(digits[1:8:2])) % 10 == digits[9]
            and sum(digits[:10]) % 10 == digits[10])
