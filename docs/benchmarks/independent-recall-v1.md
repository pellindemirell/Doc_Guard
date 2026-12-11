# DocGuard — independent recall benchmark

Synthetic-only results; not a real-document performance or safety guarantee.

Dataset: evaluation; same-kind union IoU >= 0.5, unchanged one-to-one scoring.
Commit: `b53db506893496f9e62ca51735cedc1366e4bf0b`. Manifest: `0903b745e2ae7fe5000e4c7af7442380e106356be6b038909ac9a98091e08db2`.

Environment: {"python": "3.13.14", "os": "Windows-11-10.0.26300-SP0", "cpu": "Intel Core i7-13700H", "logical_cpus": 20, "ram_gib": 31.7, "tesseract": {"version": "5.5.3.20260724", "languages": ["eng", "tur"]}, "OMP_THREAD_LIMIT": "1", "memory_method": "10ms sampled process-tree RSS"}

| Pipeline | Documents | TP | FP | FN | Precision | Recall | F1 | Pixel coverage | Excess fraction | P50 s | P95 s | Sampled peak tree RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 108 | 302 | 4 | 82 | 98.69% | 78.65% | 87.54% | 76.08% | 18.59% | 0.387 | 0.572 | 158.4 |
| selected | 108 | 384 | 0 | 0 | 100.00% | 100.00% | 100.00% | 99.90% | 21.04% | 1.415 | 2.920 | 173.3 |

## baseline by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 84 | 0 | 12 | 100.00% | 87.50% | 93.33% |
| iban_tr | 71 | 1 | 25 | 98.61% | 73.96% | 84.52% |
| phone_tr | 83 | 1 | 13 | 98.81% | 86.46% | 92.22% |
| email | 64 | 2 | 32 | 96.97% | 66.67% | 79.01% |

## baseline by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 12 | 47 | 0 | 1 | 100.00% | 97.92% | 98.95% | 0.427 |
| rotated | 12 | 0 | 0 | 48 | N/A | 0.00% | 0.00% | 0.663 |
| skewed | 12 | 47 | 1 | 1 | 97.92% | 97.92% | 97.92% | 0.410 |
| blurred | 12 | 45 | 2 | 3 | 95.74% | 93.75% | 94.74% | 0.458 |
| low_resolution | 12 | 47 | 1 | 1 | 97.92% | 97.92% | 97.92% | 0.310 |
| low_contrast | 12 | 45 | 0 | 3 | 100.00% | 93.75% | 96.77% | 0.451 |
| jpeg | 12 | 47 | 0 | 1 | 100.00% | 97.92% | 98.95% | 0.439 |
| multiline | 12 | 24 | 0 | 24 | 100.00% | 50.00% | 66.67% | 0.442 |
| negative | 12 | 0 | 0 | 0 | N/A | N/A | N/A | 0.385 |

## selected by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 96 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| iban_tr | 96 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| phone_tr | 96 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 96 | 0 | 0 | 100.00% | 100.00% | 100.00% |

## selected by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 12 | 48 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.462 |
| rotated | 12 | 48 | 0 | 0 | 100.00% | 100.00% | 100.00% | 3.148 |
| skewed | 12 | 48 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.988 |
| blurred | 12 | 48 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.852 |
| low_resolution | 12 | 48 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.664 |
| low_contrast | 12 | 48 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.501 |
| jpeg | 12 | 48 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.609 |
| multiline | 12 | 48 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.539 |
| negative | 12 | 0 | 0 | 0 | N/A | N/A | N/A | 1.390 |

## Limitations

A single generated font family and limited document families do not establish generalization to real documents. Development and evaluation families were separated and locked before tuning. The final set is used once after candidate freeze; no post-test retuning. All false positives/negatives are reported, including negative documents.

Latency includes runtime validation and all chosen OCR passes; excludes file decode/UI/export and Python startup. Both pipelines share the documented reference environment and OMP_THREAD_LIMIT=1. RSS is Python+Tesseract process-tree memory sampled every10ms; spikes between samples may be missed. These measurements do not promise Cloud latency.

Coverage is expected-pixel intersection / expected union; excess fraction is excess / predicted union. Every box still requires human review. Targets are recall95% (ideal98%), precision/F195%, coverage98%, P95<=3s; failures are not relabeled as success.
