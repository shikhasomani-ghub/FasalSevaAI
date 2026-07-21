from fastapi import APIRouter
import requests
from config.settings import DATAGOV_API_KEY
from config.constants import FALLBACK_PRICES

router = APIRouter(tags=["price"])

@router.get("/current-price")
async def get_current_price(crop: str, state: str, district: str = ""):
    """Fetch current market price from AgMarknet"""
    try:
        url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
        params = {
            "api-key": DATAGOV_API_KEY,
            "format": "json",
            "filters[commodity]": crop,
            "filters[state.keyword]": state,
            "limit": 5
        }
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        r = requests.get(url, params=params, headers=headers, timeout=5)
        records = r.json().get("records", [])

        # Try without state if empty
        if not records:
            params2 = {"api-key": DATAGOV_API_KEY, "format": "json",
                       "filters[commodity]": crop, "limit": 5}
            r = requests.get(url, params=params2, headers=headers, timeout=5)
            records = r.json().get("records", [])

        if records:
            latest = records[0]
            price = float(latest.get("modal_price") or latest.get("Modal_x0020_Price") or 0)
            return {
                "found": price > 0, "current_price": price,
                "market": latest.get("market", ""), "date": latest.get("arrival_date", ""),
                "source": "Agmarknet"
            }
    except Exception:
        pass

    # Fallback prices
    fallback = FALLBACK_PRICES.get(crop, 1000)
    return {
        "found": True,
        "current_price": fallback,
        "source": "Seasonal average (Agmarknet unavailable)",
        "is_fallback": True
    }
