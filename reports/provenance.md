# Dataset Provenance and License Report

Generated: 2026-11-30 07:11 UTC

Only sources with license_status = **cleared** may be used in training data.

| Source | Downloaded | Size | Exact version | License | Status |
|---|---|---|---|---|---|
| cvefixes | no | - | `-` | CC-BY-4.0 (data), MIT (collection code) | **pending** |
| bigvul | yes | 241.3 MB | `hf:bstee615/bigvul@4d8647a9b52fdd2ae42343c60fd6c7c48bbff25e` | not stated by mirror; check original repository | **pending** |
| diversevul | yes | 294.5 MB | `hf:bstee615/diversevul@3ed5dae8fdf3f6026f1e260f789656c4bb6d98e6` | not stated by mirror; check original repository | **pending** |
| devign | yes | 21.3 MB | `hf:google/code_x_glue_cc_defect_detection@69bd48c03223c2104342acd9a807caf61ac3efb8` | C-UDA | **pending** |
| juliet_java | yes | 73.2 MB | `url:https://samate.nist.gov/SARD/downloads/test-suites/2017-10-01-juliet-test-suite-for-java-v1-3.zip` | NIST SARD terms; check site | **pending** |
| juliet_c | yes | 145.9 MB | `url:https://samate.nist.gov/SARD/downloads/test-suites/2017-10-01-juliet-test-suite-for-c-cplusplus-v1-3.zip` | NIST SARD terms; check site | **pending** |
| owasp_benchmark | yes | 17.0 MB | `github:OWASP-Benchmark/BenchmarkJava@10dfcc54ad02dcfcb358b0ba4a0fef8c919a6d17` | GPL-2.0 | **pending** |
| cwe_catalog | yes | 2.0 MB | `url:https://cwe.mitre.org/data/xml/cwec_latest.xml.zip` | MITRE CWE Terms of Use | **pending** |

## Details

### cvefixes
- Homepage: https://github.com/secureIT-project/CVEfixes
- Citation: Bhandari, Naseer, Moonen. CVEfixes. PROMISE 2021. doi:10.1145/3475960.3475985


### bigvul
- Homepage: https://github.com/ZeoVan/MSR_20_Code_vulnerability_CSV_Dataset
- Note: Unofficial Hugging Face mirror of the original Big-Vul CSV
- Citation: Fan, Li, Wang, Nguyen. A C/C++ Code Vulnerability Dataset with Code Changes and CVE Summaries. MSR 2020. doi:10.1145/3379597.3387501

  - `data/test-00000-of-00001-d20b0e7149fa6eeb.parquet`: 36.2 MB, sha256 `c55b9ea5553d779713cfddc133cc040359f860c75b89f4ef95513fbfe4752b39`, downloaded 2026-11-30T07:04:25+00:00
  - `data/train-00000-of-00001-c6410a8bb202ca06.parquet`: 168.9 MB, sha256 `6eb9a222a30e327e2f9b2a3b6dee24ccbc5a6139ac1ccdddc36c4d93d99cb531`, downloaded 2026-11-30T07:04:29+00:00
  - `data/validation-00000-of-00001-d21ad392180d1f79.parquet`: 36.1 MB, sha256 `68003cac92fd5d3bae78c3d495fee3e081ba3115d497cab41b43733f8ffb8d53`, downloaded 2026-11-30T07:04:31+00:00

### diversevul
- Homepage: https://github.com/wagner-group/diversevul
- Note: Unofficial Hugging Face mirror of the original DiverseVul JSON
- Citation: Chen, Ding, Alowain, Chen, Wagner. DiverseVul. RAID 2023.

  - `data/test-00000-of-00001-467ddf31930d18ee.parquet`: 29.3 MB, sha256 `c4cffa76a6ac0253237ccf19d4c9bbe82485d4bf7c4d3c19d11f878e6ffd8aaf`, downloaded 2026-11-30T07:04:33+00:00
  - `data/train-00000-of-00002-06b0cca04c9bb0f2.parquet`: 118.1 MB, sha256 `34d400833edcaf2709ed764dd047e2b93a057df5919c0a6363ade4debbe4c155`, downloaded 2026-11-30T07:04:37+00:00
  - `data/train-00001-of-00002-0fb7d9c1c879fb27.parquet`: 117.8 MB, sha256 `3f70e986bb1a0baf0633c12f5dc9be310814323c81a085bca1ce14f1c5b8fd98`, downloaded 2026-11-30T07:04:41+00:00
  - `data/validation-00000-of-00001-4e4cf40ca95c048a.parquet`: 29.3 MB, sha256 `4d4573037429fa578b458d073822e36d3cefb9ec929aa7069a0f8e9a96aa8c3e`, downloaded 2026-11-30T07:04:43+00:00

### devign
- Homepage: https://github.com/microsoft/CodeXGLUE
- Note: Devign data as packaged in CodeXGLUE defect detection
- Citation: Zhou, Liu, Siow, Du, Liu. Devign. NeurIPS 2019.

  - `data/test-00000-of-00001.parquet`: 2.1 MB, sha256 `259c944eb4f8689e83895de476a00fe4cadf4839636769e725d3744fc36cfcd5`, downloaded 2026-11-30T07:03:06+00:00
  - `data/train-00000-of-00001.parquet`: 17.0 MB, sha256 `e319c83e2e816a10aeeebe78668aa95b757b04e555700bf5f826766b0e80bb06`, downloaded 2026-11-30T07:03:08+00:00
  - `data/validation-00000-of-00001.parquet`: 2.1 MB, sha256 `a17a76ed040d7f8657d1ff741f967b44704c008101ac958e2990ad468203cfa4`, downloaded 2026-11-30T07:03:10+00:00

### juliet_java
- Homepage: https://samate.nist.gov/SARD/test-suites/111
- Citation: NIST SARD, Juliet Java 1.3

  - `2017-10-01-juliet-test-suite-for-java-v1-3.zip`: 73.2 MB, sha256 `d985f4177c2bcd7b03455a05c1c8f2e755f55c9eb250accd052f05f877347e60`, downloaded 2026-11-30T07:11:30+00:00

### juliet_c
- Homepage: https://samate.nist.gov/SARD/test-suites/112
- Citation: NIST SARD, Juliet C/C++ 1.3

  - `2017-10-01-juliet-test-suite-for-c-cplusplus-v1-3.zip`: 145.9 MB, sha256 `ada9d7e1c323d283446df3f55bdee0d00bda1fed786785fe98764d58688f38eb`, downloaded 2026-11-30T07:05:09+00:00

### owasp_benchmark
- Homepage: https://github.com/OWASP-Benchmark/BenchmarkJava
- Citation: OWASP Benchmark Project v1.2

  - `BenchmarkJava-10dfcc54ad02.zip`: 17.0 MB, sha256 `703515931cac8152e12d93486d4afd7bf7707f455dcbf021404f369325794111`, downloaded 2026-11-30T07:05:15+00:00

### cwe_catalog
- Homepage: https://cwe.mitre.org/data/downloads.html
- Citation: MITRE Common Weakness Enumeration

  - `cwec_latest.xml.zip`: 2.0 MB, sha256 `bcda44c9abf61ff977f50c3c6649eea5a97a7b0626b0396c2c3ec4bfb973a3dc`, downloaded 2026-11-30T07:03:16+00:00

## Not yet cleared for training

- cvefixes
- bigvul
- diversevul
- devign
- juliet_java
- juliet_c
- owasp_benchmark
- cwe_catalog
