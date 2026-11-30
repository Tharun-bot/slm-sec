# Dataset Report

## Records per source and split (vulnerable / not vulnerable)

| Source | train | val | test |
|---|---|---|---|
| bigvul | 5,962 / 118,522 | 846 / 16,228 | 720 / 15,886 |
| devign | 9,072 / 10,924 | 1,523 / 1,706 | 1,062 / 1,390 |
| diversevul | 11,251 / 188,634 | 1,300 / 25,790 | 1,148 / 20,037 |
| juliet_c | 29,113 / 40,021 | 3,643 / 4,622 | 3,919 / 5,516 |
| juliet_java | 12,565 / 18,576 | 1,297 / 1,953 | 1,540 / 2,355 |
| owasp_benchmark | 1,117 / 1,050 | 134 / 137 | 164 / 138 |

## Label and annotation coverage

| Split | Vulnerable | Not vulnerable | % vulnerable | Vuln with CWE | Vuln with flaw lines |
|---|---|---|---|---|---|
| train | 69,080 | 377,727 | 15.5% | 54,326 | 45,799 |
| val | 8,743 | 50,436 | 14.8% | 6,628 | 5,538 |
| test | 8,553 | 45,322 | 15.9% | 6,784 | 5,969 |

## Languages

| Language | train | val | test |
|---|---|---|---|
| C/C++ | 324,369 | 44,164 | 37,791 |
| C | 70,813 | 9,348 | 9,484 |
| Java | 33,308 | 3,521 | 4,197 |
| C++ | 18,317 | 2,146 | 2,403 |

## CWE distribution (vulnerable samples)

- Distinct CWEs: 239
- Top 10 CWEs cover 38.6% of CWE-labelled samples
- CWEs in test but never in train: 10 ['CWE-406', 'CWE-196', 'CWE-688', 'CWE-329', 'CWE-759', 'CWE-913', 'CWE-303', 'CWE-91', 'CWE-494', 'CWE-776']

| CWE | Name | train | val | test |
|---|---|---|---|---|
| CWE-190 | Integer Overflow or Wraparound | 3,868 | 434 | 503 |
| CWE-191 | Integer Underflow (Wrap or Wraparound) | 2,812 | 370 | 179 |
| CWE-122 | Heap-based Buffer Overflow | 2,659 | 341 | 319 |
| CWE-121 | Stack-based Buffer Overflow | 2,270 | 230 | 431 |
| CWE-78 | Improper Neutralization of Special Elements used in an OS Command | 2,221 | 365 | 315 |
| CWE-119 | Improper Restriction of Operations within the Bounds of a Memory Buffer | 1,866 | 214 | 168 |
| CWE-762 | Mismatched Memory Management Routines | 1,439 | 193 | 179 |
| CWE-590 | Free of Memory not on the Heap | 1,335 | 224 | 98 |
| CWE-20 | Improper Input Validation | 1,323 | 117 | 150 |
| CWE-369 | Divide By Zero | 1,163 | 209 | 163 |
| CWE-400 | Uncontrolled Resource Consumption | 1,154 | 154 | 176 |
| CWE-125 | Out-of-bounds Read | 1,238 | 149 | 89 |
| CWE-89 | Improper Neutralization of Special Elements used in an SQL Command | 1,127 | 111 | 186 |
| CWE-23 | Relative Path Traversal | 1,188 | 125 | 69 |
| CWE-36 | Absolute Path Traversal | 1,028 | 161 | 192 |
| CWE-134 | Use of Externally-Controlled Format String | 1,103 | 85 | 183 |
| CWE-787 | Out-of-bounds Write | 1,174 | 121 | 74 |
| CWE-129 | Improper Validation of Array Index | 1,031 | 131 | 164 |
| CWE-416 | Use After Free | 1,034 | 138 | 127 |
| CWE-789 | Memory Allocation with Excessive Size Value | 1,034 | 60 | 175 |
| CWE-476 | NULL Pointer Dereference | 940 | 152 | 110 |
| CWE-401 | Missing Release of Memory after Effective Lifetime | 855 | 152 | 141 |
| CWE-124 | Buffer Underwrite | 1,009 | 101 | 24 |
| CWE-127 | Buffer Under-read | 859 | 48 | 221 |
| CWE-197 | Numeric Truncation Error | 897 | 86 | 92 |
| CWE-126 | Buffer Over-read | 751 | 69 | 51 |
| CWE-200 | Exposure of Sensitive Information to an Unauthorized Actor | 674 | 69 | 67 |
| CWE-457 | Use of Uninitialized Variable | 633 | 56 | 112 |
| CWE-415 | Double Free | 619 | 67 | 47 |
| CWE-690 | Unchecked Return Value to NULL Pointer Dereference | 535 | 42 | 120 |

Full list: reports/cwe_distribution.csv
