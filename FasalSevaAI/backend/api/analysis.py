from fastapi import APIRouter
from datetime import datetime
from groq import Groq
from models.model_loader import spoilage_regressor, spoilage_classifier, price_model, le_crop_v2, le_state_v2
from config.settings import GROQ_API_KEY
from config.constants import CROP_ENCODING, RISK_DECODE
from utils.database import get_verified_storages
from utils.geolocation import haversine
from utils.schemes import suggest_schemes
from schemas import AnalyzeInput

router = APIRouter(tags=["analysis"])
groq_client = Groq(api_key=GROQ_API_KEY)

def predict_price_safe(crop: str, state: str, current_price: float, month: int, week: int, target_days: int) -> float:
    """Safely predict price using ML model with fallback"""
    try:
        crop_enc = int(le_crop_v2.transform([crop])[0]) if crop in le_crop_v2.classes_ else 0
        state_enc = int(le_state_v2.transform([state])[0]) if state in le_state_v2.classes_ else 0
        X = [[crop_enc, state_enc, current_price, month, week, target_days]]
        return round(float(price_model.predict(X)[0]), 2)
    except Exception:
        return round(current_price * 1.05, 2)  # Fallback: 5% increase

@router.post("/analyze")
async def analyze(data: AnalyzeInput):
    """Comprehensive analysis combining spoilage, price, storage, and recommendations"""
    now = datetime.now()
    month = now.month
    week = int(now.strftime("%W"))

    # STEP 1 — Spoilage (fast, local model)
    crop_enc = CROP_ENCODING.get(data.crop, 1)
    X_spoil = [[crop_enc, data.temp, data.humidity, data.days_stored]]
    days_remaining = float(spoilage_regressor.predict(X_spoil)[0])
    days_remaining = round(max(0.5, days_remaining), 1)
    risk_enc = int(spoilage_classifier.predict(X_spoil)[0])
    risk_level = RISK_DECODE.get(risk_enc, 'Green')
    storage_viable = days_remaining > 2

    # STEP 2 — Price for each day (fast, local model)
    spoilage_days = max(1, int(days_remaining))
    daily_results = []
    for day in range(1, spoilage_days + 1):
        pred_price = predict_price_safe(data.crop, data.state, data.current_price, month, week, day)
        crates = max(1, data.quantity_kg / 50)
        storage_cost = round(crates * day * 2, 2)
        revenue = round(data.quantity_kg * (pred_price / 100), 2)
        net_profit = round(revenue - storage_cost - 200, 2)
        daily_results.append({"day": day, "predicted_price": pred_price,
                               "storage_cost": storage_cost, "revenue": revenue,
                               "net_profit": net_profit})

    best_day = max(daily_results, key=lambda x: x['net_profit'])
    price_15 = predict_price_safe(data.crop, data.state, data.current_price, month, week, 15)

    # STEP 3 — SQLite only (NO OSM call — too slow)
    storages_data = get_verified_storages()
    storages = []
    for s in storages_data:
        dist = haversine(data.farmer_lat, data.farmer_lng, s['lat'], s['lng'])
        storages.append({
            "name": s['name'],
            "address": s['address'],
            "phone": s['phone'],
            "price_per_crate_day": s['price_per_crate_day'],
            "available_crates": s['available_crates'],
            "distance_km": round(dist, 1),
            "transport_cost": round(dist * 15, 0),
            "verified": True,
            "badge": "✅ Verified Partner",
            "maps_link": f"https://www.google.com/maps?q={s['lat']},{s['lng']}"
        })
    storages.sort(key=lambda x: x['distance_km'])
    nearest = storages[0] if storages else None

    # STEP 4 — Profit Calculator
    crates = max(1, data.quantity_kg / 50)
    rev1 = round(data.quantity_kg * (data.current_price / 100), 2)
    profit1 = round(rev1 - 200, 2)

    if storage_viable and nearest:
        transport_to_storage = nearest['transport_cost']
        storage_cost_real = round(crates * best_day['day'] * nearest['price_per_crate_day'], 2)
        rev2 = round(data.quantity_kg * (best_day['predicted_price'] / 100), 2)
        profit2 = round(rev2 - storage_cost_real - transport_to_storage - 200, 2)
    else:
        profit2 = -99999
        storage_cost_real = transport_to_storage = rev2 = 0

    rev3 = round(data.quantity_kg * 3.5, 2)
    profit3 = round(rev3 - 100, 2)

    profits = {"option1": profit1, "option2": profit2, "option3": profit3}
    best_option = max(profits, key=profits.get)

    # STEP 5 — Schemes (instant, no API)
    schemes = suggest_schemes(risk_level, days_remaining,
                              data.quantity_kg, best_option,
                              data.current_price, best_day['predicted_price'])

    # STEP 6 — Groq explanation (with 10s timeout)
    best_labels = {
        "option1": f"aaj mandi mein ₹{profit1:.0f} mein bechna",
        "option2": f"{best_day['day']} din cold storage mein rakhke ₹{profit2:.0f} kamana",
        "option3": f"food industry ko ₹{profit3:.0f} mein bechna"
    }
    try:
        response = groq_client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[{"role": "user", "content": f"""
Tu FasalSeva ka AI expert hai. Simple Hindi mein 4 sentences mein samjhao.
Fasal: {data.crop}, {data.quantity_kg}kg, {data.temp}°C
Sthiti: {risk_level} — {days_remaining} din safe
Aaj bhav: ₹{data.current_price}/q, Best din: Day {best_day['day']} @ ₹{best_day['predicted_price']}/q
Options: Aaj=₹{profit1:.0f}, Store=₹{profit2:.0f}, Industry=₹{profit3:.0f}
Best: {best_labels[best_option]}
{'Nearest: ' + nearest['name'] + ' ' + str(nearest['distance_km']) + 'km' if nearest else ''}
Exact rupaye batao. Warm Hindi. 4 sentences max."""}],
            max_tokens=250,
            timeout=10
        )
        explanation = response.choices[0].message.content.strip()
    except Exception:
        explanation = f"Aapki {data.crop} {days_remaining} din safe hai. {best_labels[best_option]} sabse accha hai."

    return {
        "crop": data.crop, "quantity_kg": data.quantity_kg,
        "spoilage": {"days_remaining": days_remaining, "risk_level": risk_level, "storage_viable": storage_viable},
        "price": {"today": data.current_price, "after_15_days": price_15,
                  "trend": "↑ Rising" if price_15 > data.current_price else "↓ Falling",
                  "gain_15_days": round(price_15 - data.current_price, 2)},
        "best_selling_day": {"day": best_day['day'], "predicted_price": best_day['predicted_price'],
                             "net_profit": best_day['net_profit'], "storage_cost": best_day['storage_cost'],
                             "revenue": best_day['revenue']},
        "daily_breakdown": daily_results,
        "options": {
            "option1": {"action": "Sell Today at Mandi", "hindi": "आज मंडी में बेचें",
                        "revenue": rev1, "transport": 200, "net_profit": profit1},
            "option2": {"action": f"Store {best_day['day']} days → Sell", "hindi": f"{best_day['day']} दिन स्टोर करके बेचें",
                        "storage_days": best_day['day'], "storage_cost": storage_cost_real,
                        "transport_to_storage": transport_to_storage, "revenue": rev2,
                        "net_profit": profit2, "viable": storage_viable, "best_storage": nearest},
            "option3": {"action": "Sell to Food Industry", "hindi": "फूड इंडस्ट्री को बेचें",
                        "bulk_rate": "₹3.5/kg", "revenue": rev3, "transport": 100, "net_profit": profit3}
        },
        "best_option": best_option,
        "best_option_profit": profits[best_option],
        "explanation": explanation,
        "govt_schemes": schemes,
        "nearby_storage": storages[:3],
        "created_at": now.isoformat()
    }
