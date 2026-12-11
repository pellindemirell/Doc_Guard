# DocGuard — independent recall benchmark

Synthetic-only results; not a real-document performance or safety guarantee.

Dataset: development; same-kind union IoU >= 0.5, unchanged one-to-one scoring.
Commit: `b9786139f5ec7f718a821f17b43a83d14d513f43`. Manifest: `0903b745e2ae7fe5000e4c7af7442380e106356be6b038909ac9a98091e08db2`.

Environment: {"python": "3.13.14", "os": "Windows-11-10.0.26300-SP0", "cpu": "Intel Core i7-13700H", "logical_cpus": 20, "ram_gib": 31.7, "tesseract": {"version": "5.5.3.20260724", "languages": ["eng", "tur"]}, "OMP_THREAD_LIMIT": "1", "memory_method": "10ms sampled process-tree RSS"}

| Pipeline | Documents | TP | FP | FN | Precision | Recall | F1 | Pixel coverage | Excess fraction | P50 s | P95 s | Sampled peak tree RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 36 | 95 | 3 | 33 | 96.94% | 74.22% | 84.07% | 69.11% | 22.10% | 0.357 | 0.591 | 152.3 |
| orientation | 36 | 111 | 3 | 17 | 97.37% | 86.72% | 91.74% | 81.46% | 21.88% | 0.383 | 0.741 | 162.5 |
| multiline | 36 | 111 | 3 | 17 | 97.37% | 86.72% | 91.74% | 81.46% | 21.88% | 0.394 | 0.754 | 162.6 |
| deskew | 36 | 110 | 3 | 18 | 97.35% | 85.94% | 91.29% | 84.20% | 22.35% | 0.427 | 0.804 | 162.5 |
| upscale | 36 | 112 | 2 | 16 | 98.25% | 87.50% | 92.56% | 84.53% | 21.66% | 0.426 | 0.843 | 162.7 |
| contrast | 36 | 113 | 2 | 15 | 98.26% | 88.28% | 93.00% | 84.77% | 21.63% | 0.395 | 0.788 | 150.6 |
| threshold | 36 | 111 | 0 | 17 | 100.00% | 86.72% | 92.89% | 84.06% | 21.92% | 0.446 | 0.873 | 150.6 |
| clahe | 36 | 108 | 2 | 20 | 98.18% | 84.38% | 90.76% | 84.57% | 21.40% | 0.512 | 1.008 | 152.9 |
| psm3 | 36 | 113 | 2 | 15 | 98.26% | 88.28% | 93.00% | 84.06% | 21.43% | 0.423 | 0.810 | 163.6 |
| psm11 | 36 | 123 | 2 | 5 | 98.40% | 96.09% | 97.23% | 95.42% | 21.35% | 0.420 | 0.810 | 163.1 |
| correction | 36 | 112 | 2 | 16 | 98.25% | 87.50% | 92.56% | 84.53% | 21.66% | 0.436 | 0.789 | 163.0 |
| multipass | 36 | 124 | 2 | 4 | 98.41% | 96.88% | 97.64% | 96.66% | 21.67% | 0.883 | 1.667 | 163.1 |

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
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.384 |
| rotated | 4 | 0 | 0 | 16 | N/A | 0.00% | 0.00% | 0.644 |
| skewed | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.376 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.430 |
| low_resolution | 4 | 14 | 1 | 2 | 93.33% | 87.50% | 90.32% | 0.334 |
| low_contrast | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.391 |
| jpeg | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.401 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.358 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.341 |

## orientation by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| iban_tr | 23 | 3 | 9 | 88.46% | 71.88% | 79.31% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 24 | 0 | 8 | 100.00% | 75.00% | 85.71% |

## orientation by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.397 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.796 |
| skewed | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.401 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.396 |
| low_resolution | 4 | 14 | 1 | 2 | 93.33% | 87.50% | 90.32% | 0.610 |
| low_contrast | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.398 |
| jpeg | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.460 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.448 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.374 |

## multiline by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| iban_tr | 23 | 3 | 9 | 88.46% | 71.88% | 79.31% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 24 | 0 | 8 | 100.00% | 75.00% | 85.71% |

## multiline by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.416 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.831 |
| skewed | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.412 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.415 |
| low_resolution | 4 | 14 | 1 | 2 | 93.33% | 87.50% | 90.32% | 0.654 |
| low_contrast | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.407 |
| jpeg | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.417 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.441 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.374 |

## deskew by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 31 | 0 | 1 | 100.00% | 96.88% | 98.41% |
| iban_tr | 24 | 3 | 8 | 88.89% | 75.00% | 81.36% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 23 | 0 | 9 | 100.00% | 71.88% | 83.64% |

## deskew by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.479 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.893 |
| skewed | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.619 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.456 |
| low_resolution | 4 | 14 | 1 | 2 | 93.33% | 87.50% | 90.32% | 0.793 |
| low_contrast | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.440 |
| jpeg | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.446 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.482 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.444 |

## upscale by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 31 | 0 | 1 | 100.00% | 96.88% | 98.41% |
| iban_tr | 26 | 2 | 6 | 92.86% | 81.25% | 86.67% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 23 | 0 | 9 | 100.00% | 71.88% | 83.64% |

