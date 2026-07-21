GOVT_SCHEMES = [
    {
        "name": "PM-KISAN Samman Nidhi",
        "hindi_name": "पीएम किसान सम्मान निधि",
        "benefit": "₹6,000 per year directly to bank account in 3 installments",
        "hindi_benefit": "साल में ₹6,000 सीधे बैंक खाते में — तीन किस्तों में",
        "eligibility": "Small and marginal landholding farmers",
        "apply_url": "https://pmkisan.gov.in",
        "tags": ["all_farmers", "small_farmer"]
    },
    {
        "name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
        "hindi_name": "प्रधानमंत्री फसल बीमा योजना",
        "benefit": "Crop insurance — pay only 2% premium, government pays rest",
        "hindi_benefit": "फसल का बीमा — सिर्फ 2% प्रीमियम, बाकी सरकार देती है",
        "eligibility": "All farmers growing notified crops",
        "apply_url": "https://pmfby.gov.in",
        "tags": ["high_spoilage_risk", "red_risk", "yellow_risk", "all_farmers"]
    },
    {
        "name": "Kisan Credit Card (KCC)",
        "hindi_name": "किसान क्रेडिट कार्ड",
        "benefit": "Up to ₹3 lakh credit at just 4% interest for farming needs",
        "hindi_benefit": "खेती के लिए ₹3 लाख तक कर्ज — सिर्फ 4% ब्याज पर",
        "eligibility": "All farmers including sharecroppers and tenant farmers",
        "apply_url": "Nearest nationalized bank or cooperative bank",
        "tags": ["all_farmers", "needs_storage_finance", "small_farmer"]
    },
    {
        "name": "Agricultural Infrastructure Fund (AIF)",
        "hindi_name": "कृषि अवसंरचना कोष",
        "benefit": "Subsidized loan for cold storage, warehouse at 3% interest subsidy",
        "hindi_benefit": "कोल्ड स्टोरेज और गोदाम बनाने के लिए 3% ब्याज सब्सिडी पर कर्ज",
        "eligibility": "Farmers, FPOs, cooperatives, agri-entrepreneurs",
        "apply_url": "https://agriinfra.dac.gov.in",
        "tags": ["needs_cold_storage", "large_quantity", "needs_storage_finance"]
    },
    {
        "name": "e-NAM (National Agriculture Market)",
        "hindi_name": "ई-नाम राष्ट्रीय कृषि बाजार",
        "benefit": "Sell crop online to buyers across India — better price, no middlemen",
        "hindi_benefit": "पूरे भारत में ऑनलाइन फसल बेचें — बेहतर दाम, बिचौलिए नहीं",
        "eligibility": "All farmers in e-NAM registered mandis",
        "apply_url": "https://enam.gov.in",
        "tags": ["all_farmers", "low_mandi_price", "option1_best"]
    },
    {
        "name": "PM Kisan Sampada Yojana",
        "hindi_name": "पीएम किसान संपदा योजना",
        "benefit": "Government subsidy for cold chain and food processing infrastructure",
        "hindi_benefit": "कोल्ड चेन और फूड प्रोसेसिंग के लिए सरकारी सब्सिडी",
        "eligibility": "Farmers and agri-entrepreneurs",
        "apply_url": "https://mofpi.gov.in",
        "tags": ["needs_cold_storage", "food_processing", "option3_best"]
    },
    {
        "name": "Soil Health Card Scheme",
        "hindi_name": "मृदा स्वास्थ्य कार्ड योजना",
        "benefit": "Free soil test every 2 years with fertilizer recommendations",
        "hindi_benefit": "हर 2 साल में मुफ्त मिट्टी जांच और खाद की सलाह",
        "eligibility": "All farmers",
        "apply_url": "https://soilhealth.dac.gov.in",
        "tags": ["all_farmers"]
    },
    {
        "name": "PM-KMY (Kisan Maan-Dhan Yojana)",
        "hindi_name": "पीएम किसान मानधन योजना",
        "benefit": "₹3,000/month pension after age 60 for small farmers",
        "hindi_benefit": "60 साल की उम्र के बाद ₹3,000 प्रति माह पेंशन",
        "eligibility": "Small/marginal farmers aged 18-40 years",
        "apply_url": "https://pmkmy.gov.in",
        "tags": ["small_farmer", "all_farmers"]
    }
]

def suggest_schemes(risk_level: str, days_remaining: float,
                    quantity_kg: float, best_option: str,
                    current_price: float, predicted_price: float) -> list:
    """Suggest government schemes based on farmer's situation"""
    tags = ["all_farmers", "small_farmer"]

    if risk_level == "Red":
        tags += ["high_spoilage_risk", "red_risk"]
    elif risk_level == "Yellow":
        tags += ["high_spoilage_risk", "yellow_risk"]

    if quantity_kg > 200:
        tags.append("large_quantity")

    if best_option == "option2":
        tags += ["needs_cold_storage", "needs_storage_finance"]

    if best_option == "option3":
        tags += ["food_processing", "option3_best"]

    if best_option == "option1":
        tags.append("option1_best")

    if current_price < predicted_price * 0.8:
        tags.append("low_mandi_price")

    seen = set()
    result = []
    for scheme in GOVT_SCHEMES:
        if any(t in scheme["tags"] for t in tags):
            if scheme["name"] not in seen:
                seen.add(scheme["name"])
                result.append(scheme)

    return result[:4]
