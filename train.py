import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, average_precision_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.datasets import make_classification
import joblib

def main():
    X, y = make_classification(
        n_samples=1600, n_features=6, n_informative=5, n_redundant=0,
        weights=[0.72, 0.28], class_sep=0.9, random_state=42
    )
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))
    model.fit(X_train, y_train)
    probs = model.predict_proba(X_test)[:, 1]
    preds = (probs >= 0.5).astype(int)
    joblib.dump(model, "bp_model.joblib")
    print("Blood-pressure teaching model trained and saved as bp_model.joblib")
    print(f"Precision: {precision_score(y_test, preds):.3f}")
    print(f"Recall:    {recall_score(y_test, preds):.3f}")
    print(f"PR-AUC:    {average_precision_score(y_test, probs):.3f}")
    print("Note: scores are from synthetic teaching data only.")

if __name__ == "__main__":
    main()
