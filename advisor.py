"""AI advisor: uses the trained model for what-if simulation of each action."""
import os, joblib, pandas as pd
from emissions import (FEATURES, DIET_ORDER, breakdown, INDIA_AVG_MONTHLY,
                       WORLD_AVG_MONTHLY, TARGET_MONTHLY)

ROOT = os.path.dirname(os.path.abspath(__file__))
MODEL = joblib.load(os.path.join(ROOT, "model", "carbon_model.joblib"))


def _predict(d):
    row = {k: d[k] for k in FEATURES}
    row["diet"] = DIET_ORDER.index(row["diet"])
    return float(MODEL.predict(pd.DataFrame([row], columns=FEATURES))[0])


def predict_total(d):
    return max(0.0, _predict(d))


def rating(total):
    if total <= TARGET_MONTHLY:
        return "Low", "You are within a 1.5\u00b0C-compatible footprint. Great work!"
    if total <= WORLD_AVG_MONTHLY * 0.6:
        return "Moderate", "Above the sustainable target, but with clear room to improve."
    return "High", "Your footprint is well above sustainable levels. Small changes will add up quickly."


def _actions(d):
    acts = []
    if d["car_km"] > 0:
        n = dict(d, car_km=d["car_km"] * 0.5, bus_km=d["bus_km"] + d["car_km"] * 0.25,
                 train_km=d["train_km"] + d["car_km"] * 0.25)
        acts.append(("Shift half of car trips to metro / bus", "Transport", n))
        acts.append(("Carpool: halve car kilometres", "Transport", dict(d, car_km=d["car_km"] * 0.5)))
    if d["electricity_kwh"] > 0:
        acts.append(("Switch to 5-star appliances & LED lighting (-15% power)", "Electricity",
                     dict(d, electricity_kwh=d["electricity_kwh"] * 0.85)))
        acts.append(("Install rooftop solar (offsets ~40% of power)", "Electricity",
                     dict(d, electricity_kwh=d["electricity_kwh"] * 0.60)))
    if d["flight_km"] > 0:
        acts.append(("Replace half of flights with train travel", "Flights",
                     dict(d, flight_km=d["flight_km"] * 0.5, train_km=d["train_km"] + d["flight_km"] * 0.3)))
    i = DIET_ORDER.index(d["diet"])
    if i < len(DIET_ORDER) - 2:
        acts.append((f"Move from {d['diet'].replace('_', '-')} to {DIET_ORDER[i + 1].replace('_', '-')} diet",
                     "Diet", dict(d, diet=DIET_ORDER[i + 1])))
    if not int(d["recycles"]):
        acts.append(("Start segregating and recycling waste", "Waste", dict(d, recycles=1)))
    if d["online_orders"] > 4:
        acts.append(("Batch online orders (halve parcels)", "Shopping",
                     dict(d, online_orders=d["online_orders"] // 2)))
    return acts


def analyse(d):
    d = dict(d)
    d["household_size"] = max(1, int(d["household_size"]))
    base = predict_total(d)
    parts = breakdown(d)
    s = sum(parts.values()) or 1
    parts = {k: round(v * base / s, 1) for k, v in parts.items()}   # scale to ML total
    recs = []
    for title, cat, nd in _actions(d):
        saving = base - predict_total(nd)
        if saving > 1:
            recs.append({"title": title, "category": cat, "saving_kg": round(saving, 1),
                         "saving_pct": round(100 * saving / base, 1)})
    recs.sort(key=lambda r: -r["saving_kg"])
    recs = recs[:5]
    after = max(0.0, base - sum(r["saving_kg"] for r in recs[:3]))
    label, msg = rating(base)
    return {
        "total_kg": round(base, 1), "yearly_tonnes": round(base * 12 / 1000, 2),
        "breakdown": parts, "rating": label, "message": msg,
        "india_avg": INDIA_AVG_MONTHLY, "world_avg": WORLD_AVG_MONTHLY, "target": TARGET_MONTHLY,
        "recommendations": recs,
        "projection": [round(base - (base - after) * min(1, m / 5), 1) for m in range(0, 7)],
        "after_kg": round(after, 1),
        "trees_equivalent": round((base - after) * 12 / 21),  # ~21 kg CO2 absorbed per tree/year
        "top_category": max(parts, key=parts.get),
    }
