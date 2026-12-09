# CampusAsk-NLP

**University Student Question Intent Classification (Problem A18) | CS1763**  
Al-Baha University, Faculty of Computing and Information — Natural Language Processing (CS1763)

CampusAsk-NLP is a question-intent classification system designed for a university student helper bot. Given a short English student question, the system classifies it into one of five balanced campus intents: `Hours`, `Fees`, `Location`, `Registration`, or `Contact`.

This repository contains the validated 100-question dataset, dataset verification scripts, a majority-class baseline, a keyword-rule classifier, a from-scratch Multinomial Naive Bayes classifier (including lowercasing and n-gram ablation experiments), and full held-out test evaluation and qualitative error analysis.

---

## Dataset & Fixed Split

The dataset (`data/`) consists of 100 curated student questions balanced equally across the five intent categories (20 questions per intent), partitioned once into an 80-question training set (`CampusAsk_Train_80.csv`) and a 20-question held-out test set (`CampusAsk_Test_20.csv`).

| Intent | Total | Train (80%) | Test (20%) |
| --- | ---: | ---: | ---: |
| Hours | 20 | 16 | 4 |
| Fees | 20 | 16 | 4 |
| Location | 20 | 16 | 4 |
| Registration | 20 | 16 | 4 |
| Contact | 20 | 16 | 4 |
| **Total** | **100** | **80** | **20** |

* **Schema:** `question_id`, `question`, `intent`, `style`, `split`
* **Integrity & Provenance:** Source file SHA-256 hashes are recorded in `docs/dataset_manifest.json`, and dataset documentation is stored in `docs/data_review.md`.
* **Reproducible Split:** The fixed split matches Python's `random.Random(42 + category_index).sample(...)` across ascending question IDs in category order (`Hours`, `Fees`, `Location`, `Registration`, `Contact`), using seeds `42` through `46`.
* **Leakage Prevention:** All keyword rules, preprocessing choices, and model configurations were developed exclusively on `CampusAsk_Train_80.csv`. The 20 test questions were evaluated only once for final reporting.

---

## Repository Layout

