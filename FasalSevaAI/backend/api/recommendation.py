from fastapi import APIRouter
from groq import Groq
from config.settings import GROQ_API_KEY
from utils.database import get_verified_storages
from utils.geolocation import haversine
from schemas import RecommendInput, ExplainInput

router = APIRouter(tags=["recommendation"])
groq_client = Groq(api_key=GROQ_API_KEY)

@router.post("/recommend")
def recommend(data: RecommendInput):
    """Get profit recommendations for different selling options"""
    qty = data.quantity_kg
    crates = max(1, qty / 50)
    storage_days = int(min(data.days_remaining, 15))

    # Get verified storages and calculate profits
    storages = get_verified_storages()
    best_storage = None
    best_storage_profit = -999999
    all_storage_options = []

    for storage in storages:
        dist = haversine(data.farmer_lat, data.farmer_lng, storage['lat'], storage['lng'])
        transport_to_storage = round(dist * 15, 0)
        price_per_crate_day = storage['price_per_crate_day']
        storage_cost = round(crates * storage_days * price_per_crate_day, 2)
        revenue = round(qty * (data.predicted_price / 100), 2)
        transport_to_mandi = 200
        net_profit = round(revenue - storage_cost - transport_to_storage - transport_to_mandi, 2)

        storage_option = {
            "storage_name": storage['name'],
            "distance_km": dist,
            "transport_to_storage": transport_to_storage,
            "price_per_crate_day": price_per_crate_day,
            "storage_cost": storage_cost,
            "storage_days": storage_days,
            "revenue": revenue,
            "net_profit": net_profit,
            "phone": storage['phone'],
            "address": storage['address']
        }
        all_storage_options.append(storage_option)

        if net_profit > best_storage_profit:
            best_storage_profit = net_profit
            best_storage = storage_option

    # Sort storage options by profit (descending)
    all_storage_options.sort(key=lambda x: x['net_profit'], reverse=True)

    # Option 1 — Sell Today
    revenue1 = round(qty * (data.current_price / 100), 2)
    profit1 = round(revenue1 - data.transport_cost, 2)

    # Option 2 — Best cold storage
    profit2 = best_storage['net_profit'] if best_storage else 0

    # Option 3 — Food Industry
    revenue3 = round(qty * 3.5, 2)
    profit3 = round(revenue3 - (data.transport_cost * 0.5), 2)

    profits = {"option1": profit1, "option2": profit2, "option3": profit3}
    best = max(profits, key=profits.get)

    return {
        "option1": {
            "action": "Sell Today at Mandi",
            "revenue": revenue1,
            "transport": data.transport_cost,
            "net_profit": profit1
        },
        "option2": {
            "action": f"Store at {best_storage['storage_name']} ({best_storage['distance_km']}km)" if best_storage else "No storage available",
            "storage_name": best_storage['storage_name'] if best_storage else None,
            "storage_days": storage_days,
            "storage_cost": best_storage['storage_cost'] if best_storage else 0,
            "transport_to_storage": best_storage['transport_to_storage'] if best_storage else 0,
            "distance_km": best_storage['distance_km'] if best_storage else 0,
            "revenue": best_storage['revenue'] if best_storage else 0,
            "net_profit": profit2,
            "phone": best_storage['phone'] if best_storage else None,
            "address": best_storage['address'] if best_storage else None,
            "all_storage_options": all_storage_options[:3]
        },
        "option3": {
            "action": "Sell to Food Industry",
            "bulk_rate": "₹3.5/kg",
            "revenue": revenue3,
            "transport": round(data.transport_cost * 0.5, 2),
            "net_profit": profit3
        },
        "best_option": best,
        "best_option_profit": profits[best]
    }

