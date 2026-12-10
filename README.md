# CampusAsk-NLP

**University Student Question Intent Classification (Problem A18) | CS1763**  
Al-Baha University, Faculty of Computing and Information — Natural Language Processing (CS1763)

CampusAsk-NLP is a question-intent classification system designed for a university student helper bot. Given a short English student question, the system classifies it into one of five balanced campus intents: `Hours`, `Fees`, `Location`, `Registration`, or `Contact`.

This repository contains the 100-question dataset (it passed structural validation and its review is complete), dataset verification scripts, a majority-class baseline, a keyword-rule classifier, a from-scratch Multinomial Naive Bayes classifier (including lowercasing and n-gram ablation experiments), and full held-out test evaluation and qualitative error analysis.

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
* **Leakage Prevention:** Keyword rules, preprocessing choices, and model configurations were developed on `CampusAsk_Train_80.csv` (the Naive Bayes configuration was selected by 5-fold cross-validation on the training set).

---

## Repository Layout

```text
CampusAsk-NLP/
├── data/
│   ├── CampusAsk_100_Questions.csv         # Complete 100-question dataset
│   ├── CampusAsk_Train_80.csv              # 80 training questions (16 per intent)
│   └── CampusAsk_Test_20.csv               # 20 held-out test questions (4 per intent)
├── docs/
│   ├── data_review.md                      # Dataset provenance and review notes
│   ├── CampusAsk_Data_Guide.txt            # Original dataset guide
│   ├── CampusAsk_Review.xlsx               # Dataset review workbook
│   ├── dataset_manifest.json               # SHA-256 file integrity hashes
│   └── dataset_validation.json             # Saved structural validation output
├── scripts/
│   └── validate_dataset.py                 # Standalone dataset & split integrity validator
├── src/
│   ├── baseline_rules/
│   │   ├── baseline_rules.py               # Majority-class baseline and regex keyword-rule classifier
│   │   ├── analyze_keywords.py             # Keyword hit counts and training-set error inspection
│   │   ├── results.txt                     # Saved training-set metrics for baseline & keyword rules
│   │   ├── keyword_analysis.txt            # Saved keyword match frequencies and training errors
│   │   └── README.md                       # Module notes for Step 4 baselines
│   └── naive_bayes/
│       ├── README.md                       # Module notes for Steps 5-6
│       ├── naive_bayes.py                  # Multinomial Naive Bayes (Laplace smoothing) & CV experiments
│       ├── cv_results_naive_bayes.csv      # Saved 5-fold cross-validation results
│       ├── predict.py                      # Interactive CLI demo comparing baseline, rules, and NB
│       ├── sklearn_check.py                # Parity check against scikit-learn MultinomialNB
│       └── predictions_naive_bayes.csv     # Final saved predictions on CampusAsk_Test_20.csv
├── evaluation/
│   ├── evaluate.py                         # Reproduces all test metrics, confusion matrices, and error checks
│   ├── summary.csv                         # Overall test accuracy and error counts across all 4 models
│   ├── test_predictions_comparison.csv     # Side-by-side predictions for all 20 test questions
│   ├── majority_baseline_metrics.csv       # Per-class precision/recall/F1 (Majority Baseline)
│   ├── majority_baseline_confusion_matrix.csv
│   ├── keyword_rules_metrics.csv           # Per-class precision/recall/F1 (Keyword Rules)
│   ├── keyword_rules_confusion_matrix.csv
│   ├── nb_lowercase_on_metrics.csv         # Per-class precision/recall/F1 (Naive Bayes, lowercase=True)
│   ├── nb_lowercase_on_confusion_matrix.csv
│   ├── nb_lowercase_off_metrics.csv        # Per-class precision/recall/F1 (Naive Bayes, lowercase=False)
│   ├── nb_lowercase_off_confusion_matrix.csv
│   ├── all_model_errors_pooled.csv         # All misclassified test instances across models (28 instances)
│   ├── error_type_summary.csv              # Counts of the 20 analyzed errors by error type
│   ├── error_analysis_20_cases.csv         # 20 categorized error instances (structured)
│   └── error_analysis_20_cases.md          # Detailed qualitative error analysis report
├── report/                                 # Final course report
├── presentation/                           # Final project presentation
├── .github/workflows/validate-data.yml    # Automatic dataset validation
├── CONTRIBUTING.md
├── requirements.txt                       # pandas, scikit-learn
└── README.md
```

---

## Setup & Reproduction Instructions

### 1. Environment Setup
Use **Python 3.10 or later**.  
`scripts/validate_dataset.py` and `src/naive_bayes/naive_bayes.py` use only the Python standard library. To run the baseline rules, scikit-learn parity check, and full evaluation suite, install the dependencies:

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

The held-out test set was used only once, for the final evaluation of the already-selected models; model selection used only the training set with 5-fold cross-validation.

### Overall Model Comparison (Held-Out Test Set, $N = 20$)

| Model | Settings | Training-set accuracy (Majority, Keyword Rules) | 5-fold CV accuracy (Naive Bayes only) | Test Accuracy | Macro-F1 | Errors (out of 20) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Majority Baseline** | Always predicts `Hours` (tie-break) | 20.0% | — | 20.0% | 0.0667 | 16 |
| **Keyword Rules** | 47 curated regex keywords across 5 intents | 80.0% | — | 80.0% | 0.8095 | 4 |
| **Multinomial Naive Bayes (Selected)** | Unigrams, `lowercase=False`, $\alpha=1.0$ | — | **60.0%** | 75.0% | 0.7557 | 5 |
| **Multinomial Naive Bayes (Ablation)** | Unigrams, `lowercase=True`, $\alpha=1.0$ | — | 53.7% | **85.0%** | **0.8476** | **3** |

---

## Team Contributions

| Member | Completed Contributions |
| --- | --- |
| **Mohammed Alzahrani** | Question collection, intent labeling, data cleaning, fixed train/test split & validation |
| **Omar Alsharqi** | Majority-class baseline, regex keyword rules, and training-set keyword analysis |
| **Amro Hilal** | From-scratch Multinomial Naive Bayes classifier, Laplace smoothing, and lowercasing/n-gram CV experiments |
| **Ayman Alghamdi** | Held-out test evaluation pipeline, confusion matrices, and 20-instance qualitative error analysis |
| **Ayman Omar** | Repository organization, documentation (`README.md`, `requirements.txt`), and final packaging |

