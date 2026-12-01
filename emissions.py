"""Emission factors and helper calculations (India-oriented, approximate).

Sources used to choose factor values (rounded): CEA CO2 Baseline Database
(grid ~0.82 kg/kWh), IPCC / DEFRA conversion factors for transport, and
published diet-footprint studies. Values are estimates for awareness, not
for official carbon accounting.
"""

FACTORS = {
    "electricity_kg_per_kwh": 0.82,
    "car_kg_per_km": 0.17,
    "bike_kg_per_km": 0.04,       # two-wheeler
    "bus_kg_per_km": 0.08,
    "train_kg_per_km": 0.03,      # metro / rail
    "flight_kg_per_km": 0.15,
    "lpg_kg_per_cylinder": 42.0,  # 14.2 kg cylinder
    "waste_kg_per_kg": 0.45,
    "order_kg_per_parcel": 1.5,   # online shopping delivery + packaging
}
DIET_KG_PER_MONTH = {"vegan": 70, "vegetarian": 100, "eggetarian": 125, "non_veg": 190}
DIET_ORDER = ["non_veg", "eggetarian", "vegetarian", "vegan"]

INDIA_AVG_MONTHLY = 158    # ~1.9 t CO2 per person per year
WORLD_AVG_MONTHLY = 390    # ~4.7 t CO2 per person per year
TARGET_MONTHLY = 167       # ~2 t/year, in line with 1.5C-compatible pathways

FEATURES = ["household_size", "electricity_kwh", "car_km", "bike_km", "bus_km",
            "train_km", "flight_km", "lpg_cylinders", "diet", "waste_kg_week",
            "recycles", "online_orders"]

DEFAULTS = {"household_size": 4, "electricity_kwh": 250, "car_km": 300, "bike_km": 100,
            "bus_km": 60, "train_km": 40, "flight_km": 100, "lpg_cylinders": 1.0,
            "diet": "non_veg", "waste_kg_week": 7, "recycles": 0, "online_orders": 6}


def breakdown(d):
    """Deterministic per-person monthly kg CO2 by category."""
    f, n = FACTORS, max(1, float(d["household_size"]))
    waste = float(d["waste_kg_week"]) * 4.3 * f["waste_kg_per_kg"] * (0.6 if int(d["recycles"]) else 1.0)
    return {
        "Electricity": float(d["electricity_kwh"]) * f["electricity_kg_per_kwh"] / n,
        "Transport": float(d["car_km"]) * f["car_kg_per_km"] + float(d["bike_km"]) * f["bike_kg_per_km"]
                     + float(d["bus_km"]) * f["bus_kg_per_km"] + float(d["train_km"]) * f["train_kg_per_km"],
        "Flights": float(d["flight_km"]) * f["flight_kg_per_km"],
        "Cooking (LPG)": float(d["lpg_cylinders"]) * f["lpg_kg_per_cylinder"] / n,
        "Diet": DIET_KG_PER_MONTH[d["diet"]],
        "Waste": waste / n,
        "Shopping": float(d["online_orders"]) * f["order_kg_per_parcel"],
    }
