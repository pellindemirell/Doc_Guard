import pytest

from src.detectors import email, iban, phone, tckn
from src.detectors.pipeline import detect
from src.models import Box, OcrToken
from src.text_mapping import line_views


@pytest.mark.parametrize("value", ["10000000000", "00000000000", "123", "١٢٣٤٥٦٧٨٩٠١", "a" * 11])
def test_invalid_tckn(value):
    assert not tckn.valid_checksum(value)


def test_generated_checksum_only():
    digits = [1, 3, 7, 4, 8, 2, 6, 5, 9]
    digits.append((sum(digits[::2]) * 7 - sum(digits[1::2])) % 10)
    digits.append(sum(digits) % 10)
    value = "".join(map(str, digits))
    assert tckn.valid_checksum(value)
    assert not tckn.valid_checksum(value[:-1] + str((digits[-1] + 1) % 10))


def test_iban_generated_checksum_only():
    body = "0" * 22
    check = 98 - int(body + "292700") % 97
    assert iban.valid_checksum(f"TR{check:02d}{body}")
    assert not iban.valid_checksum("TR00" + body)
    assert not iban.valid_checksum("DE" + "0" * 24)


@pytest.mark.parametrize("value", ["+90 (555) 010 20 30", "0090 212 123 45 67", "0555 010 20 30", "5550102030", "02121234567"])
def test_phone_formats(value):
    assert phone.PATTERN.fullmatch(value)


@pytest.mark.parametrize("value", ["01.12.2026", "10000000000", "202612011234", "1234567890", "055501020301", "x5550102030", "+44 555 010 20 30"])
def test_phone_negatives(value):
    assert not list(phone.matches(value))


@pytest.mark.parametrize("value", ["a@example.org", "first . last @ example . com", "a+b@example.org"])
def test_email_formats(value):
    assert email.PATTERN.fullmatch(value)


@pytest.mark.parametrize("value", ["a@localhost", "@example.org", "a..b@example.org", "x@-example.org", "x@example.c"])
def test_email_negatives(value):
    assert not email.PATTERN.fullmatch(value)


def test_split_token_mapping_and_deduplication():
    texts = ["IBAN:", "TR00", "0000", "0000", "0000", "0000", "0000", "00"]
    tokens = [OcrToken(text, Box(10 + i*65, 20, 65 + i*65, 45), 2.0, line_id=1, word_index=i) for i, text in enumerate(texts)]
    result = detect(tokens, 1000, 100)
    assert len(result) == 1 and result[0].kind == "iban_tr" and result[0].validation == "needs_review"
    assert result[0].boxes == (Box(72, 17, 523, 48),)
    assert detect(tokens, 1000, 100) == result
    regular, compact = line_views(tokens)[0]
    assert " " not in compact.text and len(compact.text) == len(compact.token_ids)
    assert regular.indices(6, 10) == [1]


def test_split_email_and_partial_token_full_coverage():
    parts = ["(a", "@", "example", ".", "org);"]
    tokens = [OcrToken(t, Box(10+i*50, 20, 45+i*50, 40), 10, line_id=1, word_index=i) for i, t in enumerate(parts)]
    result = detect(tokens, 500, 100)
    assert result[0].kind == "email" and result[0].boxes[0] == Box(7, 17, 248, 43)


def test_no_cross_line_or_block_join():
    tokens = [OcrToken("a@", Box(10, 10, 40, 30), 99, line_id=1),
              OcrToken("example.org", Box(10, 50, 150, 70), 99, line_id=2)]
    assert detect(tokens, 200, 100) == []


def test_ocr_iban_confusion_never_becomes_verified():
    token = OcrToken("TROO" + "0" * 22, Box(10, 10, 250, 40), 60, line_id=1)
    result = detect([token], 300, 100)
    assert len(result) == 1 and result[0].kind == "iban_tr"
    assert result[0].validation == "needs_review"
