import joblib
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import classification_report
from xgboost import XGBClassifier

df = pd.read_csv("dataset/dataset.csv")
cols = [c for c in df.columns if c.startswith("Symptom")]
rows = [{str(v).strip().lower().replace(" ", "") for v in r if pd.notna(v)} for r in df[cols].values]
symptoms = sorted(set().union(*rows))
X = pd.DataFrame([[int(s in r) for s in symptoms] for r in rows], columns=symptoms)
X["disease"] = df["Disease"].str.strip()
X = X.drop_duplicates()
encoder = LabelEncoder()
y = encoder.fit_transform(X.pop("disease"))
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
    "SVM": SVC(probability=True, random_state=42),
    "XGBoost": XGBClassifier(n_estimators=100, max_depth=4),
}
scores = {n: cross_val_score(m, X_train, y_train, cv=3, scoring="f1_macro").mean() for n, m in models.items()}
for n, s in scores.items():
    print(f"{n}: F1 = {s:.3f}")
name = max(scores, key=scores.get)
best = models[name].fit(X_train, y_train)
print("Best model:", name)
print(classification_report(y_test, best.predict(X_test), target_names=encoder.classes_))
joblib.dump({"model": best, "encoder": encoder, "symptoms": symptoms}, "model.pkl")
print("model.pkl save ho gaya")
