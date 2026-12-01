import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app


def test_analyse_returns_total_and_recs():
    c = app.test_client()
    r = c.post("/api/analyse", json={"car_km": 500, "diet": "non_veg"}).get_json()
    assert r["total_kg"] > 0 and len(r["recommendations"]) > 0


def test_more_driving_means_more_co2():
    c = app.test_client()
    lo = c.post("/api/analyse", json={"car_km": 50}).get_json()["total_kg"]
    hi = c.post("/api/analyse", json={"car_km": 900}).get_json()["total_kg"]
    assert hi > lo


def test_chat_reply():
    c = app.test_client()
    assert "solar" in c.post("/api/chat", json={"message": "tell me about rooftop solar"}).get_json()["reply"].lower()
