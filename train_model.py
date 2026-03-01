# =============================================================================
# FILE: train_model.py
# PURPOSE: Train the Random Forest model on the KDD dataset and save it.
# RUN THIS ONCE before starting the Django web app.
# Command: python train_model.py
# =============================================================================

# ── STEP 1: Import Libraries ──────────────────────────────────────────────────
# pandas  → load and manipulate the CSV dataset (like Excel for Python)
# numpy   → fast numerical arrays (the model needs data as a numpy array)
# sklearn → machine learning toolkit: splitting data, training, evaluating
# joblib  → save/load trained ML models to disk efficiently
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix
)
import joblib


# ── STEP 2: Load the Dataset ─────────────────────────────────────────────────
# dataset.csv is a cleaned version of KDD CUP 99.
# It has 494,021 rows and 31 feature columns + 1 label column (Attack Type).
print("=" * 60)
print("STEP 1: Loading dataset...")
print("=" * 60)

df = pd.read_csv("dataset.csv")

# Drop the unnamed index column that pandas adds when re-reading saved CSVs
if "Unnamed: 0" in df.columns:
    df.drop(columns=["Unnamed: 0"], inplace=True)

print(f"  ✔ Dataset loaded: {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"  ✔ Attack type distribution:")
for attack, count in df["Attack Type"].value_counts().items():
    pct = count / len(df) * 100
    print(f"      {attack:<10}: {count:>7,}  ({pct:.1f}%)")


# ── STEP 3: Separate Features (X) and Labels (y) ─────────────────────────────
# X = the 30 network-traffic features the model learns patterns from
# y = the answer (dos / normal / probe / r2l / u2r)
print("\n" + "=" * 60)
print("STEP 2: Separating features and labels...")
print("=" * 60)

X = df.drop(columns=["Attack Type"])   # everything except the label
y = df["Attack Type"]                   # only the label column

FEATURE_COLUMNS = list(X.columns)      # save column order for later use

print(f"  ✔ Feature matrix X: shape {X.shape}")
print(f"  ✔ Label vector  y: shape {y.shape}")
print(f"  ✔ Features used: {FEATURE_COLUMNS}")


# ── STEP 4: Split into Train / Test Sets ────────────────────────────────────
# We keep 20 % of rows for testing (the model never sees these during training).
# random_state=42 → same split every time (reproducible results).
# stratify=y      → ensures each attack type is proportionally represented
#                   in both train and test sets (important for rare r2l / u2r).
print("\n" + "=" * 60)
print("STEP 3: Splitting data into 80% train / 20% test...")
print("=" * 60)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

print(f"  ✔ Training set : {X_train.shape[0]:,} samples")
print(f"  ✔ Test set     : {X_test.shape[0]:,} samples")


# ── STEP 5: Build & Train the Random Forest Model ───────────────────────────
# WHY Random Forest?
#   • It builds N independent Decision Trees (n_estimators=100 here).
#   • Each tree is trained on a random bootstrap sample of rows.
#   • Each split uses a random subset of features (prevents trees being identical).
#   • For prediction, every tree "votes"; the majority class wins.
#   • Result: low variance, high accuracy, resistant to overfitting.
#
# Key parameters:
#   n_estimators  → number of trees (more = better but slower)
#   max_depth     → max levels in each tree (None = unlimited)
#   random_state  → reproducibility seed
#   n_jobs        → use all CPU cores in parallel (-1)
print("\n" + "=" * 60)
print("STEP 4: Training Random Forest classifier...")
print("         (100 trees, this may take ~30–60 seconds)")
print("=" * 60)

rf_model = RandomForestClassifier(
    n_estimators=100,
    max_depth=None,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train, y_train)
print("  ✔ Training complete!")


# ── STEP 6: Evaluate the Model ───────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 5: Evaluating model performance...")
print("=" * 60)

y_train_pred = rf_model.predict(X_train)
y_test_pred  = rf_model.predict(X_test)

train_acc = accuracy_score(y_train, y_train_pred)
test_acc  = accuracy_score(y_test,  y_test_pred)

print(f"  ✔ Training Accuracy : {train_acc:.5f}  ({train_acc*100:.3f}%)")
print(f"  ✔ Testing  Accuracy : {test_acc:.5f}  ({test_acc*100:.3f}%)")

print("\n  Detailed Classification Report (Test Set):")
print("  " + "-" * 56)
report = classification_report(y_test, y_test_pred)
for line in report.splitlines():
    print("  " + line)


# ── STEP 7: Feature Importance ───────────────────────────────────────────────
# Random Forest can tell us which features mattered most.
print("\n" + "=" * 60)
print("STEP 6: Top 10 most important features:")
print("=" * 60)

importances = rf_model.feature_importances_
feat_imp = pd.Series(importances, index=FEATURE_COLUMNS).sort_values(ascending=False)
for feat, score in feat_imp.head(10).items():
    bar = "█" * int(score * 200)
    print(f"  {feat:<30} {score:.4f}  {bar}")


# ── STEP 8: Save the Model ───────────────────────────────────────────────────
# joblib serialises (pickles) the trained model object to a .h5 file.
# The Django app loads this file at startup so it doesn't retrain each request.
print("\n" + "=" * 60)
print("STEP 7: Saving trained model to model.h5 ...")
print("=" * 60)

joblib.dump(rf_model, "model.h5")
print("  ✔ Model saved successfully as model.h5")
print("\n  You can now start the Django server:")
print("  $ python manage.py runserver")
print("=" * 60)
