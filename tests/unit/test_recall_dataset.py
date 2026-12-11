from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from scripts.benchmark_recall import verify_data
from src.models import Box


def test_locked_independent_families_and_geometry():
    samples=verify_data()
    assert Counter(s["split"] for s in samples)=={"development":36,"evaluation":108}
    for split in ("development","evaluation"):
        groups=Counter(s["group"] for s in samples if s["split"]==split)
        assert len(groups)==9 and len(set(groups.values()))==1
    for sample in samples:
        for truth in sample["expected"]:
            for box in truth["boxes"]:
                Box(**box).validate(sample["width"],sample["height"])
        if sample["group"]=="negative": assert not sample["expected"]


# UI/session amendments and exact substitutions for the DocGuard rename.
# The three brand-neutral digests were derived from the pre-registered source
# after verifying its original hashes. None means the original hash applies.
NON_ALGORITHM_FILES={"app.py","src/workflow.py","src/ui/editor.py","src/ui/styles.py"}
BRAND_REWRITES = {
    "scripts/benchmark_recall.py": (
        b'"""DocGuard recall benchmark: family-locked development and one-shot evaluation."""',
        b'"""Family-locked development ablations and one-shot independent comparison."""',
        None,
    ),
    "scripts/evaluate.py": (
        '# DocGuard — Gerçek OCR değerlendirmesi'.encode('utf-8'),
        '# Gerçek OCR değerlendirmesi'.encode('utf-8'),
        None,
    ),
    "src/__init__.py": (
        b'"""DocGuard image redaction studio."""',
        b'"""Image redaction studio."""',
        'e06ceb472565352bf1ee93c5ec64c531da6472796c95f8b135a8afba6ae1df81',
    ),
    "src/config.py": (
        b'"DOCGUARD_MODE"',
        b'"APPLICATION_MODE"',
        'c87fbf9674dc8e4d7d8ae897fbd583993c5034aed891b97e5f6fdcb3a3d8afc5',
    ),
    "src/runtime.py": (
        b'"DOCGUARD_TESSERACT_CMD"',
        b'"APPLICATION_TESSERACT_CMD"',
        'c950ff4d61edd86ec060f58d9a031f3898af8d2916b52f9baf7510ef43282ce5',
    ),
}


def test_frozen_benchmark_is_bound_to_current_algorithm_and_dependencies():
    root=Path(__file__).resolve().parents[2]
    freeze=json.loads((root/'data/recall-v1/candidate-freeze.json').read_text())
    amendments={a["file"]:a for a in json.loads((root/'data/recall-v1/post-freeze-amendments.json').read_text())["amendments"]}
    assert set(amendments) <= (NON_ALGORITHM_FILES | BRAND_REWRITES.keys()) & freeze['source_hashes'].keys()
    assert BRAND_REWRITES.keys() <= amendments.keys()
    for relative,digest in freeze['source_hashes'].items():
        source = (root/relative).read_bytes().replace(b'\r\n',b'\n')
        current = sha256(source).hexdigest()
        if relative in amendments:
            amendment=amendments[relative]
            assert amendment["frozen_sha256"]==digest and amendment["sha256"]==current,relative
            assert amendment["detection_output_affected"] is False and amendment["reason"],relative
        else:
            assert current==digest,relative
        if relative in BRAND_REWRITES:
            branded, neutral, neutral_digest = BRAND_REWRITES[relative]
            assert source.count(branded) == 1, relative
            normalized = source.replace(branded, neutral, 1)
            assert sha256(normalized).hexdigest() == (neutral_digest or digest), relative