## upscale by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.424 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.914 |
| skewed | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.684 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.453 |
| low_resolution | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.532 |
| low_contrast | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.426 |
| jpeg | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.449 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.552 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.785 |

## contrast by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| iban_tr | 26 | 2 | 6 | 92.86% | 81.25% | 86.67% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 23 | 0 | 9 | 100.00% | 71.88% | 83.64% |

## contrast by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.516 |
| rotated | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.893 |
| skewed | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.564 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.391 |
| low_resolution | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.398 |
| low_contrast | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.495 |
| jpeg | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.414 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.419 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.329 |

## threshold by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 27 | 0 | 5 | 100.00% | 84.38% | 91.53% |
| iban_tr | 28 | 0 | 4 | 100.00% | 87.50% | 93.33% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 24 | 0 | 8 | 100.00% | 75.00% | 85.71% |

## threshold by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.521 |
| rotated | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.931 |
| skewed | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.645 |
| blurred | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.834 |
| low_resolution | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.576 |
| low_contrast | 4 | 13 | 0 | 3 | 100.00% | 81.25% | 89.66% | 0.527 |
| jpeg | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.597 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.453 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.402 |

## clahe by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 24 | 0 | 8 | 100.00% | 75.00% | 85.71% |
| iban_tr | 27 | 1 | 5 | 96.43% | 84.38% | 90.00% |
| phone_tr | 31 | 1 | 1 | 96.88% | 96.88% | 96.88% |
| email | 26 | 0 | 6 | 100.00% | 81.25% | 89.66% |

## clahe by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.526 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.275 |
| skewed | 4 | 12 | 0 | 4 | 100.00% | 75.00% | 85.71% | 0.820 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.542 |
| low_resolution | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.512 |
| low_contrast | 4 | 13 | 0 | 3 | 100.00% | 81.25% | 89.66% | 0.653 |
| jpeg | 4 | 13 | 0 | 3 | 100.00% | 81.25% | 89.66% | 0.688 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.560 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.511 |

## psm3 by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| iban_tr | 27 | 1 | 5 | 96.43% | 84.38% | 90.00% |
| phone_tr | 31 | 1 | 1 | 96.88% | 96.88% | 96.88% |
| email | 23 | 0 | 9 | 100.00% | 71.88% | 83.64% |

## psm3 by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.449 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.880 |
| skewed | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.684 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.590 |
| low_resolution | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.472 |
| low_contrast | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.414 |
| jpeg | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.472 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.419 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.421 |

## psm11 by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| iban_tr | 30 | 2 | 2 | 93.75% | 93.75% | 93.75% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 29 | 0 | 3 | 100.00% | 90.62% | 95.08% |

## psm11 by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.414 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.922 |
| skewed | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.580 |
| blurred | 4 | 13 | 2 | 3 | 86.67% | 81.25% | 83.87% | 0.431 |
| low_resolution | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.532 |
| low_contrast | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.511 |
| jpeg | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.460 |
| multiline | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.418 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.408 |

## correction by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 31 | 0 | 1 | 100.00% | 96.88% | 98.41% |
| iban_tr | 26 | 2 | 6 | 92.86% | 81.25% | 86.67% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 23 | 0 | 9 | 100.00% | 71.88% | 83.64% |

## correction by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.510 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.899 |
| skewed | 4 | 14 | 0 | 2 | 100.00% | 87.50% | 93.33% | 0.684 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.462 |
| low_resolution | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.467 |
| low_contrast | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.470 |
| jpeg | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.533 |
| multiline | 4 | 8 | 0 | 8 | 100.00% | 50.00% | 66.67% | 0.413 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.451 |

## multipass by data type

| Kind | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| iban_tr | 30 | 2 | 2 | 93.75% | 93.75% | 93.75% |
| phone_tr | 32 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| email | 30 | 0 | 2 | 100.00% | 93.75% | 96.77% |

## multipass by quality

| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 0.867 |
| rotated | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.825 |
| skewed | 4 | 15 | 0 | 1 | 100.00% | 93.75% | 96.77% | 1.153 |
| blurred | 4 | 14 | 2 | 2 | 87.50% | 87.50% | 87.50% | 0.970 |
| low_resolution | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.012 |
| low_contrast | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.117 |
| jpeg | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.931 |
| multiline | 4 | 16 | 0 | 0 | 100.00% | 100.00% | 100.00% | 0.952 |
| negative | 4 | 0 | 0 | 0 | N/A | N/A | N/A | 0.927 |

## Limitations

A single generated font family and limited document families do not establish generalization to real documents. Development and evaluation families were separated and locked before tuning. The final set is used once after candidate freeze; no post-test retuning. All false positives/negatives are reported, including negative documents.

Latency includes runtime validation and all chosen OCR passes; excludes file decode/UI/export and Python startup. Both pipelines share the documented reference environment and OMP_THREAD_LIMIT=1. RSS is Python+Tesseract process-tree memory sampled every10ms; spikes between samples may be missed. These measurements do not promise Cloud latency.

Coverage is expected-pixel intersection / expected union; excess fraction is excess / predicted union. Every box still requires human review. Targets are recall95% (ideal98%), precision/F195%, coverage98%, P95<=3s; failures are not relabeled as success.