@router.post("/explain")
def explain(data: ExplainInput):
    """Generate bilingual explanation of the best selling option"""
    best_label = {
        "option1": "aaj mandi mein bechna",
        "option2": "cold storage mein rakhna",
        "option3": "food industry ko bechna"
    }.get(data.best_option, "aaj bechna")
    best_profit = max(data.option1_profit, data.option2_profit, data.option3_profit)

    if data.language == "en":
        prompt = (
            f"You are FasalSeva's AI assistant helping an Indian farmer make the best decision for their harvest.\n\n"
            f"Situation:\n"
            f"- Crop: {data.crop}, Quantity: {data.quantity_kg}kg\n"
            f"- Storage temp: {data.temp}°C, Status: {data.risk_level} — {data.days_remaining} days safe\n"
            f"- Today's price: Rs.{data.current_price}/quintal, Predicted (15 days): Rs.{data.predicted_price}/quintal\n"
            f"- Sell today profit: Rs.{data.option1_profit}\n"
            f"- Store and sell profit: Rs.{data.option2_profit} (after {data.storage_days} days)\n"
            f"- Food industry profit: Rs.{data.option3_profit}\n\n"
            f"Give 3-4 warm, simple sentences:\n"
            f"1. Current crop status\n"
            f"2. Best option and why\n"
            f"3. Exact profit in rupees\n"
            f"4. Encouraging note if crop is at risk\n\n"
            f"Keep it warm, simple, and specific with numbers."
        )
    else:
        prompt = (
            f"Tu FasalSeva ka AI assistant hai. Tu ek samajhdar gaon ka bada bhai hai jo kisan bhai/behen ko "
            f"seedhi, pyaar bhari, aur asaan Hindi mein salah deta hai.\n\n"
            f"Kisan ki situation:\n"
            f"- Fasal: {data.crop}\n"
            f"- Matra: {data.quantity_kg} kg\n"
            f"- Storage temperature: {data.temp}°C\n"
            f"- Fasal ki sthiti: {data.risk_level} — {data.days_remaining} din aur surakshit hai\n"
            f"- Aaj ka mandi bhav: Rs.{data.current_price} per quintal\n"
            f"- 15 din baad predicted bhav: Rs.{data.predicted_price} per quintal\n\n"
            f"Teen options ka net faida:\n"
            f"- Aaj mandi mein becho: Rs.{data.option1_profit}\n"
            f"- Cold storage mein rakho ({data.storage_days} din): Rs.{data.option2_profit}\n"
            f"- Food industry ko becho: Rs.{data.option3_profit}\n\n"
            f"Sabse accha option: {best_label} jisme Rs.{best_profit:.0f} ka faida hai\n\n"
            f"Ab kisan ko 3-4 simple sentences mein samjhao:\n"
            f"1. Pehle unki fasal ki sthiti batao (ghabraao mat, seedha batao)\n"
            f"2. Phir sabse accha option batao aur kyun\n"
            f"3. Exact rupaye ka faida batao\n"
            f"4. Ek chhoti si himmat wali baat kaho agar fasal kharab hone wali ho\n\n"
            f"Rules:\n"
            f"- Bilkul simple Hindi — gaon ka kisan samjhe\n"
            f"- Aap use karo, respect ke saath\n"
            f"- Numbers zaroor batao\n"
            f"- 4 sentences se zyada mat likho\n"
            f"- Warm aur helpful tone rakho"
        )

    try:
        response = groq_client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.7
        )
        explanation = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Groq error: {e}")
        if data.language == "en":
            explanation = (f"Your {data.crop} crop is safe for {data.days_remaining} more days. "
                           f"The best option gives you a profit of Rs.{best_profit:.0f}. "
                           f"Act at the right time and earn well!")
        else:
            explanation = (f"Aapki {data.crop} ki fasal {data.days_remaining} din aur surakshit hai. "
                           f"Sabse achha vikalp chunkar aap Rs.{best_profit:.0f} kama sakte hain. "
                           f"Himmat rakhen, sahi faisla karen!")

    return {"explanation": explanation}

@router.post("/voice-explain")
def voice_explain(data: ExplainInput):
    """Get voice-friendly explanation (same as explain but formatted for TTS)"""
    result = explain(data)
    text = result["explanation"]
    text = text.replace("Rs.", "rupaye ").replace("%", " pratishat")
    return {"text": text, "language": data.language}
