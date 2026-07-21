# Crop Encoding
CROP_ENCODING = {
    'Tomato': 1, 'Potato': 2, 'Onion': 3, 'Banana': 4,
    'Mango': 5, 'Cauliflower': 6, 'Cabbage': 7, 'Spinach': 8,
    'Grapes': 9, 'Guava': 10, 'Carrot': 11, 'Brinjal': 12,
    'Wheat': 13, 'Rice': 14
}

# Risk Level Decoding
RISK_DECODE = {0: 'Red', 1: 'Green', 2: 'Yellow'}

# Fallback Prices (seasonal averages)
FALLBACK_PRICES = {
    "Tomato": 1200, "Potato": 800, "Onion": 1500,
    "Banana": 2000, "Mango": 3000, "Cauliflower": 1000,
    "Cabbage": 600, "Spinach": 800, "Grapes": 4000,
    "Guava": 1500, "Carrot": 900, "Brinjal": 700, "Wheat": 2400, "Rice": 2800
}

# Static MP Mandis
MP_MANDIS = [
    {"name": "Indore Krishi Upaj Mandi", "lat": 22.7196, "lng": 75.8577, "address": "Choithram Mandi, Indore"},
    {"name": "Dewas APMC Mandi", "lat": 22.9676, "lng": 76.0534, "address": "Dewas, MP"},
    {"name": "Ujjain Mandi Samiti", "lat": 23.1793, "lng": 75.7849, "address": "Ujjain, MP"},
    {"name": "Shajapur Krishi Mandi", "lat": 23.4273, "lng": 76.2716, "address": "Shajapur, MP"},
    {"name": "Bhopal Karond Mandi", "lat": 23.2599, "lng": 77.4126, "address": "Karond, Bhopal"},
    {"name": "Ratlam Mandi Samiti", "lat": 23.3315, "lng": 75.0367, "address": "Ratlam, MP"},
    {"name": "Mandsaur Krishi Mandi", "lat": 24.0700, "lng": 75.0700, "address": "Mandsaur, MP"},
]

# Food Industries
FOOD_INDUSTRIES = [
    {"name": "Hindustan Tomato Products", "lat": 22.6500, "lng": 75.9000, "address": "Sanwer Road, Indore", "accepts": "Tomato, Onion", "rate": "₹3.5/kg"},
    {"name": "MP Agro Juice Factory", "lat": 23.1000, "lng": 76.1000, "address": "Dewas, MP", "accepts": "Mango, Banana, Guava", "rate": "₹4/kg"},
    {"name": "Ruchi Soya Industries", "lat": 22.7500, "lng": 75.8000, "address": "Pithampur, Indore", "accepts": "All vegetables", "rate": "₹3/kg"},
    {"name": "Priya Foods Dehydration", "lat": 23.2000, "lng": 75.9000, "address": "Ujjain Road, MP", "accepts": "Onion, Garlic, Carrot", "rate": "₹3.8/kg"},
    {"name": "Mother Dairy Processing", "lat": 22.8000, "lng": 75.9500, "address": "AB Road, Indore", "accepts": "Potato, Tomato", "rate": "₹3.2/kg"},
]

# Pre-verified Cold Storages
VERIFIED_COLD_STORAGES = [
    ('Shivam Cold Store', 'Ramesh Sharma', 22.7196, 75.8577, 'Dewas Naka, Indore', '9876543210', 2.0, 500, 400, 1),
    ('Rajdhani Cold Storage', 'Suresh Patel', 22.9676, 76.0534, 'Dewas, MP', '9765432109', 1.8, 300, 250, 1),
    ('Krishi Bhandar FPO', 'Mahesh Verma', 23.1765, 76.5784, 'Shajapur, MP', '9654321098', 1.5, 800, 600, 1),
    ('Kisan Cold Store', 'Dinesh Yadav', 22.6022, 75.5022, 'Mhow, Indore', '9543210987', 2.2, 400, 300, 1),
    ('AgroFreeze Ujjain', 'Prakash Joshi', 23.1793, 75.7849, 'Ujjain, MP', '9432109876', 1.6, 600, 500, 1),
    ('MP Agri Storage', 'Vijay Singh', 23.2599, 77.4126, 'Bhopal, MP', '9321098765', 2.0, 1000, 800, 1),
    ('Narmada Cold Chain', 'Anil Gupta', 22.3072, 75.0434, 'Barwani, MP', '9210987654', 1.9, 450, 350, 1),
]
