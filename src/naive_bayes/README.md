# Naive Bayes (Steps 5-6)

Multinomial Naive Bayes written from scratch (Python standard library only), with Laplace smoothing (alpha = 1).

Run from the repository root:

    python src/naive_bayes/naive_bayes.py          # 5-fold CV on training data only; saves cv_results_naive_bayes.csv
    python src/naive_bayes/naive_bayes.py --final  # trains on all 80 training rows and predicts Test_20 once
    python src/naive_bayes/predict.py              # live demo (type a question)
    python src/naive_bayes/sklearn_check.py        # optional parity check, needs scikit-learn

Selected setting (by 5-fold CV on training data): no lowercasing, unigrams (CV accuracy 0.600).
Test accuracy of the selected model: 0.75 (Test_20).

Files:
- naive_bayes.py: model, cross-validation, and the final run.
- predict.py: live demo using the selected setting.
- sklearn_check.py: compares our CV accuracies with scikit-learn's MultinomialNB.
- cv_results_naive_bayes.csv: saved cross-validation results.
- predictions_naive_bayes.csv: saved predictions on Test_20.
