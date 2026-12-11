from scripts.evaluate import percentile, ratios, score
from src.models import Box, Detection


def test_matching_is_one_to_one_and_geometry_is_union():
    expected = [{"kind":"email","boxes":[Box(0,0,10,10).to_dict()]}]
    detections = [Detection(str(i),"email",(Box(0,0,10,10),)) for i in range(2)]
    counts, geometry = score(expected,detections)
    assert counts["email"] == dict(tp=1,fp=1,fn=0)
    assert geometry == dict(expected_pixels=100,covered_pixels=100,redacted_pixels=100,excess_pixels=0)


def test_wrong_kind_is_false_positive_and_false_negative():
    expected = [{"kind":"email","boxes":[Box(0,0,10,10).to_dict()]}]
    counts, geometry = score(expected,[Detection("a","tckn",(Box(0,0,10,10),))])
    assert counts["email"]["fn"] == counts["tckn"]["fp"] == 1
    assert geometry["covered_pixels"] == 100


def test_zero_denominators_are_na_and_percentile_is_interpolated():
    assert ratios(dict(tp=0,fp=0,fn=0))["precision"] is None
    assert percentile([1,3],.5) == 2