```text
CampusAsk-NLP/
├── requirements.txt                       # Python dependencies
├── data/
│   ├── CampusAsk_100_Questions.csv        # Complete 100-question dataset
│   ├── CampusAsk_Train_80.csv             # 80 training questions
│   └── CampusAsk_Test_20.csv              # 20 held-out test questions
├── docs/
│   ├── CampusAsk_Data_Guide.txt            # Supplied dataset guide
│   ├── CampusAsk_Review.xlsx               # Supplied review workbook
│   ├── data_review.md                      # Provenance and review notes
│   ├── dataset_manifest.json               # Source-file hashes
│   └── dataset_validation.json             # Saved structural validation
├── scripts/
│   └── validate_dataset.py
├── src/
│   ├── baseline_rules/
│   │   ├── baseline_rules.py
│   │   ├── analyze_keywords.py
│   │   ├── results.txt
│   │   ├── keyword_analysis.txt
│   │   └── README.md
│   └── naive_bayes/
│       ├── naive_bayes.py
│       ├── predict.py
│       ├── sklearn_check.py
│       ├── README.md
│       ├── cv_results_naive_bayes.csv
│       └── predictions_naive_bayes.csv
├── evaluation/
│   ├── evaluate.py
│   ├── summary.csv
│   ├── test_predictions_comparison.csv
│   ├── *_metrics.csv and *_confusion_matrix.csv
│   ├── error_type_summary.csv
│   ├── error_analysis_20_cases.csv
│   └── error_analysis_20_cases.md
├── report/
│   ├── CampusAsk_NLP_CS1763_Course_Report.docx
│   └── figures/                            # Four report figures
├── presentation/                           # Final project slides
├── .github/workflows/validate-data.yml
├── AGENTS.md
├── CONTRIBUTING.md
└── README.md

---

## Setup & Reproduction Instructions

### 1. Environment Setup
Use **Python 3.10 or later** (verified on Python 3.13.11).  
`scripts/validate_dataset.py` and `src/naive_bayes/naive_bayes.py` use only the Python standard library. To run the baseline rules, scikit-learn parity check, and full evaluation suite, install `pandas` and `scikit-learn`:

```bash
pip install -r requirements.txt
```

### 2. Validate Dataset Integrity
Run from the repository root to verify schema, class balance, duplicate checks, seed reproduction, and SHA-256 hashes:

```bash
python scripts/validate_dataset.py
```

### 3. Run Baselines (Training Set Only)
Evaluate the majority-class baseline (`Hours`) and regex keyword rules on `CampusAsk_Train_80.csv`, and inspect keyword hit frequencies:

```bash
python src/baseline_rules/baseline_rules.py
python src/baseline_rules/analyze_keywords.py
```

### 4. Run Multinomial Naive Bayes & Feature Ablation
Run 5-fold stratified cross-validation (`seed=42`, Laplace smoothing $\alpha = 1.0$) on the 80 training questions to compare lowercasing (`False` vs. `True`) and n-grams (`unigrams` vs. `unigrams+bigrams`):

```bash
python src/naive_bayes/naive_bayes.py
python src/naive_bayes/sklearn_check.py
```

To train the CV-selected model (`lowercase=False`, unigrams — 0.600 5-fold train CV) on all 80 training examples and generate `src/naive_bayes/predictions_naive_bayes.csv`:

```bash
python src/naive_bayes/naive_bayes.py --final
```

*(Optional interactive demo: run `python src/naive_bayes/predict.py` to classify custom student questions live.)*

### 5. Run Final Held-Out Evaluation & Error Verification
Verify all saved test-set metrics, confusion matrices, and the 20-instance qualitative error analysis against the team's models:

```bash
python evaluation/evaluate.py --check
```

*(Omit `--check` to regenerate the 11 computed CSV files in `evaluation/`.)*

---

## Results Summary (`CampusAsk_Test_20.csv`)

### Overall Model Comparison (Held-Out Test Set, $N = 20$)

| Model | Settings | Training Accuracy / 5-Fold CV (Naive Bayes) | Test Accuracy | Macro-F1 | Errors (out of 20) |
| --- | --- | ---: | ---: | ---: | ---: |
| **Majority Baseline** | Always predicts `Hours` (tie-break) | 20.0% | 20.0% | 0.0667 | 16 |
| **Keyword Rules** | 47 curated regex keywords across 5 intents | 80.0% | 80.0% | 0.8095 | 4 |
| **Multinomial Naive Bayes (Selected)** | Unigrams, `lowercase=False`, $\alpha=1.0$ | **60.0%** | 75.0% | 0.7557 | 5 |
| **Multinomial Naive Bayes (Ablation)** | Unigrams, `lowercase=True`, $\alpha=1.0$ | 53.7% | **85.0%** | **0.8476** | **3** |

* **Key Findings:**
  * On 5-fold training cross-validation, disabling lowercasing (`lowercase=False`) scored higher (`0.600` vs. `0.537`) and was locked in prior to test evaluation without post-hoc tuning; on the 20-question held-out test set, enabling lowercasing (`lowercase=True`) improved accuracy by **+10.0 percentage points** (`85.0%` vs. `75.0%`) which is consistent with the possible effect of capitalized sentence-initial words (e.g., *"Fee for an official transcript?"*) being treated as distinct tokens when lowercasing is disabled. The test set is small, so this is an observed difference, not evidence of a general improvement.
  * The `lowercase=True` Naive Bayes model achieves **100% precision and recall (F1 = 1.00)** on `Hours`, `Location`, and `Registration`, with all 3 remaining errors occurring between `Fees` and `Contact` due to overlapping support/payment vocabulary in short queries (`FEE-015`, `CON-003`, `CON-008`).

---

## Team Contributions

| Member | Contributions |
| --- | --- |
| **Mohammed Alzahrani** | Question collection, intent labeling, data cleaning, fixed train/test split & validation |
| **Omar Alsharqi** | Majority-class baseline, regex keyword rules, and training-set keyword analysis |
| **Amro Hilal** | From-scratch Multinomial Naive Bayes classifier, Laplace smoothing, and lowercasing/n-gram CV experiments |
| **Ayman Alghamdi** | Held-out test evaluation pipeline, confusion matrices, and 20-instance qualitative error analysis |
| **Ayman Omar** | Repository organization, documentation (`README.md`), and dependency setup (`requirements.txt`) |

Dataset provenance and review notes are documented in `docs/data_review.md`.
