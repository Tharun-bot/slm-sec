# Cleaning Report

| Source | In | Dropped | Out | Out vulnerable | Out not vulnerable |
|---|---|---|---|---|---|
| bigvul | 217,007 | 58,843 | 158,164 | 7,528 | 150,636 |
| devign | 27,318 | 1,641 | 25,677 | 11,657 | 14,020 |
| diversevul | 330,491 | 82,331 | 248,160 | 13,699 | 234,461 |
| juliet_c | 123,838 | 37,004 | 86,834 | 36,675 | 50,159 |
| juliet_java | 65,948 | 27,662 | 38,286 | 15,402 | 22,884 |
| owasp_benchmark | 2,740 | 0 | 2,740 | 1,415 | 1,325 |
| **all** | 767,342 | 207,481 | 559,861 | 86,376 | 473,485 |

## Why records were dropped

| Source | Reason | Count |
|---|---|---|
| bigvul | exact duplicate | 51,474 |
| bigvul | label conflict (same code labelled 0 and 1) | 3,465 |
| bigvul | fewer than 3 lines | 3,032 |
| bigvul | more than 500 lines | 568 |
| bigvul | fix only changed whitespace/comments (label noise) | 301 |
| bigvul | more than 30000 characters | 3 |
| devign | more than 500 lines | 676 |
| devign | label conflict (same code labelled 0 and 1) | 503 |
| devign | exact duplicate | 454 |
| devign | fewer than 3 lines | 8 |
| diversevul | exact duplicate | 71,455 |
| diversevul | fewer than 3 lines | 5,588 |
| diversevul | label conflict (same code labelled 0 and 1) | 3,165 |
| diversevul | more than 500 lines | 2,122 |
| diversevul | more than 30000 characters | 1 |
| juliet_c | exact duplicate | 36,834 |
| juliet_c | label conflict (same code labelled 0 and 1) | 170 |
| juliet_java | exact duplicate | 27,502 |
| juliet_java | label conflict (same code labelled 0 and 1) | 160 |

## Records kept but changed

| Source | Change | Count |
|---|---|---|
| bigvul | CWE removed: not in catalog (old category) | 1,900 |
| diversevul | CWE removed: not in catalog (old category) | 1,446 |
| diversevul | CWE removed: deprecated | 46 |
| juliet_c | CWE removed: deprecated | 252 |
| juliet_c | CWE removed: not in catalog (old category) | 180 |
| juliet_java | CWE removed: not in catalog (old category) | 136 |
| juliet_java | CWE removed: deprecated | 51 |
