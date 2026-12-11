import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_predict, StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, average_precision_score, classification_report

FEATURES = ["recency_days", "frequency", "monetary",
            "avg_order_value", "tenure_days", "cancel_rate"]

df = pd.read_csv("data/processed/churn_features.csv")
df["cancel_rate"] = df["cancel_rate"].fillna(0)

X, y = df[FEATURES], df["churn"]
print(f"Customers: {len(df):,} | churn rate: {y.mean()*100:.1f}%")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

models = {
    "Logistic Regression": make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000, class_weight="balanced"),
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=300, max_depth=8, min_samples_leaf=20,
        class_weight="balanced", random_state=42, n_jobs=-1,
    ),
}

def top_decile_precision(y_true, proba):
    k = max(1, int(len(y_true) * 0.10))
    idx = np.argsort(proba)[::-1][:k]
    return np.asarray(y_true)[idx].mean()

rows = []
for name, model in models.items():
    model.fit(X_train, y_train)
    proba = model.predict_proba(X_test)[:, 1]
    rows.append({
        "model": name,
        "roc_auc": round(roc_auc_score(y_test, proba), 3),
        "pr_auc": round(average_precision_score(y_test, proba), 3),
        "top10pct_precision": round(top_decile_precision(y_test, proba), 3),
    })
    print("\n", name)
    print(classification_report(y_test, model.predict(X_test), digits=3))

results = pd.DataFrame(rows)
print("\nMODEL COMPARISON")
print(results.to_string(index=False))
results.to_csv("data/processed/model_results.csv", index=False)

# --- Feature importance (Random Forest) ---
rf = models["Random Forest"]
imp = (pd.DataFrame({"feature": FEATURES, "importance": rf.feature_importances_})
         .sort_values("importance", ascending=False))
print("\nFEATURE IMPORTANCE")
print(imp.to_string(index=False))
imp.to_csv("data/processed/feature_importance.csv", index=False)

# --- Score every customer (out-of-fold, so no customer is scored by a model that saw them) ---
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
df["churn_probability"] = cross_val_predict(
    models["Random Forest"], X, y, cv=cv, method="predict_proba"
)[:, 1]

df["risk_tier"] = pd.cut(df["churn_probability"],
                         bins=[-0.01, 0.4, 0.7, 1.0],
                         labels=["Low", "Medium", "High"])
df["revenue_at_risk"] = (df["churn_probability"] * df["monetary"]).round(2)

df.to_csv("data/processed/churn_scores.csv", index=False)
print("\nRisk tier counts:\n", df["risk_tier"].value_counts())
print("Total revenue at risk:", round(df["revenue_at_risk"].sum(), 0))
print("Saved data/processed/churn_scores.csv")