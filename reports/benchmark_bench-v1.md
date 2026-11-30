# Benchmark: bench-v1 (val split)

Samples per model: 600. Weights: {'detection_mcc': 0.35, 'cwe_family_accuracy': 0.15, 'localization_near_f1': 0.15, 'format_ok_rate': 0.15, 'speed': 0.2}

## Overall

| Model | Params | Score | Format ok | Answered | Det. P | Det. R | Det. F1 | Det. MCC | FPR | CWE exact | CWE family | Loc. exact hit | Loc. near F1 | s/sample | p95 s | out tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| *baseline: always 'vulnerable'* | - | - | - | - | 50.0% | 100.0% | 66.7% | 0.000 | 100.0% | - | - | - | - | - | - | - |
| *baseline: always 'safe'* | - | - | - | - | - | 0.0% | - | 0.000 | 0.0% | - | - | - | - | - | - | - |
| granite-4.1-3b | 3B | 0.413 | 91.7% | 99.8% | 53.3% | 45.3% | 49.0% | 0.057 | 39.7% | 6.7% | 9.4% | 26.4% | 27.7% | 0.97 | 1.88 | 69 |
| qwen2.5-coder-1.5b | 1.5B | 0.322 | 60.2% | 99.2% | 51.3% | 84.7% | 63.9% | 0.057 | 80.3% | 10.3% | 10.3% | 34.3% | 39.8% | 1.42 | 2.60 | 227 |

## Detection MCC / false-positive rate by source

| Model | bigvul | devign | diversevul | juliet_c | juliet_java | owasp_benchmark |
|---|---|---|---|---|---|---|
| granite-4.1-3b | 0.22 / 4.0% | 0.00 / 2.0% | 0.04 / 6.0% | 0.12 / 58.0% | 0.09 / 70.0% | -0.06 / 98.0% |
| qwen2.5-coder-1.5b | 0.22 / 42.0% | -0.26 / 82.0% | 0.31 / 58.0% | 0.00 / 100.0% | 0.00 / 100.0% | 0.00 / 100.0% |

## Output status counts

- granite-4.1-3b: {'invalid': 1, 'ok': 550, 'verdict_only': 49}
- qwen2.5-coder-1.5b: {'invalid': 5, 'schema_error': 132, 'ok': 361, 'verdict_only': 102}
