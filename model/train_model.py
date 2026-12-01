"""Generate a synthetic dataset from emission factors and train the ML model."""
import json, os, sys
import numpy as np, pandas as pd, joblib
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from emissions import breakdown, FEATURES, DIET_ORDER

rng = np.random.default_rng(42)


def make_dataset(n=6000):
    rows = []
    for _ in range(n):
        d = {
            "household_size": int(rng.integers(1, 8)),
            "electricity_kwh": float(rng.gamma(4, 60)),
            "car_km": float(rng.choice([0, 0, rng.gamma(2, 150)])),
            "bike_km": float(rng.choice([0, rng.gamma(2, 80)])),
            "bus_km": float(rng.gamma(1.5, 50)),
            "train_km": float(rng.gamma(1.5, 40)),
            "flight_km": float(rng.choice([0, 0, 0, rng.gamma(2, 300)])),
            "lpg_cylinders": float(rng.choice([0.5, 1, 1, 1.5, 2])),
            "diet": str(rng.choice(DIET_ORDER, p=[.35, .1, .45, .1])),
            "waste_kg_week": float(rng.gamma(3, 2.5)),
            "recycles": int(rng.integers(0, 2)),
            "online_orders": int(rng.integers(0, 25)),
        }
        total = sum(breakdown(d).values())
        d["monthly_co2_kg"] = max(5.0, total * rng.normal(1.0, 0.05))  # +-5% real-world noise
        rows.append(d)
    return pd.DataFrame(rows)


def encode(df):
    X = df[FEATURES].copy()
    X["diet"] = X["diet"].map({k: i for i, k in enumerate(DIET_ORDER)})
    return X


if __name__ == "__main__":
    df = make_dataset()
    df.round(2).to_csv(f"{ROOT}/data/synthetic_emissions.csv", index=False)
    print(f"Dataset generated: {df.shape[0]} rows x {df.shape[1]} columns")
    X, y = encode(df), df["monthly_co2_kg"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
    model = GradientBoostingRegressor(n_estimators=300, max_depth=4, learning_rate=0.08, random_state=42)
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    m = {"r2": round(r2_score(yte, pred), 4), "mae_kg": round(mean_absolute_error(yte, pred), 2),
         "train_rows": len(Xtr), "test_rows": len(Xte)}
    joblib.dump(model, f"{ROOT}/model/carbon_model.joblib")
    json.dump(m, open(f"{ROOT}/model/metrics.json", "w"), indent=2)
    imp = sorted(zip(FEATURES, model.feature_importances_), key=lambda t: -t[1])[:5]
    print("Model: GradientBoostingRegressor(n_estimators=300, max_depth=4)")
    print(f"R2 score on test set : {m['r2']}")
    print(f"Mean abs. error      : {m['mae_kg']} kg CO2 / month")
    print("Top features         : " + ", ".join(f"{k} ({v:.2f})" for k, v in imp))
    print("Saved model/carbon_model.joblib")
