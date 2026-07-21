# FasalSeva Backend - Modular Architecture

## Project Structure

```
backend/
├── main.py                 # FastAPI app initialization and router setup
├── schemas.py              # Pydantic models for API request/response validation
├── requirements.txt        # Python dependencies
├── runtime.txt            # Python runtime version
│
├── config/                # Configuration and settings
│   ├── __init__.py
│   ├── settings.py        # API keys, paths, environment variables
│   └── constants.py       # Static data (crops, prices, schemes, mandis, industries)
│
├── models/                # ML model loading and utilities
│   ├── __init__.py
│   └── model_loader.py    # Load and patch XGBoost models
│
├── utils/                 # Helper utilities
│   ├── __init__.py
│   ├── geolocation.py     # Haversine distance, OSM API calls
│   ├── schemes.py         # Government schemes data and suggestion logic
│   └── database.py        # SQLite cold storage database operations
│
├── api/                   # API endpoints organized by feature
│   ├── __init__.py
│   ├── prediction.py      # POST /predict/spoilage, /predict/price, /predict/best-selling-day
│   ├── analysis.py        # POST /analyze (comprehensive analysis)
│   ├── recommendation.py  # POST /recommend, /explain, /voice-explain
│   ├── storage.py         # GET/POST /storage, /storage/all, /storage/register, /mandi, /industry
│   ├── chat.py            # POST /chat (n8n webhook)
│   ├── price.py           # GET /current-price (Agmarknet API)
│   └── weather.py         # GET /weather-storage (Open-Meteo API)
│
├── auth/                  # Authentication (existing module)
│   ├── __init__.py
│   ├── routes.py
│   ├── service.py
│   ├── jwt_service.py
│   ├── otp_service.py
│   ├── schemas.py
│   └── repository.py
│
└── sms/                   # SMS service (existing module)
    ├── __init__.py
    ├── sms_service.py
    ├── device_service.py
    └── firebase.py
```

## API Organization

### Prediction APIs (`api/prediction.py`)
- `POST /predict/spoilage` - Predict spoilage risk and days remaining
- `POST /predict/price` - Predict price trends for N days
- `POST /predict/best-selling-day` - Calculate optimal selling day for maximum profit

### Analysis APIs (`api/analysis.py`)
- `POST /analyze` - Comprehensive analysis combining spoilage, price, storage, and recommendations

### Recommendation APIs (`api/recommendation.py`)
- `POST /recommend` - Calculate profit for 3 options (sell today/storage/industry)
- `POST /explain` - Generate bilingual explanation of recommendations
- `POST /voice-explain` - Get voice-friendly explanation

### Storage APIs (`api/storage.py`)
- `GET /storage` - Find nearby cold storages (verified + OSM)
- `POST /storage/register` - Register new cold storage
- `GET /storage/all` - Get all registered storages
- `GET /mandi` - Find nearby mandis (OSM or static fallback)
- `GET /industry` - Find nearby food processing industries

### Chat API (`api/chat.py`)
- `POST /chat` - Chat endpoint with n8n webhook integration

### Price API (`api/price.py`)
- `GET /current-price` - Fetch current market price from AgMarknet

### Weather API (`api/weather.py`)
- `GET /weather-storage` - Get weather with storage standardization

## Adding a New API Endpoint

1. **Create a new file** in `api/` folder (e.g., `api/forecasting.py`)
2. **Create a router**:
   ```python
   from fastapi import APIRouter
   router = APIRouter(prefix="/forecast", tags=["forecasting"])
   
   @router.post("/crops")
   def forecast_crops(data: YourSchema):
       # Your logic
       return {"result": ...}
   ```
3. **Add Pydantic schema** to `schemas.py`
4. **Import in `main.py`** and include the router:
   ```python
   from api import forecasting
   app.include_router(forecasting.router)
   ```

## Configuration Management

- **API Keys**: Stored in `.env` file, loaded in `config/settings.py`
- **Static Data**: Constants stored in `config/constants.py` (crops, prices, schemes, etc.)
- **CORS Origins**: Defined in `config/settings.py`
- **Database Path**: SQLite DB in temp directory, initialized in `utils/database.py`

## Key Dependencies

- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **pydantic** - Data validation
- **xgboost** - ML models for spoilage/price prediction
- **scikit-learn** - ML utilities
- **groq** - LLM API for explanations
- **requests** - HTTP calls (Agmarknet, OpenStreetMap, Open-Meteo)
- **joblib** - Model serialization

## Running the Server

```bash
# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies (if not already done)
pip install -r requirements.txt

# Run with auto-reload
uvicorn main:app --reload

# Run on specific port
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Database

- **Cold Storage DB**: SQLite in temp directory (`cold_storage.db`)
- **Verified Storages**: Pre-loaded from `config/constants.py`
- **Registration**: New storages can be registered via `/storage/register` (pending verification)

## Utility Modules

### `geolocation.py`
- `haversine()` - Calculate distance between coordinates
- `search_osm_cold_storage()` - Query OpenStreetMap for cold storages
- `search_osm_mandi()` - Query OpenStreetMap for mandis

### `schemes.py`
- `GOVT_SCHEMES` - List of government schemes with benefits and eligibility
- `suggest_schemes()` - Recommend schemes based on farmer's situation

### `database.py`
- `init_db()` - Initialize SQLite database with cold storages table
- `get_verified_storages()` - Fetch only verified storages
- `get_all_storages()` - Fetch all storages
- `register_storage()` - Register new cold storage

### `model_loader.py`
- Loads all ML models (spoilage regressor, classifier, price model)
- Handles XGBoost patching for version compatibility

## Error Handling

- All API endpoints have fallback values/error responses
- Missing API keys gracefully fall back to default values
- OSM queries fail gracefully with static data fallback
- Groq API timeouts use pre-generated explanations
