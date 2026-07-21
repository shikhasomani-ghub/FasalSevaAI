from fastapi import APIRouter
from datetime import datetime
from models.model_loader import spoilage_regressor, spoilage_classifier, price_model, le_crop_v2, le_state_v2
from config.constants import CROP_ENCODING, RISK_DECODE
from schemas import SpoilageInput, PriceInput, BestDayInput

router = APIRouter(prefix="/predict", tags=["prediction"])

def predict_price_safe(crop: str, state: str, current_price: float, month: int, week: int, target_days: int) -> float:
    """Safely predict price using ML model with fallback"""
    try:
        crop_enc = int(le_crop_v2.transform([crop])[0]) if crop in le_crop_v2.classes_ else 0
        state_enc = int(le_state_v2.transform([state])[0]) if state in le_state_v2.classes_ else 0
        X = [[crop_enc, state_enc, current_price, month, week, target_days]]
        return round(float(price_model.predict(X)[0]), 2)
    except Exception:
        return round(current_price * 1.05, 2)  # Fallback: 5% increase

@router.post("/spoilage")
def predict_spoilage(data: SpoilageInput):
    """Predict spoilage risk and days remaining for a crop"""
    crop_enc = CROP_ENCODING.get(data.crop, 1)
    X = [[crop_enc, data.temp, data.humidity, data.days_stored]]

    days_remaining = float(spoilage_regressor.predict(X)[0])
    days_remaining = round(max(0, days_remaining), 1)

    risk_enc = int(spoilage_classifier.predict(X)[0])
    risk_level = RISK_DECODE.get(risk_enc, 'Green')

    return {
        "days_remaining": days_remaining,
        "risk_level": risk_level
    }

@router.post("/price")
def predict_price(data: PriceInput):
    """Predict price trends for next N days"""
    daily_prices = []
    for day in range(1, data.target_days + 1):
        price_for_day = predict_price_safe(
            data.crop, data.state,
            data.current_price,
            data.month, data.week,
            day
        )
        daily_prices.append({
            "day": day,
            "price": price_for_day
        })

    predicted = daily_prices[-1]["price"] if daily_prices else data.current_price
    gain = round(predicted - data.current_price, 2)
    trend = "📈 Rising" if gain > 0 else "📉 Falling"

    return {
        "current_price": data.current_price,
        "predicted_price": predicted,
        "target_days": data.target_days,
        "trend": trend,
        "expected_gain": gain,
        "daily_prices": daily_prices
    }

@router.post("/best-selling-day")
def best_selling_day(data: BestDayInput):
    """Calculate the best day to sell for maximum profit"""
    now = datetime.now()
    month = now.month
    week = int(now.strftime("%W"))

    spoilage_days = max(1, int(data.days_remaining))
    daily_results = []

    for day in range(1, spoilage_days + 1):
        predicted_price = predict_price_safe(
            data.crop, data.state,
            data.current_price,
            month, week, day
        )
        crates = max(1, data.quantity_kg / 50)
        storage_cost = round(crates * day * 2, 2)
        revenue = round(data.quantity_kg * (predicted_price / 100), 2)
        profit = round(revenue - storage_cost - 200, 2)

        daily_results.append({
            "day": day,
            "predicted_price": predicted_price,
            "storage_cost": storage_cost,
            "revenue": revenue,
            "net_profit": profit
        })

    best = max(daily_results, key=lambda x: x['net_profit'])
    sell_today = round(data.quantity_kg * (data.current_price / 100) - 200, 2)
    industry = round(data.quantity_kg * 3.5 - 100, 2)

    overall_best = max(
        [("store", best['net_profit']),
         ("today", sell_today),
         ("industry", industry)],
        key=lambda x: x[1]
    )[0]

    return {
        "spoilage_days": spoilage_days,
        "best_selling_day": best['day'],
        "best_price": best['predicted_price'],
        "best_profit": best['net_profit'],
        "sell_today_profit": sell_today,
        "industry_profit": industry,
        "overall_best": overall_best,
        "daily_breakdown": daily_results
    }
