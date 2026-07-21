from fastapi import APIRouter, Query
from utils.geolocation import haversine, search_osm_cold_storage, search_osm_mandi
from utils.database import get_verified_storages, get_all_storages, register_storage as db_register_storage
from config.constants import MP_MANDIS, FOOD_INDUSTRIES
from schemas import ColdStorageRegister

router = APIRouter(tags=["storage"])

@router.get("/storage")
def get_storage(lat: float = Query(...), lng: float = Query(...)):
    """Get nearby verified cold storages and OSM results"""
    # SOURCE 1: Our verified SQLite partners
    verified_storages = get_verified_storages()
    verified = []
    for s in verified_storages:
        dist = haversine(lat, lng, s['lat'], s['lng'])
        verified.append({
            "name": s['name'],
            "owner_name": s['owner_name'],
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
    verified.sort(key=lambda x: x['distance_km'])

    # SOURCE 2: OpenStreetMap real nearby storages
    osm_results = search_osm_cold_storage(lat, lng)

    # Remove OSM duplicates that match verified partner names
    verified_names = {v['name'].lower() for v in verified}
    osm_filtered = [
        o for o in osm_results
        if o['name'].lower() not in verified_names
    ]

    # MERGE: Verified first (nearest 3) + OSM nearby (nearest 3)
    final = verified[:3] + osm_filtered[:3]

    return {
        "verified_count": len(verified),
        "osm_count": len(osm_filtered),
        "results": final
    }

@router.post("/storage/register")
def register_storage(data: ColdStorageRegister):
    """Register a new cold storage (pending verification)"""
    storage_id = db_register_storage(
        data.name, data.owner_name, data.lat, data.lng,
        data.address, data.phone, data.price_per_crate_day,
        data.capacity_crates, data.available_crates
    )
    return {"message": "Registration successful. Verification pending.", "id": storage_id}

@router.get("/storage/all")
def get_all_storages_endpoint():
    """Get all registered storages"""
    storages = get_all_storages()
    return {"storages": storages}

@router.get("/mandi")
def get_mandi(lat: float = Query(...), lng: float = Query(...)):
    """Get nearby mandis from OSM or static fallback"""
    # Try OSM first
    osm = search_osm_mandi(lat, lng)

    # Build static fallback with distance
    static = []
    for m in MP_MANDIS:
        dist = haversine(lat, lng, m['lat'], m['lng'])
        static.append({
            "name": m['name'],
            "address": m['address'],
            "distance_km": round(dist, 1),
            "maps_link": f"https://www.google.com/maps?q={m['lat']},{m['lng']}"
        })
    static.sort(key=lambda x: x['distance_km'])

    # OSM results first if available, else static
    final = osm[:3] if osm else static[:3]
    return {"results": final}

@router.get("/industry")
def get_industry(lat: float = Query(...), lng: float = Query(...)):
    """Get nearby food processing industries"""
    results = []
    for i in FOOD_INDUSTRIES:
        dist = haversine(lat, lng, i['lat'], i['lng'])
        results.append({
            "name": i['name'],
            "address": i['address'],
            "accepts": i['accepts'],
            "bulk_rate": i['rate'],
            "distance_km": dist,
            "maps_link": f"https://www.google.com/maps?q={i['lat']},{i['lng']}"
        })
    results.sort(key=lambda x: x['distance_km'])
    return {"results": results[:3]}
