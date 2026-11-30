# SFT Records

| Split | Source | Vulnerable | Not vulnerable | Skipped (too long) |
|---|---|---|---|---|
| train | bigvul | 5,661 | 5,661 | 1,124 |
| train | devign | 8,832 | 8,832 | 488 |
| train | diversevul | 10,334 | 10,334 | 4,191 |
| train | juliet_c | 12,000 | 12,000 | 3 |
| train | juliet_java | 6,000 | 6,000 | 18 |
| train | owasp_benchmark | 1,106 | 1,049 | 12 |
| **train** | all | 43,933 | 43,876 | 5,836 |
| val | bigvul | 794 | 16,105 | 175 |
| val | devign | 1,478 | 1,667 | 84 |
| val | diversevul | 1,192 | 25,308 | 590 |
| val | juliet_c | 3,643 | 4,622 | 0 |
| val | juliet_java | 1,297 | 1,953 | 0 |
| val | owasp_benchmark | 134 | 137 | 0 |
| **val** | all | 8,538 | 49,792 | 849 |
| test | bigvul | 682 | 15,792 | 132 |
| test | devign | 1,032 | 1,351 | 69 |
| test | diversevul | 1,059 | 19,750 | 376 |
| test | juliet_c | 3,919 | 5,515 | 1 |
| test | juliet_java | 1,540 | 2,354 | 1 |
| test | owasp_benchmark | 162 | 138 | 2 |
| **test** | all | 8,394 | 44,900 | 581 |

| Split | Vulnerable with CWE | Vulnerable with lines |
|---|---|---|
| train | 29,961 | 21,894 |
| val | 6,489 | 5,524 |
| test | 6,679 | 5,942 |
