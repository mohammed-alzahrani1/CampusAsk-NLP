# Baseline and Keyword Rules (Step 4)

Run from the repository root:

    pip install pandas scikit-learn
    python src/baseline_rules/baseline_rules.py
    python src/baseline_rules/analyze_keywords.py

Data: data/CampusAsk_Train_80.csv only. Test_20 is not used here.

Results on the training set (results.txt):
- Majority baseline: Accuracy 0.20, Macro-F1 0.0667
- Keyword rules: Accuracy 0.80, Macro-F1 0.81

Results on Test_20 are produced by evaluation/evaluate.py
(see evaluation/summary.csv): majority baseline 0.20, keyword rules 0.80.

Files:
- baseline_rules.py: majority baseline and keyword rules.
- analyze_keywords.py: keyword hits per intent and misclassified training questions.
- results.txt, keyword_analysis.txt: saved outputs of the two scripts.

The keyword lists were written and checked on the training set only.
