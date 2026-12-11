# DocGuard — independent recall benchmark

Synthetic-only results; not a real-document performance or safety guarantee.

Dataset: development; same-kind union IoU >= 0.5, unchanged one-to-one scoring.
Commit: `15eff97020bedc526846857c4d91146a8babaac7`. Manifest: `0903b745e2ae7fe5000e4c7af7442380e106356be6b038909ac9a98091e08db2`.

Environment: {"python": "3.13.14", "os": "Windows-11-10.0.26300-SP0", "cpu": "Intel Core i7-13700H", "logical_cpus": 20, "ram_gib": 31.7, "tesseract": {"version": "5.5.3.20260724", "languages": ["eng", "tur"]}, "OMP_THREAD_LIMIT": "1", "memory_method": "10ms sampled process-tree RSS"}

| Pipeline | Documents | TP | FP | FN | Precision | Recall | F1 | Pixel coverage | Excess fraction | P50 s | P95 s | Sampled peak tree RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 36 | 95 | 3 | 33 | 96.94% | 74.22% | 84.07% | 69.11% | 22.10% | 0.354 | 0.584 | 150.4 |
| selected | 36 | 128 | 0 | 0 | 100.00% | 100.00% | 100.00% | 99.28% | 22.06% | 1.283 | 2.268 | 161.5 |

## baseline by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 28 | 0 | 4 | 100.00% | 87.50% | 93.33% |
| iban_tr | 19 | 3 | 13 | 86.36% | 59.38% | 70.37% |
| phone_tr | 28 | 0 | 4 | 100.00% | 87.50% | 93.33% |
| email | 20 | 0 | 12 | 100.00% | 62.50% | 76.92% |

## baseline by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 1.031 |
| rotated | 4 | 0 | 0 | 16 | N/A | 0.00% | 0.00% | 0.584 |
| skewed | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.383 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.360 |
| low_resolution | 4 | 14 | 1 | 2 | 93.33% | 87.50% | 90.32% | 0.318 |
| low_contrast | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.387 |
| jpeg | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.451 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.369 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.338 |

## selected by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| iban_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |

## selected by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.342 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 2.694 |
| skewed | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.651 |
| blurred | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.450 |
| low_resolution | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.516 |
| low_contrast | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.319 |
| jpeg | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.279 |
| multiline | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.241 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 1.338 |

## Limitations

A single generated font family and limited document families do not establish generalization to real documents. Development and evaluation families were separated and locked before tuning. The final set is used once after candidate freeze; no post-test retuning. All false positives/negatives are reported, including negative documents.

Latency includes runtime validation and all chosen OCR passes; excludes file decode/UI/export and Python startup. Both pipelines share the documented reference environment and OMP_THREAD_LIMIT=1. RSS is Python+Tesseract process-tree memory sampled every10ms; spikes between samples may be missed. These measurements do not promise Cloud latency.

Coverage is expected-pixel intersection / expected union; excess fraction is excess / predicted union. Every box still requires human review. Targets are recall95% (ideal98%), precision/F195%, coverage98%, P95<=3s; failures are not relabeled as success.
