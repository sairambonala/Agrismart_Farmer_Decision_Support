from flask import Flask, render_template, request, redirect, url_for, jsonify, session, flash, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_caching import Cache
import pandas as pd
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import math
import json
import logging
import re
import unicodedata
from threading import Lock
from difflib import SequenceMatcher
from io import BytesIO
from uuid import uuid4
from datetime import date, timedelta
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit
from secrets import token_hex, token_urlsafe
import hmac
import smtplib
from email.message import EmailMessage
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.middleware.proxy_fix import ProxyFix
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from sqlalchemy import inspect as sqlalchemy_inspect, text as sql_text
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from googletrans import Translator
# The sentence-transformer model is loaded at startup. Disable tokenizer worker
# parallelism before importing the library to avoid noisy fork warnings.
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
import warnings
warnings.filterwarnings(
    "ignore",
    message=r".*resume_download.*deprecated.*",
    category=FutureWarning,
    module=r"huggingface_hub\.file_download",
)
warnings.filterwarnings(
    "ignore",
    category=FutureWarning,
    module=r"google\.api_core\._python_version_support",
)
from predict_disease import predict_disease, supported_disease_classes
from PIL import Image, ImageOps, UnidentifiedImageError
import contextlib
with open(os.devnull, "w", encoding="utf-8") as _devnull, contextlib.redirect_stderr(_devnull):
    from sentence_transformers import SentenceTransformer
from utils.translator import translate_text




_ui_translation_cache = {}
translator = Translator()
_ui_translation_translator = Translator()
_ui_translation_lock = Lock()

def translate_global(text):
    lang = session.get("lang", "en")

    if lang == "en":
        return text

    try:
        return translator.translate(text, dest=lang).text
    except:
        return text

chat_model = SentenceTransformer('all-MiniLM-L6-v2')
with open(os.path.join(os.path.dirname(__file__), "data", "agriculture_knowledge.json"), encoding="utf-8") as knowledge_file:
    chat_knowledge = json.load(knowledge_file)

chat_phrases = []
chat_phrase_topics = []
for knowledge_item in chat_knowledge:
    for phrase in [knowledge_item["question"], *knowledge_item["examples"]]:
        chat_phrases.append(phrase)
        chat_phrase_topics.append(knowledge_item["topic"])
chat_embeddings = chat_model.encode(chat_phrases, normalize_embeddings=True)

SUPPORTED_LANGUAGES = ["en", "ml", "ta", "te", "kn", "hi"]

def auto_translate(data, lang):
    if lang == "en":
        return data

    if isinstance(data, dict):
        return {k: auto_translate(v, lang) for k, v in data.items()}

    if isinstance(data, list):
        return [auto_translate(i, lang) for i in data]

    if isinstance(data, str):
        try:
            return translator.translate(data, dest=lang).text
        except:
            return data

    return data

# ---------------- LANGUAGE DICTIONARY ----------------
LANGUAGES = {

    "en": {
        "login": "Login",
        "register": "Register",
        "email": "Email",
        "phone": "Phone",
        "name": "Name",
        "state": "State",
        "dashboard": "Dashboard",
        "subtitle": "Your Smart Farming Companion",

        "disease": "Disease Detector",
        "disease_desc": "Scan crops or upload images to detect diseases.",
        "disease_btn": "Scan / Upload",

        "schemes": "Government Schemes",
        "schemes_desc": "Central & State agriculture schemes.",
        "schemes_btn": "View Schemes",

        "market": "Market Near Me",
        "market_desc": "Find nearby markets to sell crops.",
        "market_btn": "Find Markets",

        "prices": "Market Prices",
        "prices_desc": "Check current crop prices.",
        "prices_btn": "View Prices",

        "search_crop": "Search crop...",
        "crop_not_found": "❌ Crop not found",
        "price": "Price",

        "weather": "Weather Forecast",
        "weather_desc": "Get live weather updates.",
        "weather_btn": "Enable Location",

        "soil": "Soil Information",
        "soil_desc": "Explore soil advantages and crop suitability.",
        "soil_btn": "View Soil Info",

"calendar": "Farmer Calendar",
"select_state": "-- Select State --",
"loading_calendar": "Loading seasonal plan...",
"sowing": "Sowing",
"planting": "Planting",
"harvest": "Harvest",
"error_loading_calendar": "Error loading calendar",
"calendar_btn": "Open Calendar",

        "ai": "My Farmer (AI)",
        "ai_desc": "Friendly AI for agriculture guidance.",
        "ai_btn": "Chat Now",

        "schemes": "Government Schemes",
"central_schemes": "Central Government Schemes",
"select_state": "Select Your State",
"official_site": "Official Website",

"pmkisan_title": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
"pmkisan_desc": "Provides ₹6000 per year income support to farmers.",

"pmfby_title": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
"pmfby_desc": "Insurance coverage for crop losses due to natural disasters.",

"soilhealth_title": "Soil Health Card Scheme",
"soilhealth_desc": "Provides soil testing and fertility recommendations.",

"weather_dashboard": "Weather Dashboard",
"enter_place": "Enter city / place",
"add_place": "Add Place",
"my_location": "My Location",
"latest_weather_news": "Latest Weather News",
"temp": "Temp",
"humidity": "Humidity",
"wind": "Wind",
"rain": "Rain",
"condition": "Condition",
"place_not_found": "Place not found",
"enter_valid_place": "Enter a valid place",

"soil": "Soil Information",
"soil_title": "Soil Information System",
"select_soil": "-- Select Soil Type --",
"loading_soil": "Loading soil insights...",
"soil_description": "Soil profile",
"soil_signs": "Field identification clues",
"soil_water": "Water management",
"soil_practices": "Field practices",
"soil_test_note": "Use this as general guidance. Soil texture, chemistry, climate and water vary by field. Get a soil test and follow local agricultural recommendations; apply lime or gypsum only at a test-based rate.",
"advantages": "Advantages",
"limitations": "Limitations",
"best_crops": "Best Crops",
"fertilizer_tips": "Fertilizer Tips",
"pest_management": "Pest Management",
"error_loading_soil": "Error loading soil data"
    },

    "ml": {
        "login": "ലോഗിൻ",
        "register": "രജിസ്റ്റർ",
        "email": "ഇമെയിൽ",
        "phone": "ഫോൺ",
        "name": "പേര്",
        "state": "സംസ്ഥാനം",
        "dashboard": "ഡാഷ്ബോർഡ്",
        "subtitle": "നിങ്ങളുടെ സ്മാർട്ട് കൃഷി സഹായി",

        "disease": "രോഗം കണ്ടെത്തൽ",
        "disease_desc": "വിളകളിലെ രോഗങ്ങൾ കണ്ടെത്തുക.",
        "disease_btn": "സ്കാൻ ചെയ്യുക",

        "schemes": "സർക്കാർ പദ്ധതികൾ",
        "schemes_desc": "കേന്ദ്ര & സംസ്ഥാന കൃഷി പദ്ധതികൾ.",
        "schemes_btn": "പദ്ധതികൾ കാണുക",

        "market": "അടുത്തുള്ള മാർക്കറ്റ്",
        "market_desc": "വിളകൾ വിൽക്കാൻ മാർക്കറ്റുകൾ കണ്ടെത്തുക.",
        "market_btn": "മാർക്കറ്റുകൾ",

        "prices": "വിപണി വിലകൾ",
        "prices_desc": "ഇന്നത്തെ വിളവിലകൾ പരിശോധിക്കുക.",
        "prices_btn": "വില കാണുക",

        "search_crop": "വിള തിരയുക...",
        "crop_not_found": "❌ വിള കണ്ടെത്തിയില്ല",
        "price": "വില",

        "weather": "കാലാവസ്ഥ",
        "weather_desc": "തത്സമയ കാലാവസ്ഥ വിവരം.",
        "weather_btn": "ലൊക്കേഷൻ",

        "soil": "മണ്ണ് വിവരം",
        "soil_desc": "മണ്ണിന്റെ ഗുണങ്ങളും വിളകളും പരിശോധിക്കുക.",
        "soil_btn": "മണ്ണ് കാണുക",

        "calendar": "കർഷക കലണ്ടർ",
"select_state": "-- സംസ്ഥാനം തിരഞ്ഞെടുക്കുക --",
"loading_calendar": "സീസൺ പദ്ധതി ലോഡിംഗ്...",
"sowing": "വിത്തിടൽ",
"planting": "നട്ട് വളർത്തൽ",
"harvest": "വിളവെടുപ്പ്",
"error_loading_calendar": "കലണ്ടർ ലോഡ് ചെയ്യാൻ കഴിഞ്ഞില്ല",
"calendar_btn": "കലണ്ടർ തുറക്കുക",

        "ai": "എന്റെ ഫാർമർ AI",
        "ai_desc": "കൃഷിക്ക് സൗഹൃദ AI സഹായി.",
        "ai_btn": "ചാറ്റ്",

        "schemes": "സർക്കാർ പദ്ധതികൾ",
"central_schemes": "കേന്ദ്ര സർക്കാർ പദ്ധതികൾ",
"select_state": "നിങ്ങളുടെ സംസ്ഥാനം തിരഞ്ഞെടുക്കുക",
"official_site": "അധികൃത വെബ്സൈറ്റ്",

"pmkisan_title": "പ്രധാനമന്ത്രി കിസാൻ സമ്മാൻ നിധി (PM-KISAN)",
"pmkisan_desc": "കർഷകർക്ക് പ്രതിവർഷം ₹6,000 നേരിട്ടുള്ള വരുമാന സഹായം.",

"pmfby_title": "പ്രധാനമന്ത്രി ഫസൽ ബിമാ യോജന",
"pmfby_desc": "പ്രകൃതിദുരന്തങ്ങളാൽ വിളനഷ്ടം സംഭവിക്കുമ്പോൾ ഇൻഷുറൻസ് സംരക്ഷണം.",

"soilhealth_title": "സോയിൽ ഹെൽത്ത് കാർഡ് പദ്ധതി",
"soilhealth_desc": "മണ്ണ് പരിശോധനയും ഫലഭൂയിഷ്ഠത വിലയിരുത്തലും.",

"weather_dashboard": "കാലാവസ്ഥ ഡാഷ്ബോർഡ്",
"enter_place": "നഗരം / സ്ഥലം നൽകുക",
"add_place": "സ്ഥലം ചേർക്കുക",
"my_location": "എന്റെ ലൊക്കേഷൻ",
"latest_weather_news": "പുതിയ കാലാവസ്ഥ വാർത്തകൾ",
"temp": "താപനില",
"humidity": "ആർദ്രത",
"wind": "കാറ്റ്",
"rain": "മഴ",
"condition": "സ്ഥിതി",
"place_not_found": "സ്ഥലം കണ്ടെത്താനായില്ല",
"enter_valid_place": "ശരിയായ സ്ഥലം നൽകുക",

"soil": "മണ്ണ് വിവരം",
"soil_title": "മണ്ണ് വിവര സംവിധാനം",
"select_soil": "-- മണ്ണ് തരം തിരഞ്ഞെടുക്കുക --",
"loading_soil": "മണ്ണ് വിവരങ്ങൾ ലോഡിംഗ്...",
"soil_description": "മണ്ണിന്റെ വിവരണം",
"soil_signs": "വയലിലെ തിരിച്ചറിയൽ സൂചനകൾ",
"soil_water": "ജല പരിപാലനം",
"soil_practices": "കൃഷിയിട രീതികൾ",
"soil_test_note": "ഇത് പൊതുവായ മാർഗ്ഗനിർദ്ദേശമാണ്. മണ്ണിന്റെ ഘടന, രാസഗുണങ്ങൾ, കാലാവസ്ഥ, ജലം എന്നിവ ഓരോ വയലിലും വ്യത്യാസപ്പെടാം. മണ്ണ് പരിശോധന നടത്തി പ്രാദേശിക കൃഷി ശുപാർശകൾ പാലിക്കുക; പരിശോധന നിർദ്ദേശിച്ചാൽ മാത്രം കുമ്മായമോ ജിപ്സമോ ഉപയോഗിക്കുക.",
"advantages": "ഗുണങ്ങൾ",
"limitations": "പരിമിതികൾ",
"best_crops": "മികച്ച വിളകൾ",
"fertilizer_tips": "വള നിർദ്ദേശങ്ങൾ",
"pest_management": "കീട നിയന്ത്രണം",
"error_loading_soil": "മണ്ണ് ഡാറ്റ ലോഡ് ചെയ്യാൻ കഴിഞ്ഞില്ല"


    },

    "ta": {
        "login": "உள்நுழை",
        "register": "பதிவு",
        "email": "மின்னஞ்சல்",
        "phone": "தொலைபேசி",
        "name": "பெயர்",
        "state": "மாநிலம்",
        "dashboard": "டாஷ்போர்டு",
        "subtitle": "உங்கள் ஸ்மார்ட் விவசாய துணை",

        "disease": "நோய் கண்டறிதல்",
        "disease_desc": "பயிர் நோய்களை கண்டறியவும்.",
        "disease_btn": "ஸ்கேன்",

        "schemes": "அரசு திட்டங்கள்",
        "schemes_desc": "மத்திய & மாநில திட்டங்கள்.",
        "schemes_btn": "பார்க்க",

        "market": "அருகிலுள்ள சந்தை",
        "market_desc": "விற்க சந்தைகளை கண்டறியவும்.",
        "market_btn": "சந்தைகள்",

        "prices": "சந்தை விலைகள்",
        "prices_desc": "இன்றைய விலைகள்.",
        "prices_btn": "விலைகள்",

        "search_crop": "பயிர் தேடுக...",
        "crop_not_found": "❌ பயிர் கிடைக்கவில்லை",
        "price": "விலை",

        "weather": "வானிலை",
        "weather_desc": "நேரடி வானிலை தகவல்.",
        "weather_btn": "இடம்",

        "soil": "மண் தகவல்",
        "soil_desc": "மண் நன்மைகள் & பயிர்கள்.",
        "soil_btn": "மண் பார்க்க",
"calendar": "விவசாய காலண்டர்",
"select_state": "-- மாநிலத்தைத் தேர்ந்தெடுக்கவும் --",
"loading_calendar": "சீசன் திட்டம் ஏற்றப்படுகிறது...",
"sowing": "விதைப்பு",
"planting": "நட்டு வளர்த்தல்",
"harvest": "அறுவடை",
"error_loading_calendar": "காலண்டரை ஏற்ற முடியவில்லை",
"calendar_btn": "காலண்டர் திறக்க",
        "ai": "என் விவசாய AI",
        "ai_desc": "விவசாய வழிகாட்டி AI.",
        "ai_btn": "அரட்டை",

        "schemes": "அரசு திட்டங்கள்",
"central_schemes": "மத்திய அரசு திட்டங்கள்",
"select_state": "உங்கள் மாநிலத்தைத் தேர்ந்தெடுக்கவும்",
"official_site": "அதிகாரப்பூர்வ வலைத்தளம்",

"pmkisan_title": "பிரதான் மந்திரி கிசான் சம்மான் நிதி (PM-KISAN)",
"pmkisan_desc": "விவசாயிகளுக்கு வருடத்திற்கு ₹6,000 நேரடி வருமான ஆதரவு.",

"pmfby_title": "பிரதான் மந்திரி பயிர் காப்பீட்டு திட்டம்",
"pmfby_desc": "பயிர் இழப்புகளை பாதுகாக்க காப்பீட்டு திட்டம்.",

"soilhealth_title": "மண் சுகாதார அட்டை திட்டம்",
"soilhealth_desc": "மண் பரிசோதனை மற்றும் உர மதிப்பீடு.",

"weather_dashboard": "வானிலை டாஷ்போர்டு",
"enter_place": "நகரம் / இடம் உள்ளிடவும்",
"add_place": "இடம் சேர்க்க",
"my_location": "என் இருப்பிடம்",
"latest_weather_news": "சமீபத்திய வானிலை செய்திகள்",
"temp": "வெப்பநிலை",
"humidity": "ஈரப்பதம்",
"wind": "காற்று",
"rain": "மழை",
"condition": "நிலை",
"place_not_found": "இடம் கிடைக்கவில்லை",
"enter_valid_place": "சரியான இடம் உள்ளிடவும்",

"soil": "மண் தகவல்",
"soil_title": "மண் தகவல் அமைப்பு",
"select_soil": "-- மண் வகையைத் தேர்ந்தெடுக்கவும் --",
"loading_soil": "மண் தகவல் ஏற்றப்படுகிறது...",
"soil_description": "மண் விவரம்",
"soil_signs": "வயலில் அடையாளம் காணும் குறிப்புகள்",
"soil_water": "நீர் மேலாண்மை",
"soil_practices": "வயல் நடைமுறைகள்",
"soil_test_note": "இது பொதுவான வழிகாட்டுதல். மண் அமைப்பு, வேதியியல், காலநிலை, நீர் ஆகியவை ஒவ்வொரு வயலிலும் மாறுபடும். மண் பரிசோதனை செய்து உள்ளூர் வேளாண் பரிந்துரைகளைப் பின்பற்றவும்; பரிசோதனை அடிப்படையில் மட்டுமே சுண்ணாம்பு அல்லது ஜிப்சம் இடவும்.",
"advantages": "நன்மைகள்",
"limitations": "குறைகள்",
"best_crops": "சிறந்த பயிர்கள்",
"fertilizer_tips": "உரம் ஆலோசனை",
"pest_management": "பூச்சி கட்டுப்பாடு",
"error_loading_soil": "மண் தரவை ஏற்ற முடியவில்லை"
    },

    "te": {
        "login": "లాగిన్",
        "register": "నమోదు",
        "email": "ఈమెయిల్",
        "phone": "ఫోన్",
        "name": "పేరు",
        "state": "రాష్ట్రం",
        "dashboard": "డాష్‌బోర్డ్",
        "subtitle": "మీ స్మార్ట్ వ్యవసాయ సహాయకుడు",

        "disease": "రోగ నిర్ధారణ",
        "disease_desc": "పంటల వ్యాధులను గుర్తించండి.",
        "disease_btn": "స్కాన్",

        "schemes": "ప్రభుత్వ పథకాలు",
        "schemes_desc": "కేంద్ర & రాష్ట్ర పథకాలు.",
        "schemes_btn": "చూడండి",

        "market": "సమీప మార్కెట్",
        "market_desc": "విక్రయానికి మార్కెట్లు.",
        "market_btn": "మార్కెట్లు",

        "prices": "మార్కెట్ ధరలు",
        "prices_desc": "నేటి ధరలు.",
        "prices_btn": "ధరలు",

        "search_crop": "పంట వెతకండి...",
        "crop_not_found": "❌ పంట కనబడలేదు",
        "price": "ధర",

        "weather": "వాతావరణం",
        "weather_desc": "ప్రత్యక్ష వాతావరణ సమాచారం.",
        "weather_btn": "లొకేషన్",

        "soil": "మట్టి సమాచారం",
        "soil_desc": "మట్టి ప్రయోజనాలు & పంటలు.",
        "soil_btn": "మట్టి చూడండి",

        "calendar": "రైతు క్యాలెండర్",
"select_state": "-- రాష్ట్రాన్ని ఎంచుకోండి --",
"loading_calendar": "సీజన్ ప్రణాళిక లోడ్ అవుతోంది...",
"sowing": "విత్తనం",
"planting": "నాటడం",
"harvest": "పంట కోత",
"error_loading_calendar": "క్యాలెండర్ లోడ్ చేయలేకపోయాం",
"calendar_btn": "క్యాలెండర్ తెరవండి",

        "ai": "నా రైతు AI",
        "ai_desc": "వ్యవసాయ మార్గదర్శక AI.",
        "ai_btn": "చాట్",

        "schemes": "ప్రభుత్వ పథకాలు",
"central_schemes": "కేంద్ర ప్రభుత్వం పథకాలు",
"select_state": "మీ రాష్ట్రాన్ని ఎంచుకోండి",
"official_site": "అధికారిక వెబ్‌సైట్",

"pmkisan_title": "ప్రధాన మంత్రి కిసాన్ సమ్మాన్ నిధి (PM-KISAN)",
"pmkisan_desc": "రైతులకు సంవత్సరానికి ₹6,000 నేరుగా ఆదాయం సహాయం.",

"pmfby_title": "ప్రధాన మంత్రి పంట బీమా యోజన",
"pmfby_desc": "ప్రకృతి విపత్తుల వల్ల పంట నష్టానికి బీమా రక్షణ.",

"soilhealth_title": "మట్టి ఆరోగ్య కార్డ్ పథకం",
"soilhealth_desc": "మట్టి పరీక్ష మరియు సారాంశ విశ్లేషణ.",

"weather_dashboard": "వాతావరణ డాష్‌బోర్డ్",
"enter_place": "నగరం / స్థలం నమోదు చేయండి",
"add_place": "స్థలం చేర్చండి",
"my_location": "నా లొకేషన్",
"latest_weather_news": "తాజా వాతావరణ వార్తలు",
"temp": "ఉష్ణోగ్రత",
"humidity": "ఆర్ద్రత",
"wind": "గాలి",
"rain": "వర్షం",
"condition": "స్థితి",
"place_not_found": "స్థలం కనబడలేదు",
"enter_valid_place": "సరైన స్థలం నమోదు చేయండి",

"soil": "మట్టి సమాచారం",
"soil_title": "మట్టి సమాచార వ్యవస్థ",
"select_soil": "-- మట్టి రకం ఎంచుకోండి --",
"loading_soil": "మట్టి సమాచారం లోడ్ అవుతోంది...",
"soil_description": "మట్టి వివరణ",
"soil_signs": "పొలంలో గుర్తించే సూచనలు",
"soil_water": "నీటి నిర్వహణ",
"soil_practices": "పొలం నిర్వహణ పద్ధతులు",
"soil_test_note": "ఇది సాధారణ మార్గదర్శకం మాత్రమే. మట్టి నిర్మాణం, రసాయన లక్షణాలు, వాతావరణం, నీరు ప్రతి పొలంలో మారవచ్చు. మట్టి పరీక్ష చేయించి స్థానిక వ్యవసాయ సిఫార్సులను అనుసరించండి; పరీక్ష ఆధారంగా మాత్రమే సున్నం లేదా జిప్సం వాడండి.",
"advantages": "ప్రయోజనాలు",
"limitations": "పరిమితులు",
"best_crops": "ఉత్తమ పంటలు",
"fertilizer_tips": "ఎరువు సూచనలు",
"pest_management": "పురుగు నియంత్రణ",
"error_loading_soil": "మట్టి డేటా లోడ్ కాలేదు"
    },

    "kn": {
        "login": "ಲಾಗಿನ್",
        "register": "ನೋಂದಣಿ",
        "email": "ಇಮೇಲ್",
        "phone": "ಫೋನ್",
        "name": "ಹೆಸರು",
        "state": "ರಾಜ್ಯ",
        "dashboard": "ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
        "subtitle": "ನಿಮ್ಮ ಸ್ಮಾರ್ಟ್ ಕೃಷಿ ಸಹಾಯಕ",

        "disease": "ರೋಗ ಪತ್ತೆ",
        "disease_desc": "ಬೆಳೆ ರೋಗಗಳನ್ನು ಗುರುತಿಸಿ.",
        "disease_btn": "ಸ್ಕ್ಯಾನ್",

        "schemes": "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು",
        "schemes_desc": "ಕೇಂದ್ರ & ರಾಜ್ಯ ಯೋಜನೆಗಳು.",
        "schemes_btn": "ನೋಡಿ",

        "market": "ಹತ್ತಿರದ ಮಾರುಕಟ್ಟೆ",
        "market_desc": "ಮಾರಾಟಕ್ಕೆ ಮಾರುಕಟ್ಟೆಗಳು.",
        "market_btn": "ಮಾರುಕಟ್ಟೆ",

        "prices": "ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗಳು",
        "prices_desc": "ಇಂದಿನ ಬೆಲೆಗಳು.",
        "prices_btn": "ಬೆಲೆ",

        "search_crop": "ಬೆಳೆ ಹುಡುಕಿ...",
        "crop_not_found": "❌ ಬೆಳೆ ಸಿಗಲಿಲ್ಲ",
        "price": "ಬೆಲೆ",

        "weather": "ಹವಾಮಾನ",
        "weather_desc": "ನೇರ ಹವಾಮಾನ ಮಾಹಿತಿ.",
        "weather_btn": "ಲೊಕೇಶನ್",

        "soil": "ಮಣ್ಣು ಮಾಹಿತಿ",
        "soil_desc": "ಮಣ್ಣು ಗುಣಗಳು & ಬೆಳೆಗಳು.",
        "soil_btn": "ಮಣ್ಣು ನೋಡಿ",

        "calendar": "ರೈತ ಕ್ಯಾಲೆಂಡರ್",
"select_state": "-- ರಾಜ್ಯವನ್ನು ಆಯ್ಕೆಮಾಡಿ --",
"loading_calendar": "ಸೀಸನ್ ಯೋಜನೆ ಲೋಡ್ ಆಗುತ್ತಿದೆ...",
"sowing": "ಬಿತ್ತನೆ",
"planting": "ನೆಡುವುದು",
"harvest": "ಕೊಯ್ಲು",
"error_loading_calendar": "ಕ್ಯಾಲೆಂಡರ್ ಲೋಡ್ ಮಾಡಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ",
"calendar_btn": "ಕ್ಯಾಲೆಂಡರ್ ತೆರೆಯಿರಿ",
        "ai": "ನನ್ನ ರೈತ AI",
        "ai_desc": "ಕೃಷಿ ಮಾರ್ಗದರ್ಶಕ AI.",
        "ai_btn": "ಚಾಟ್",

        "schemes": "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು",
"central_schemes": "ಕೇಂದ್ರ ಸರ್ಕಾರದ ಯೋಜನೆಗಳು",
"select_state": "ನಿಮ್ಮ ರಾಜ್ಯವನ್ನು ಆಯ್ಕೆಮಾಡಿ",
"official_site": "ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್",

"pmkisan_title": "ಪ್ರಧಾನಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ (PM-KISAN)",
"pmkisan_desc": "ರೈತರಿಗೆ ಪ್ರತಿವರ್ಷ ₹6,000 ನೇರ ಆದಾಯ ನೆರವು.",

"pmfby_title": "ಪ್ರಧಾನಮಂತ್ರಿ ಬೆಳೆ ವಿಮಾ ಯೋಜನೆ",
"pmfby_desc": "ಪ್ರಕೃತಿ ವಿಪತ್ತುಗಳಿಂದ ಬೆಳೆ ನಷ್ಟಕ್ಕೆ ವಿಮಾ ರಕ್ಷಣೆ.",

"soilhealth_title": "ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಯೋಜನೆ",
"soilhealth_desc": "ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಮತ್ತು ಉರ್ವರತೆ ಮೌಲ್ಯಮಾಪನ.",

"weather_dashboard": "ಹವಾಮಾನ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
"enter_place": "ನಗರ / ಸ್ಥಳ ನಮೂದಿಸಿ",
"add_place": "ಸ್ಥಳ ಸೇರಿಸಿ",
"my_location": "ನನ್ನ ಸ್ಥಳ",
"latest_weather_news": "ಇತ್ತೀಚಿನ ಹವಾಮಾನ ಸುದ್ದಿ",
"temp": "ತಾಪಮಾನ",
"humidity": "ಆದ್ರತೆ",
"wind": "ಗಾಳಿ",
"rain": "ಮಳೆ",
"condition": "ಸ್ಥಿತಿ",
"place_not_found": "ಸ್ಥಳ ಸಿಗಲಿಲ್ಲ",
"enter_valid_place": "ಸರಿಯಾದ ಸ್ಥಳ ನಮೂದಿಸಿ",

"soil": "ಮಣ್ಣು ಮಾಹಿತಿ",
"soil_title": "ಮಣ್ಣು ಮಾಹಿತಿ ವ್ಯವಸ್ಥೆ",
"select_soil": "-- ಮಣ್ಣಿನ ಪ್ರಕಾರ ಆಯ್ಕೆಮಾಡಿ --",
"loading_soil": "ಮಣ್ಣು ಮಾಹಿತಿ ಲೋಡ್ ಆಗುತ್ತಿದೆ...",
"soil_description": "ಮಣ್ಣಿನ ವಿವರ",
"soil_signs": "ಹೊಲದಲ್ಲಿ ಗುರುತಿಸುವ ಲಕ್ಷಣಗಳು",
"soil_water": "ನೀರಿನ ನಿರ್ವಹಣೆ",
"soil_practices": "ಹೊಲದ ಕ್ರಮಗಳು",
"soil_test_note": "ಇದು ಸಾಮಾನ್ಯ ಮಾರ್ಗದರ್ಶನ. ಮಣ್ಣಿನ ರಚನೆ, ರಾಸಾಯನಿಕ ಗುಣಗಳು, ಹವಾಮಾನ ಮತ್ತು ನೀರು ಹೊಲದಿಂದ ಹೊಲಕ್ಕೆ ಬದಲಾಗುತ್ತವೆ. ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಮಾಡಿ ಸ್ಥಳೀಯ ಕೃಷಿ ಶಿಫಾರಸುಗಳನ್ನು ಅನುಸರಿಸಿ; ಪರೀಕ್ಷೆಯ ಆಧಾರದ ಮೇಲೆ ಮಾತ್ರ ಸುಣ್ಣ ಅಥವಾ ಜಿಪ್ಸಮ್ ಬಳಸಿ.",
"advantages": "ಪ್ರಯೋಜನಗಳು",
"limitations": "ಮಿತಿಗಳು",
"best_crops": "ಉತ್ತಮ ಬೆಳೆಗಳು",
"fertilizer_tips": "ಸಾರ ಸಲಹೆಗಳು",
"pest_management": "ಕೀಟ ನಿಯಂತ್ರಣ",
"error_loading_soil": "ಮಣ್ಣು ಡೇಟಾ ಲೋಡ್ ಆಗಲಿಲ್ಲ"
    },

    "hi": {
        "login": "लॉगिन",
        "register": "पंजीकरण",
        "email": "ईमेल",
        "phone": "फ़ोन",
        "name": "नाम",
        "state": "राज्य",
        "dashboard": "डैशबोर्ड",
        "subtitle": "आपका स्मार्ट कृषि साथी",

        "disease": "रोग पहचान",
        "disease_desc": "फसल रोग पहचानें.",
        "disease_btn": "स्कैन",

        "schemes": "सरकारी योजनाएँ",
        "schemes_desc": "केंद्र & राज्य योजनाएँ.",
        "schemes_btn": "देखें",

        "market": "नज़दीकी बाज़ार",
        "market_desc": "फसल बेचने के बाज़ार.",
        "market_btn": "बाज़ार",

        "prices": "बाज़ार मूल्य",
        "prices_desc": "आज के मूल्य.",
        "prices_btn": "मूल्य",

        "search_crop": "फसल खोजें...",
        "crop_not_found": "❌ फसल नहीं मिली",
        "price": "मूल्य",

        "weather": "मौसम",
        "weather_desc": "लाइव मौसम जानकारी.",
        "weather_btn": "लोकेशन",

        "soil": "मिट्टी जानकारी",
        "soil_desc": "मिट्टी लाभ & उपयुक्त फसलें.",
        "soil_btn": "मिट्टी देखें",

        "calendar": "किसान कैलेंडर",
"select_state": "-- राज्य चुनें --",
"loading_calendar": "सीज़न योजना लोड हो रही है...",
"sowing": "बुवाई",
"planting": "रोपण",
"harvest": "कटाई",
"error_loading_calendar": "कैलेंडर लोड नहीं हो सका",
"calendar_btn": "कैलेंडर खोलें",

        "ai": "मेरा किसान AI",
        "ai_desc": "कृषि मार्गदर्शक AI.",
        "ai_btn": "चैट",

        "schemes": "सरकारी योजनाएँ",
"central_schemes": "केंद्रीय सरकारी योजनाएँ",
"select_state": "अपने राज्य का चयन करें",
"official_site": "आधिकारिक वेबसाइट",

"pmkisan_title": "प्रधान मंत्री किसान सम्मान निधि (PM-KISAN)",
"pmkisan_desc": "किसानों के लिए प्रति वर्ष ₹6,000 की आय सहायता।",

"pmfby_title": "प्रधान मंत्री फसल बीमा योजना",
"pmfby_desc": "प्राकृतिक आपदाओं से फसल नुकसान पर बीमा सुरक्षा।",

"soilhealth_title": "मृदा स्वास्थ्य कार्ड योजना",
"soilhealth_desc": "मृदा परीक्षण और उर्वरता मूल्यांकन।",

"weather_dashboard": "मौसम डैशबोर्ड",
"enter_place": "शहर / स्थान दर्ज करें",
"add_place": "स्थान जोड़ें",
"my_location": "मेरी लोकेशन",
"latest_weather_news": "ताज़ा मौसम समाचार",
"temp": "तापमान",
"humidity": "नमी",
"wind": "हवा",
"rain": "बारिश",
"condition": "स्थिति",
"place_not_found": "स्थान नहीं मिला",
"enter_valid_place": "कृपया सही स्थान दर्ज करें",

"soil": "मिट्टी जानकारी",
"soil_title": "मिट्टी जानकारी प्रणाली",
"select_soil": "-- मिट्टी का प्रकार चुनें --",
"loading_soil": "मिट्टी जानकारी लोड हो रही है...",
"soil_description": "मिट्टी का विवरण",
"soil_signs": "खेत में पहचान के संकेत",
"soil_water": "जल प्रबंधन",
"soil_practices": "खेत की बेहतर विधियाँ",
"soil_test_note": "यह सामान्य मार्गदर्शन है। मिट्टी की बनावट, रसायन, जलवायु और पानी हर खेत में अलग हो सकते हैं। मिट्टी की जाँच कराएँ और स्थानीय कृषि सलाह मानें; चूना या जिप्सम केवल जाँच पर आधारित मात्रा में डालें।",
"advantages": "लाभ",
"limitations": "सीमाएँ",
"best_crops": "उपयुक्त फसलें",
"fertilizer_tips": "उर्वरक सुझाव",
"pest_management": "कीट नियंत्रण",
"error_loading_soil": "मिट्टी डेटा लोड नहीं हुआ"
    }
}
        

# ---------------- Flask App ----------------

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(APP_DIR, "data")
app = Flask(__name__)
trusted_proxy_count = int(os.environ.get("TRUSTED_PROXY_COUNT", "0"))
if trusted_proxy_count < 0:
    raise RuntimeError("TRUSTED_PROXY_COUNT cannot be negative.")
if trusted_proxy_count > 0:
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=trusted_proxy_count, x_proto=trusted_proxy_count, x_host=0)
IS_PRODUCTION = os.environ.get("AGRISMART_ENV", "development").lower() == "production"
secret_key = os.environ.get("FLASK_SECRET_KEY")
if IS_PRODUCTION and not secret_key:
    raise RuntimeError("FLASK_SECRET_KEY must be configured before starting AgriSmart in production.")
PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL", "").rstrip("/")
if IS_PRODUCTION and not PUBLIC_BASE_URL.startswith("https://"):
    raise RuntimeError("PUBLIC_BASE_URL must be an HTTPS URL in production.")
app.secret_key = secret_key or token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=IS_PRODUCTION,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
    MAX_CONTENT_LENGTH=13 * 1024 * 1024,
)

rate_storage_uri = os.environ.get("RATE_LIMIT_STORAGE_URI", "")
if IS_PRODUCTION and not rate_storage_uri.startswith(("redis://", "rediss://")):
    raise RuntimeError("RATE_LIMIT_STORAGE_URI must point to shared Redis storage in production.")
limiter = Limiter(get_remote_address, app=app, storage_uri=rate_storage_uri or "memory://")
cache = Cache(app, config={
    "CACHE_TYPE": "RedisCache" if rate_storage_uri else "SimpleCache",
    "CACHE_REDIS_URL": rate_storage_uri or None,
    "CACHE_DEFAULT_TIMEOUT": 300,
})
@app.before_request
def protect_requests():
    if IS_PRODUCTION and not request.is_secure:
        return redirect(PUBLIC_BASE_URL + request.full_path, code=308)
    if (request.path.startswith("/static/uploads/")
            and not request.path.startswith("/static/uploads/disease_examples/")):
        return jsonify({"error": "Upload not found."}), 404
    if "_csrf_token" not in session:
        session["_csrf_token"] = token_urlsafe(32)
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        supplied = request.headers.get("X-CSRFToken") or request.form.get("csrf_token", "")
        expected = session.get("_csrf_token", "")
        if not supplied or not expected or not hmac.compare_digest(supplied, expected):
            app.logger.warning("Rejected request with missing/invalid CSRF token: endpoint=%s ip=%s", request.endpoint, request.remote_addr)
            return jsonify({"error": "The form expired. Refresh the page and try again."}), 400


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(self), geolocation=(self), microphone=()")
    response.headers.setdefault("Content-Security-Policy", "base-uri 'self'; object-src 'none'; frame-ancestors 'none'")
    if not request.path.startswith("/static/"):
        response.headers.setdefault("Cache-Control", "private, no-store")
    if IS_PRODUCTION:
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return response


def _wants_json_error():
    return (
        request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or request.path.startswith("/api/")
        or request.accept_mimetypes.best == "application/json"
    )


@app.errorhandler(413)
def handle_payload_too_large(error):
    if _wants_json_error():
        return jsonify({"error": "Image is too large. Please use an image under 12 MB."}), 413
    return "Request entity too large.", 413


@app.errorhandler(429)
def handle_rate_limit_exceeded(error):
    if _wants_json_error():
        return jsonify({"error": "Too many requests. Please wait a moment and try again."}), 429
    return "Too many requests. Please wait a moment and try again.", 429


@app.errorhandler(500)
def handle_internal_server_error(error):
    app.logger.exception("Unhandled server error on %s", request.path)
    if _wants_json_error():
        return jsonify({"error": "An unexpected server error occurred. Please try again."}), 500
    return "An unexpected server error occurred.", 500

# ✅ Inject language globally
@app.context_processor
def inject_globals():

    lang = session.get("lang", "en")

    def translate(text):
        if not text:
            return text
        if lang == "en":
            return text
        try:
            return translate_text(text, lang)
        except:
            return text

    return dict(
        text=LANGUAGES.get(lang, LANGUAGES["en"]),
        translate=translate,
        current_lang=lang,
        csrf_token=session.get("_csrf_token", "")
    )

# ---------------- Chatbot Logic ----------------

CHAT_GREETING_REPLY = (
    "Hi! 👋 I’m your Farmer AI assistant. Ask me about crops, soil, irrigation, "
    "fertilizers, pests, diseases, schemes, weather, or market prices. You can write casually; "
    "for field-specific help, include your crop, growth stage, district, and what you observe."
)
CHAT_CLARIFY_REPLY = (
    "I’m not confident I understood that, so I don’t want to guess. Ask about crop planning, "
    "soil, irrigation, nutrients, pests or diseases, schemes, weather, or market prices. "
    "For a crop problem, tell me the crop, growth stage, district, and symptoms."
)
CHAT_GREETING_ALIASES = {
    "hi", "hii", "hiii", "hello", "helloo", "hey", "heyy", "howdy", "heya", "hiya",
    "yo", "sup", "whatsup", "wassup", "wazzup", "whatup", "whatup", "howareyou",
    "howareyoudoing", "howisitgoing", "hru", "goodmorning", "goodafternoon", "goodevening",
    "namaste", "namaskaram", "vanakkam", "namaskara", "salaam", "salam"
}
CHAT_THANKS_ALIASES = {"thanks", "thankyou", "thanku", "thx", "thanx", "ty", "much appreciated"}
CHAT_GOODBYE_ALIASES = {"bye", "goodbye", "see you", "see you later", "take care", "good night"}
CHAT_SOCIAL_FILLERS = {"there", "friend", "buddy", "farmer", "assistant", "how are you", "how are you doing", "hru"}


def _normalize_chat_text(value):
    value = unicodedata.normalize("NFKC", str(value or "")).casefold()
    value = value.replace("&", " and ").replace("’", "'")
    value = re.sub(r"[^\w\s']", " ", value, flags=re.UNICODE)
    return re.sub(r"\s+", " ", value).strip()


def _compact_chat_text(value):
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def _is_social_match(text, aliases, threshold=0.76):
    normalized = _normalize_chat_text(text)
    compact = _compact_chat_text(normalized)
    alias_compact = {_compact_chat_text(_normalize_chat_text(alias)) for alias in aliases}
    if compact in alias_compact:
        return True
    if len(compact) < 3 or len(compact) > 20:
        return False
    return max((SequenceMatcher(None, compact, alias).ratio() for alias in alias_compact), default=0) >= threshold


def _strip_greeting_prefix(text):
    normalized = _normalize_chat_text(text)
    prefix = re.match(
        r"^(?:good (?:morning|afternoon|evening)|what s up|what up|whats up|wassup|wazzup|"
        r"how are you(?: doing)?|how is it going|hi+|hello+|hey+|howdy|heya|hiya|yo|"
        r"namaste|namaskaram|vanakkam|namaskara)\b\s*",
        normalized
    )
    if not prefix:
        return normalized
    remainder = normalized[prefix.end():].strip()
    if not remainder or remainder in CHAT_SOCIAL_FILLERS or _is_social_match(remainder, CHAT_GREETING_ALIASES):
        return ""
    return remainder


def _retrieve_chat_knowledge(query):
    user_embedding = chat_model.encode([query], normalize_embeddings=True)[0]
    phrase_scores = chat_embeddings @ user_embedding
    item_scores = []
    offset = 0
    for item in chat_knowledge:
        phrase_count = 1 + len(item["examples"])
        score = float(max(phrase_scores[offset:offset + phrase_count]))
        item_scores.append((score, item))
        offset += phrase_count
    return sorted(item_scores, key=lambda result: result[0], reverse=True)


def _is_disease_list_request(query):
    has_disease = bool(re.search(r"\b(?:plant|crop)?\s*diseases?\b", query))
    asks_for_list = any(term in query for term in (
        "list", "name", "examples", "common", "commonly", "any 5", "any five", "five diseases",
        "5 diseases", "some diseases", "types of disease", "types of diseases"
    ))
    asks_for_diagnosis = any(term in query for term in (
        "symptom", "identify", "diagnos", "treat", "treatment", "on my leaf", "on my plant", "what causes"
    ))
    return has_disease and asks_for_list and not asks_for_diagnosis



def _chat_internal_get(path, **params):
    """Reuse the same feature endpoint/data rules the UI uses."""
    try:
        with app.test_client() as client:
            response = client.get(path, query_string=params)
            return response.get_json(silent=True) or {}, response.status_code
    except Exception:
        app.logger.exception("Chatbot feature lookup failed for %s", path)
        return {}, 500


def _chat_detect_state(query):
    q = _normalize_chat_text(query)
    aliases = {
        "andhra pradesh": "Andhra Pradesh", "ap": "Andhra Pradesh",
        "telangana": "Telangana", "karnataka": "Karnataka",
        "tamil nadu": "Tamil Nadu", "kerala": "Kerala",
        "maharashtra": "Maharashtra", "punjab": "Punjab",
        "gujarat": "Gujarat", "rajasthan": "Rajasthan",
        "uttar pradesh": "Uttar Pradesh", "madhya pradesh": "Madhya Pradesh",
        "west bengal": "West Bengal", "odisha": "Odisha", "bihar": "Bihar",
        "assam": "Assam", "haryana": "Haryana", "himachal pradesh": "Himachal Pradesh",
        "jharkhand": "Jharkhand", "chhattisgarh": "Chhattisgarh"
    }
    for alias, state in sorted(aliases.items(), key=lambda pair: -len(pair[0])):
        if re.search(r"\b" + re.escape(alias) + r"\b", q):
            return state
    for state in CSV_PRICE_STATES:
        if state and re.search(r"\b" + re.escape(_normalize_chat_text(state)) + r"\b", q):
            return state
    return None


def _chat_dynamic_answer(user_text):
    """Resolve feature questions from the live feature endpoints and project data."""
    query = _normalize_chat_text(user_text)

    if any(term in query for term in ("disease detector", "detector support", "detector identify", "detector recognize", "supported diseases")):
        classes = supported_disease_classes()
        crops = sorted({item["crop"] for item in classes})
        crop = next((name for name in crops if _normalize_chat_text(name) in query), None)
        if not crop:
            return ("The local leaf-screening model covers these crops: " + ", ".join(crops)
                    + f". It has {len(classes)} disease or pest labels plus healthy classes. Ask about one crop to see its supported labels.")
        labels = sorted({item["condition"] for item in classes if item["crop"] == crop})
        return (f"The detector's supported non-healthy labels for {crop} are: " + ", ".join(labels)
                + ". Coverage is limited to these trained classes; an unfamiliar crop or symptom may be uncertain.")

    if any(term in query for term in ("market near me", "nearby market", "nearest mandi", "markets nearby")):
        return ("Use Market Near Me to share your device location and choose a search radius. "
                "The app searches OpenStreetMap listings, which can be incomplete and may not distinguish every regulated mandi. "
                "Open the feature: /market")

    # Current weather: same Open-Meteo endpoint, location fallback, and units as Weather.
    if any(term in query for term in ("weather", "temperature", "rain forecast", "wind speed")):
        match = re.search(r"\b(?:weather|temperature|rain|wind)\s+(?:today\s+)?(?:in|for|at)\s+(.+)$", query)
        if not match:
            return "Tell me the village, town, or district for the current weather. I’ll use the app’s weather service and show its observation time."
        place = match.group(1).strip(" .?!")
        place = re.sub(r"\b(?:weather|today|right now|currently|please)\b", "", place).strip(" ,.")
        if not place:
            return "Tell me the village, town, or district for the current weather."
        data, status = _chat_internal_get("/get-weather", city=place)
        if status != 200:
            return data.get("error", "Current weather is temporarily unavailable. Try the Weather feature again shortly.")
        location = data.get("city", place)
        return (f"Current weather for {location}: {data.get('condition', 'conditions unavailable')}; "
                f"{data.get('temp')}°C (feels like {data.get('feels_like')}°C), "
                f"humidity {data.get('humidity')}%, wind {data.get('wind_kmh')} km/h, "
                f"rain {data.get('rain_mm')} mm. Observed {data.get('observed_at')} "
                f"({data.get('timezone', 'local time')}). Source: Open-Meteo. "
                "This is a model-based current estimate, not a field sensor reading.")

    if any(term in query for term in ("price", "prices", "mandi", "market rate", "rate per quintal", "selling price")):
        crop = next((name for name in sorted(CSV_CROPS, key=len, reverse=True)
                     if _normalize_chat_text(name) in query), None)
        state = _chat_detect_state(query)
        if not crop:
            data, status = _chat_internal_get("/api/market-prices/catalog", **({"state": state} if state else {}))
            if status != 200:
                return data.get("error", "Current mandi prices are temporarily unavailable.")
            rows = [row for row in data.get("commodities", []) if row.get("has_current_price")]
            rows.sort(key=lambda row: (row.get("commodity") or "").casefold())
            if not rows:
                return "The latest feed has no current commodity prices for that region. Name a crop and I’ll check its latest available report."
            preview = rows[:12]
            lines = [f"{item['commodity']}: ₹{item['lowest_modal_price']}–₹{item['highest_modal_price']}/quintal (report {item.get('date')})"
                     for item in preview]
            return ("Latest reported mandi prices" + (f" in {state}" if state else "") + " from the app’s Agmarknet feed:\n"
                    + "\n".join(lines) + f"\nFeed date: {data.get('latest_date') or 'not provided'}. "
                    "Reports are market-specific and may not include every crop. Ask for a crop and state for its detailed mandi records.")
        params = {"commodity": crop}
        if state:
            params["state"] = state
        data, status = _chat_internal_get("/api/market-prices/quotes", **params)
        if status != 200:
            return data.get("error", f"Could not retrieve the latest {crop} report.")
        rows = data.get("prices", [])
        if not rows:
            return f"No mandi report was found for {crop}" + (f" in {state}" if state else "") + ". Try a nearby state or check the Market Prices feature."
        shown = rows[:8]
        detail = "\n".join(
            f"{item.get('state', '')}, {item.get('district', '')}, {item.get('market', '')}: "
            f"₹{item.get('min_price', '—')}–₹{item.get('max_price', '—')}/quintal "
            f"(modal ₹{item.get('modal_price', '—')}, report {item.get('date', 'date unavailable')})"
            for item in shown
        )
        stale = " The latest feed had no new row for this crop, so this is the most recent older report." if data.get("used_fallback") else ""
        return (f"{crop} mandi reports" + (f" in {state}" if state else "") + f" ({data.get('count', len(rows))} records):\n"
                + detail + ("\n…" if len(rows) > len(shown) else "")
                + f"\nReport date: {data.get('latest_date') or 'not provided'}.{stale} "
                "Prices are reported mandi observations, not guaranteed sale offers. Source: Agmarknet via data.gov.in.")

    if any(term in query for term in ("scheme", "yojana", "subsidy", "government support", "farmer benefit")):
        central, state_schemes = get_scheme_catalog()
        state = _chat_detect_state(query)
        candidates = central + [item for item in state_schemes if not state or item.get("state") == state]
        specific = [item for item in candidates if any(
            token in query for token in _normalize_chat_text(item.get("name", "")).split() if len(token) > 3
        )]
        chosen = specific or candidates
        if not state and not specific:
            chosen = central
        blocks = []
        for item in chosen[:8]:
            block = f"{item.get('name')}" + (f" ({item['state']})" if item.get("state") else "")
            block += f" — {item.get('category', '')}\nWhat it offers: {item.get('overview', '')}"
            if specific or len(chosen) == 1:
                block += f"\nWho may qualify: {item.get('eligibility', '')}\nHow to proceed: {item.get('how_to', '')}"
            block += f"\nOfficial information: {item.get('url', '')}"
            blocks.append(block)
        qualifier = (" These are the scheme summaries currently listed in the app; application windows, state allocations, and eligibility can change. "
                     "Use each official portal to verify the latest notice before applying.")
        prompt = "" if state else " Tell me your state for state-specific schemes."
        return "Farmer schemes" + (f" for {state}" if state else "") + ":\n\n" + "\n\n".join(blocks) + qualifier + prompt

    if "calendar" in query or "what should i do this month" in query or "farm work this month" in query:
        state = _chat_detect_state(query)
        if not state:
            return "Which state are you farming in? The Farmer Calendar needs a state to show this month’s indicative crop stages and tasks."
        district = ""
        district_match = re.search(r"\bin\s+([a-z][a-z -]{1,50}?)\s+district\b", query)
        district_match = district_match or re.search(
            r"\bdistrict(?:\s+of)?\s+([a-z][a-z -]{1,50}?)(?=\s+(?:for|crop|in)\b|[,.;?]|$)", query
        )
        if district_match:
            district = district_match.group(1).strip().title()
        crop = next((name for name in sorted(CSV_CROPS, key=len, reverse=True)
                     if _normalize_chat_text(name) in query), "")
        data, status = _chat_internal_get("/get-calendar", state=state, district=district, crop=crop)
        if status != 200:
            return data.get("error", "Calendar information is temporarily unavailable.")
        context = ", ".join(value for value in (district, crop) if value)
        parts = [f"{data.get('month')} farm calendar for {state}" + (f" ({context})" if context else "") + " (indicative):"]
        for season in data.get("seasons", []):
            parts.append(f"{season.get('season')} — {season.get('current_stage')}; crops: {season.get('crops')}. "
                         + " ".join(season.get("tasks", [])[:2]))
        parts.append("Timing varies by district, rainfall, and irrigation; confirm locally.")
        if not district or not crop:
            parts.append("Add your district and crop in the Farm Calendar for more relevant context; the underlying timing is still state-level guidance.")
        return "\n".join(parts)

    if "soil" in query or "soil type" in query:
        matches = [row for row in df_soil.to_dict(orient="records")
                   if _normalize_chat_text(str(row.get("soil_type", ""))) in query]
        if matches:
            row = matches[0]
            fields = [("Description", "description"), ("Field signs", "field_signs"),
                      ("Advantages", "advantages"), ("Limitations", "limitations"),
                      ("Best crops", "best_crops"), ("Water management", "water_management"),
                      ("Nutrient management", "nutrient_management"),
                      ("Field practices", "field_practices"), ("Pest management", "pest_management")]
            details = [f"{label}: {row[key]}" for label, key in fields if row.get(key)]
            return f"{row.get('soil_type')} soil guidance:\n" + "\n".join(details) + "\nUse a soil test for field-specific fertilizer and amendment rates."
        if any(term in query for term in ("soil type", "soil information", "soil guide", "soil types")):
            names = ", ".join(str(name) for name in df_soil["soil_type"].dropna().tolist())
            return f"The Soil Information feature covers: {names}. Ask about one soil type for its strengths, limitations, suitable crops, and management."
    return None


def _chatbot_reply_english(user_text):
    normalized = _normalize_chat_text(user_text)
    stripped = _strip_greeting_prefix(normalized)
    if not stripped or _is_social_match(stripped, CHAT_GREETING_ALIASES):
        return CHAT_GREETING_REPLY, "greeting", 1.0
    if _is_social_match(stripped, CHAT_THANKS_ALIASES):
        return "You’re welcome 😊 I’m here whenever you have another farming question.", "thanks", 1.0
    if _is_social_match(stripped, CHAT_GOODBYE_ALIASES):
        return "Goodbye! 👋 Wishing you a good day on the farm. Come back whenever you need help.", "goodbye", 1.0
    if stripped in {"who are you", "what are you", "are you a bot", "are you ai"}:
        return "I’m My Farmer AI, a farming assistant for general crop, soil, irrigation, pest, disease-screening, scheme, weather, and market-price questions. I can be wrong, so verify important field decisions with local agricultural experts.", "about", 1.0
    if any(phrase in stripped for phrase in ("what can you do", "what can you help", "what features", "all features", "help me use this app")):
        return ("I can help with the project’s features:\n"
                "• Disease Detector: screen a leaf photo against its supported crop classes — /disease\n"
                "• Government Schemes: summaries, eligibility guidance, and official portals — /schemes\n"
                "• Nearby Markets: OpenStreetMap listings around your location — /market\n"
                "• Market Prices: current Agmarknet mandi reports, including the report date — /prices\n"
                "• Weather: current Open-Meteo conditions for a village or nearby town — /weather\n"
                "• Soil Information: soil type descriptions and management — /soil\n"
                "• Farmer Calendar: seasonal crop stages and tasks by state — /calendar\n"
                "I also answer questions about irrigation, soil fertility, pests, crop diseases, crop planning, and safe integrated pest management. Add your crop, district/state, growth stage, and symptoms when relevant. For live schemes, verify current deadlines and eligibility at the linked government portal.", "about features", 1.0)

    dynamic = _chat_dynamic_answer(stripped)
    if dynamic:
        return dynamic, "live feature data", 1.0
    if _is_disease_list_request(stripped):
        item = next(entry for entry in chat_knowledge if entry["topic"] == "common disease examples")
        return item["answer"], item["topic"], 1.0

    results = _retrieve_chat_knowledge(stripped)
    if not results:
        return CHAT_CLARIFY_REPLY, "clarify", 0.0
    best_score, best_item = results[0]
    second_score = results[1][0] if len(results) > 1 else 0.0
    margin = best_score - second_score

    # Refuse weak or ambiguous matches instead of presenting a random FAQ as fact.
    if best_score < 0.43 or (best_score < 0.57 and margin < 0.035):
        return CHAT_CLARIFY_REPLY, "clarify", best_score
    return best_item["answer"], best_item["topic"], best_score


def chatbot_reply(user_text, lang="en"):
    try:
        if not str(user_text or "").strip():
            return "Please type a question. I can help with crops, soil, irrigation, pests, diseases, schemes, weather, and market prices."

        user_text_en = str(user_text)
        if lang != "en":
            try:
                user_text_en = translator.translate(user_text_en, dest="en").text
            except Exception:
                # Keep direct greeting handling useful even when translation is offline.
                if not _is_social_match(user_text_en, CHAT_GREETING_ALIASES):
                    return "I couldn’t translate that message just now. Please try again or ask briefly in English."

        answer_en, _, _ = _chatbot_reply_english(user_text_en)
        if lang != "en":
            try:
                return translator.translate(answer_en, dest=lang).text
            except Exception:
                return answer_en
        return answer_en
    except Exception:
        app.logger.exception("Farmer chatbot failed")
        return CHAT_CLARIFY_REPLY

# ---------------- Database ----------------

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get("DATABASE_URL", "sqlite:///farmers.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Farmer(db.Model):
    __tablename__ = "farmer"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    state = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(255), nullable=True)

with app.app_context():
    db.create_all()
    farmer_columns = {column["name"] for column in sqlalchemy_inspect(db.engine).get_columns("farmer")}
    if "password_hash" not in farmer_columns:
        with db.engine.begin() as connection:
            connection.execute(sql_text("ALTER TABLE farmer ADD COLUMN password_hash VARCHAR(255)"))

# ---------------- Market Prices ----------------

df_prices = pd.read_csv(os.path.join(DATA_DIR, "market_prices.csv"))
CSV_CROPS = sorted(df_prices["commodity"].dropna().astype(str).str.strip().unique(), key=str.casefold)
CSV_PRICE_STATES = sorted(df_prices["state"].dropna().astype(str).str.strip().unique(), key=str.casefold)
MANDI_PRICE_API = "https://api.dharun.dev/v1/mandi"
MANDI_COMMODITY_API = f"{MANDI_PRICE_API}/commodities"
df_soil = pd.read_csv(os.path.join(DATA_DIR, "soil_data.csv"), keep_default_na=False)

# ---------------- Weather API ----------------


# ---------------- Routes ----------------
#-----------------Welcome-----------------#
@app.route("/")
def welcome():
    return render_template("agri_feature.html", page="home")

@app.route("/welcome")
def legacy_welcome():
    return redirect(url_for("welcome"))

@app.route("/favicon.ico")
def favicon():
    # Browsers request this automatically. This app uses its in-page brand mark.
    return "", 204

@app.route("/set-language", methods=["POST"])
def set_language():
    lang = request.form.get("lang", "en")
    if lang not in SUPPORTED_LANGUAGES:
        lang = "en"
    session["lang"] = lang

    # Keep the user on the page where they changed language. Only accept a
    # local path so this form cannot be used as an open redirect.
    next_url = request.form.get("next", "")
    parsed_next = urlsplit(next_url)
    if next_url.startswith("/") and not next_url.startswith("//") and not parsed_next.netloc:
        redirect_url = next_url
    else:
        redirect_url = url_for("login")
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"redirect": redirect_url})
    return redirect(redirect_url)


@app.route("/translate-ui", methods=["POST"])
@limiter.limit("300 per 5 minutes")
def translate_ui():
    """Translate batches of visible feature-page text for the selected language."""
    payload = request.get_json(silent=True) or {}
    lang = session.get("lang", "en")
    texts = payload.get("texts", [])
    if lang not in SUPPORTED_LANGUAGES:
        lang = "en"
    if not isinstance(texts, list) or len(texts) > 60:
        return jsonify({"error": "Send at most 60 text strings per request."}), 400
    if any(not isinstance(value, str) or len(value) > 2500 for value in texts):
        return jsonify({"error": "Each text string must be at most 2,500 characters."}), 400
    if lang == "en":
        return jsonify({"translations": texts})

    missing = list(dict.fromkeys(value for value in texts if value and (lang, value) not in _ui_translation_cache))
    separator = "\nZXQSEP7F31A9\n"

    def translate_group(group, depth=0):
        """Translate many UI strings in one request while keeping their boundaries."""
        if not group:
            return []
        try:
            # googletrans' shared client is not safe for overlapping requests.
            with _ui_translation_lock:
                result = _ui_translation_translator.translate(separator.join(group), dest=lang).text
            parts = result.split(separator)
            if len(parts) == len(group):
                return parts
            raise ValueError("Translation service changed the batch separators.")
        except Exception as error:
            # A single bad or oversized phrase must not make its neighbours fall
            # back to English. Split parser/content failures to isolate the item,
            # but do not retry connection failures as many smaller requests.
            exception_module = type(error).__module__
            is_connection_error = (
                exception_module.startswith(("httpx", "httpcore"))
                or type(error).__name__ in {"TimeoutError", "ConnectionError"}
            )
            if len(group) > 1 and depth < 6 and not is_connection_error:
                midpoint = len(group) // 2
                return (translate_group(group[:midpoint], depth + 1)
                        + translate_group(group[midpoint:], depth + 1))
            app.logger.warning("UI translation group failed (%s); keeping original text for this item.", type(error).__name__)
            return [None] * len(group)

    if missing:
        translated_values = translate_group(missing)
        for original, result in zip(missing, translated_values):
            if result:
                _ui_translation_cache[(lang, original)] = result
        if len(_ui_translation_cache) > 10000:
            _ui_translation_cache.clear()

    translations = []
    failed = set()
    if missing:
        failed = {original for original, result in zip(missing, translated_values) if not result}
    for value in texts:
        if not value:
            translations.append(value)
        elif value in failed:
            # Let the browser retry only failed items instead of treating an
            # upstream googletrans outage as a successful English translation.
            translations.append(None)
        else:
            translations.append(_ui_translation_cache.get((lang, value), value))
    return jsonify({"translations": translations})
#------------------------Registration-------------------------#
@app.route("/register", methods=['GET','POST'])
@limiter.limit("5 per hour")
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        state = request.form.get('state', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        if (not name or len(name) > 100 or not state or len(state) > 100
                or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email)
                or len(email) > 100 or not re.fullmatch(r"[+0-9() -]{7,20}", phone)
                or len(password) < 12 or len(password) > 128):
            flash("Enter valid details and a password between 12 and 128 characters.")
            return redirect(url_for('register'))

        existing_user = Farmer.query.filter_by(email=email).first()
        if existing_user:
            flash("Email already registered!")
            return redirect(url_for('login'))

        farmer = Farmer(name=name, state=state, email=email, phone=phone,
                        password_hash=generate_password_hash(password))
        db.session.add(farmer)
        db.session.commit()

        session.clear()
        session.permanent = True
        session["_csrf_token"] = token_urlsafe(32)
        session['user_email'] = email
        return redirect(url_for('dashboard'))

    return render_template("register.html")
#--------------------Login-------------------#
@app.route('/login', methods=['GET','POST'])
@limiter.limit("8 per 5 minutes")
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        phone = request.form.get('phone', '').strip()
        user = Farmer.query.filter_by(email=email).first() if email else None
        authenticated = bool(user and user.password_hash and password
                             and check_password_hash(user.password_hash, password))

        # Existing pre-password accounts can set their first password once
        # using their previously required email and phone credentials.
        if user and not user.password_hash and phone and hmac.compare_digest(user.phone, phone):
            if 12 <= len(password) <= 128:
                user.password_hash = generate_password_hash(password)
                db.session.commit()
                authenticated = True

        if authenticated:
            session.clear()
            session.permanent = True
            session["_csrf_token"] = token_urlsafe(32)
            session['user_email'] = email
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid sign-in details. Existing accounts may need to set a password using their registered phone number.")
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route("/forgot-password", methods=["GET", "POST"])
@limiter.limit("5 per hour")
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        # Always show the same response to prevent account enumeration.
        if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) and len(email) <= 100:
            farmer = Farmer.query.filter_by(email=email).first()
            if farmer and farmer.password_hash:
                mail_host = os.environ.get("SMTP_HOST")
                mail_from = os.environ.get("SMTP_FROM")
                if not mail_host or not mail_from:
                    app.logger.error("Password reset requested but SMTP_HOST/SMTP_FROM are not configured.")
                else:
                    serializer = URLSafeTimedSerializer(app.secret_key, salt="agrismart-password-reset-v1")
                    token = serializer.dumps({"email": farmer.email, "password_hash": farmer.password_hash})
                    reset_path = url_for("reset_password", token=token, _external=False)
                    reset_origin = PUBLIC_BASE_URL if IS_PRODUCTION else request.host_url.rstrip("/")
                    reset_url = reset_origin + reset_path
                    message = EmailMessage()
                    message["Subject"] = "Reset your AgriSmart password"
                    message["From"] = mail_from
                    message["To"] = farmer.email
                    message.set_content(f"Use this link within 30 minutes to set a new AgriSmart password:\n\n{reset_url}\n\nIf you did not request this, ignore this email.")
                    try:
                        with smtplib.SMTP(mail_host, int(os.environ.get("SMTP_PORT", "587")), timeout=10) as smtp:
                            smtp.starttls()
                            smtp_user = os.environ.get("SMTP_USER", "")
                            if smtp_user:
                                smtp.login(smtp_user, os.environ.get("SMTP_PASSWORD", ""))
                            smtp.send_message(message)
                    except (OSError, smtplib.SMTPException, ValueError):
                        app.logger.exception("Could not deliver password reset email.")
        flash("If that account is eligible, password reset instructions will arrive by email.")
        return redirect(url_for("login"))
    return render_template("forgot_password.html")


@app.route("/reset-password/<token>", methods=["GET", "POST"])
@limiter.limit("10 per hour")
def reset_password(token):
    serializer = URLSafeTimedSerializer(app.secret_key, salt="agrismart-password-reset-v1")
    try:
        payload = serializer.loads(token, max_age=1800)
        email = payload.get("email", "")
        expected_hash = payload.get("password_hash", "")
    except (BadSignature, SignatureExpired):
        flash("That password reset link is invalid or expired. Request a new one.")
        return redirect(url_for("forgot_password"))
    farmer = Farmer.query.filter_by(email=email).first()
    if not farmer or not farmer.password_hash or not hmac.compare_digest(farmer.password_hash, expected_hash):
        flash("That password reset link is invalid or expired. Request a new one.")
        return redirect(url_for("forgot_password"))
    if request.method == "POST":
        password = request.form.get("password", "")
        if not 12 <= len(password) <= 128:
            flash("Choose a password between 12 and 128 characters.")
            return render_template("reset_password.html", token=token)
        farmer.password_hash = generate_password_hash(password)
        db.session.commit()
        flash("Password updated. Sign in with your new password.")
        return redirect(url_for("login"))
    return render_template("reset_password.html", token=token)
#------------------Logout-------------------#
@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return redirect(url_for('welcome'))
#----------------Dashboard-----------------#
@app.route("/dashboard")
def dashboard():
    if 'user_email' not in session:
        lang = session.get("lang", "en")
        flash("Please login first!")
        return redirect(url_for('login'))

    user = Farmer.query.filter_by(email=session['user_email']).first()
    return render_template("agri_feature.html", page="home", user=user)

# ---------------- Disease Detector ----------------

@app.route("/disease", methods=["GET", "POST"])
@limiter.limit("60 per 5 minutes")
def disease():
    def render_disease_page(**context):
        context["supported_diseases"] = supported_disease_classes()
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            if context.get("error"):
                return jsonify({"error": context["error"]}), 400
            diagnosis = context.get("diagnosis") or {}
            return jsonify({"diagnosis": diagnosis, "image_url": url_for("disease_upload", filename=context["image_name"]) if context.get("image_name") else None})
        return render_template("agri_feature.html", page="disease", **context)

    if request.method == "POST":
        if "image" not in request.files:
            return render_disease_page(error="No image uploaded")

        img = request.files["image"]
        if img.filename == "":
            return render_disease_page(error="No image selected")

        image_bytes = img.read(12 * 1024 * 1024 + 1)
        if len(image_bytes) > 12 * 1024 * 1024:
            return render_disease_page(error="Image is too large. Please use an image under 12 MB.")

        try:
            with Image.open(BytesIO(image_bytes)) as uploaded:
                if uploaded.width < 96 or uploaded.height < 96:
                    return render_disease_page(error="Use a clear leaf photo at least 96 × 96 pixels.")
                if uploaded.width * uploaded.height > 25_000_000:
                    return render_disease_page(error="Image dimensions are too large. Please use a smaller photo.")
                uploaded = ImageOps.exif_transpose(uploaded).convert("RGB")
                filename = f"leaf-{uuid4().hex}.jpg"
                upload_folder = os.path.join(app.instance_path, "private_uploads")
                os.makedirs(upload_folder, exist_ok=True)
                cutoff = datetime.now().timestamp() - 24 * 60 * 60
                for old_name in os.listdir(upload_folder):
                    old_path = os.path.join(upload_folder, old_name)
                    if re.fullmatch(r"leaf-[0-9a-f]{32}\.jpg", old_name) and os.path.isfile(old_path) and os.path.getmtime(old_path) < cutoff:
                        try:
                            os.remove(old_path)
                        except OSError:
                            app.logger.info("Could not remove an expired private disease upload.")
                img_path = os.path.join(upload_folder, filename)
                uploaded.save(img_path, format="JPEG", quality=92, optimize=True)
        except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError):
            return render_disease_page(error="That file could not be read as an image. Try a clear JPG, PNG, or WEBP leaf photo.")

        try:
            diagnosis = predict_disease(img_path)
        except (RuntimeError, OSError, ValueError):
            app.logger.exception("Disease prediction failed")
            return render_disease_page(error="The disease detector could not analyze this image. Please try another clear leaf photo.")

        return render_disease_page(diagnosis=diagnosis, image_name=filename)

    return render_disease_page()

@app.route("/private-uploads/<filename>")
def disease_upload(filename):
    if not re.fullmatch(r"leaf-[0-9a-f]{32}\.jpg", filename):
        return jsonify({"error": "Image not found."}), 404
    upload_folder = os.path.join(app.instance_path, "private_uploads")
    response = send_from_directory(upload_folder, filename, mimetype="image/jpeg", max_age=0)
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

# ---------------- Market ----------------

@app.route("/market")
def market():
    return render_template("agri_feature.html", page="markets")


@app.route("/api/nearby-markets", methods=["POST"])
@limiter.limit("20 per 5 minutes")
def nearby_markets():
    payload = request.get_json(silent=True) or {}
    try:
        latitude = float(payload.get("latitude"))
        longitude = float(payload.get("longitude"))
    except (TypeError, ValueError):
        return jsonify({"error": "A valid device location is required."}), 400

    if (not math.isfinite(latitude) or not math.isfinite(longitude)
            or not -90 <= latitude <= 90 or not -180 <= longitude <= 180):
        return jsonify({"error": "The location coordinates are outside the valid range."}), 400

    # Keep the public Overpass query intentionally small and user initiated.
    try:
        radius_km = float(payload.get("radius_km", 15))
    except (TypeError, ValueError):
        return jsonify({"error": "Enter a search radius from 1 to 1,000 km."}), 400
    if not math.isfinite(radius_km) or not 1 <= radius_km <= 1000:
        return jsonify({"error": "Enter a search radius from 1 to 1,000 km."}), 400
    search_radii = [radius_km]
    if radius_km > 100:
        # Keep the known nearby set even if a large Overpass circle is incomplete.
        search_radii.append(100)

    elements = []
    got_valid_response = False
    # Prefer the Asia extract, which is closer to this India-focused app and
    # does not depend on the currently overloaded main public endpoint.
    endpoints = (
        "https://ovp.dresel.systems/api-as/interpreter",
        "https://ovp.dresel.systems/api/interpreter",
        "https://overpass-api.de/api/interpreter",
    )
    for search_radius in search_radii:
        radius_m = round(search_radius * 1000)
        query = f"""[out:json][timeout:20];
(
  nwr(around:{radius_m},{latitude},{longitude})["amenity"="marketplace"];
  nwr(around:{radius_m},{latitude},{longitude})["marketplace"];
  nwr(around:{radius_m},{latitude},{longitude})["shop"~"^(farm|agrarian|wholesale|greengrocer|market)$"];
);
out center tags;"""
        for endpoint in endpoints:
            try:
                response = requests.post(
                    endpoint,
                    data={"data": query},
                    headers={"User-Agent": "SmartFarmerAssistant/1.0 (nearby-market search)"},
                    timeout=(3, 22)
                )
                response.raise_for_status()
                overpass_data = response.json()
                if not isinstance(overpass_data, dict) or overpass_data.get("remark"):
                    raise ValueError("Overpass returned an incomplete result")
                candidate = overpass_data.get("elements", [])
                if not isinstance(candidate, list):
                    raise ValueError("Overpass returned invalid results")
                got_valid_response = True
                elements.extend(candidate)
                # An empty response may reflect an endpoint's regional coverage;
                # try the next source before treating the radius as empty.
                if candidate:
                    break
            except (requests.RequestException, ValueError) as error:
                app.logger.warning("Market lookup endpoint failed (%s): %s", endpoint, type(error).__name__)

    if not got_valid_response:
        map_url = f"https://www.openstreetmap.org/#map=14/{latitude}/{longitude}"
        return jsonify({
            "error": "The nearby search service is busy right now. Open the map at your location or try again in a minute.",
            "map_url": map_url
        }), 503

    def distance_km(lat1, lon1, lat2, lon2):
        earth_radius_km = 6371.0088
        lat1, lat2 = math.radians(lat1), math.radians(lat2)
        dlat = lat2 - lat1
        dlon = math.radians(lon2 - lon1)
        value = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        return 2 * earth_radius_km * math.asin(min(1, math.sqrt(value)))

    found = []
    seen = set()
    for element in elements:
        tags = element.get("tags", {})
        name = next((tags.get(key) for key in (
            "name", "name:en", "name:te", "name:hi", "name:kn", "name:ta", "name:ml"
        ) if tags.get(key)), None)
        center = element.get("center", {})
        market_lat = element.get("lat", center.get("lat"))
        market_lon = element.get("lon", center.get("lon"))
        if not name or market_lat is None or market_lon is None:
            continue
        market_lat, market_lon = float(market_lat), float(market_lon)
        distance = distance_km(latitude, longitude, market_lat, market_lon)
        # Overpass selects ways/relations when their geometry touches the circle;
        # use their returned center for a consistent, easy-to-understand distance.
        if distance > radius_km:
            continue
        key = (name.casefold(), round(market_lat, 4), round(market_lon, 4))
        if key in seen:
            continue
        seen.add(key)
        kind = "Farm shop" if tags.get("shop") in {"farm", "agrarian"} else "Marketplace"
        found.append({
            "name": name,
            "kind": kind,
            "distance_km": round(distance, 1),
            "latitude": market_lat,
            "longitude": market_lon,
            "map_url": f"https://www.openstreetmap.org/?mlat={market_lat}&mlon={market_lon}#map=17/{market_lat}/{market_lon}"
        })

    found.sort(key=lambda item: item["distance_km"])
    return jsonify({"markets": found, "radius_km": radius_km, "count": len(found)})
#---------------prices---------------------

@app.route("/prices")
def prices():
    return render_template("agri_feature.html", page="prices", crop_names=CSV_CROPS, states=CSV_PRICE_STATES)


@app.route("/api/market-prices/catalog")
@limiter.limit("30 per 5 minutes")
@cache.cached(timeout=300, query_string=True)
def market_price_catalog():
    state = request.args.get("state", "").strip()
    params = {"limit": 1000}
    if state:
        params["state"] = state

    try:
        response = requests.get(MANDI_COMMODITY_API, params=params, timeout=(3, 12))
        response.raise_for_status()
        payload = response.json()
        current_items = payload.get("data", []) if isinstance(payload, dict) else []
        if not isinstance(current_items, list):
            raise ValueError("The price provider returned an invalid commodity list.")
    except (requests.RequestException, ValueError) as error:
        app.logger.warning("Current mandi price catalog failed: %s", type(error).__name__)
        return jsonify({"error": "Current mandi prices are temporarily unavailable. Please try again shortly."}), 503

    by_name = {}
    for item in current_items:
        name = str(item.get("commodity", "")).strip()
        if not name:
            continue
        by_name[name.casefold()] = {
            "commodity": name,
            "markets": int(item.get("markets") or 0),
            "lowest_modal_price": item.get("lowest_modal_price"),
            "highest_modal_price": item.get("highest_modal_price"),
            "date": item.get("date"),
            "has_current_price": True,
        }

    # Preserve every commodity from the project's supplied CSV as a searchable
    # option, while clearly marking those with no report in the latest feed.
    for name in CSV_CROPS:
        by_name.setdefault(name.casefold(), {
            "commodity": name,
            "markets": 0,
            "lowest_modal_price": None,
            "highest_modal_price": None,
            "date": None,
            "has_current_price": False,
        })

    source = payload.get("meta", {}).get("source", {}) if isinstance(payload, dict) else {}
    dates = [str(item.get("date")) for item in current_items if item.get("date")]
    return jsonify({
        "commodities": sorted(by_name.values(), key=lambda item: item["commodity"].casefold()),
        "latest_date": max(dates) if dates else None,
        "retrieved": source.get("retrieved"),
        "source_url": source.get("url", "https://www.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"),
        "attribution": source.get("attribution", "Mandi prices from Agmarknet, published on data.gov.in."),
        "state": state or "",
    })


@app.route("/get-price")
@app.route("/api/market-prices/quotes")
@limiter.limit("30 per 5 minutes")
@cache.cached(timeout=300, query_string=True)
def market_price_quotes():
    commodity = (request.args.get("commodity") or request.args.get("crop") or "").strip()
    state = request.args.get("state", "").strip()
    if not commodity or len(commodity) > 120:
        return jsonify({"error": "Choose a crop from the list."}), 400

    # The translated AgriSmart UI lets farmers type crop and state names in
    # their selected language. The mandi provider accepts English names.
    if session.get("lang", "en") != "en":
        try:
            values_to_translate = [commodity, state] if state else [commodity]
            with _ui_translation_lock:
                translated = [
                    _ui_translation_translator.translate(value, dest="en")
                    for value in values_to_translate
                ]
            commodity = translated[0].text.strip() or commodity
            if state and len(translated) > 1:
                state = translated[1].text.strip() or state
        except Exception as error:
            app.logger.info("Could not normalize localized mandi search (%s).", type(error).__name__)

    crop_match = next((name for name in CSV_CROPS if name.casefold() == commodity.casefold()), None)
    if crop_match:
        commodity = crop_match
    state_match = next((name for name in CSV_PRICE_STATES if name.casefold() == state.casefold()), None)
    if state_match:
        state = state_match

    params = {"commodity": commodity, "limit": 1000}
    if state:
        params["state"] = state
    try:
        response = requests.get(MANDI_PRICE_API, params=params, timeout=(3, 12))
        response.raise_for_status()
        payload = response.json()
        records = payload.get("data", []) if isinstance(payload, dict) else []
        if not isinstance(records, list):
            raise ValueError("The price provider returned invalid market prices.")

        # The provider retains only the latest 30 days. Search that supported
        # window concurrently when the commodity is absent from today's feed.
        latest_feed_date = None
        used_fallback = False
        if not records:
            catalog_params = {"limit": 1000}
            if state:
                catalog_params["state"] = state
            catalog_response = requests.get(MANDI_COMMODITY_API, params=catalog_params, timeout=(3, 12))
            catalog_response.raise_for_status()
            catalog_payload = catalog_response.json()
            catalog_records = catalog_payload.get("data", []) if isinstance(catalog_payload, dict) else []
            dates = [str(item.get("date")) for item in catalog_records if item.get("date")]
            latest_feed_date = max(dates) if dates else date.today().isoformat()
            first_date = date.fromisoformat(latest_feed_date)
            fallback_dates = [
                (first_date - timedelta(days=days_back)).isoformat()
                for days_back in range(1, 30)
            ]
            with ThreadPoolExecutor(max_workers=10) as executor:
                futures = {
                    executor.submit(
                        requests.get,
                        MANDI_PRICE_API,
                        params={**params, "date": fallback_date},
                        timeout=(3, 8),
                    ): fallback_date
                    for fallback_date in fallback_dates
                }
                dated_results = []
                for future in as_completed(futures):
                    previous_response = future.result()
                    previous_response.raise_for_status()
                    previous_payload = previous_response.json()
                    previous_records = previous_payload.get("data", []) if isinstance(previous_payload, dict) else []
                    if not isinstance(previous_records, list):
                        raise ValueError("The price provider returned invalid historical market prices.")
                    if previous_records:
                        dated_results.append((futures[future], previous_payload, previous_records))
                if dated_results:
                    _, payload, records = max(dated_results, key=lambda result: result[0])
                    used_fallback = True
    except (requests.RequestException, ValueError) as error:
        app.logger.warning("Mandi prices failed for %r: %s", commodity, type(error).__name__)
        return jsonify({"error": "Mandi prices are temporarily unavailable. Please try again shortly."}), 503

    records.sort(key=lambda item: (
        str(item.get("state", "")).casefold(),
        str(item.get("district", "")).casefold(),
        str(item.get("market", "")).casefold(),
    ))
    meta = payload.get("meta", {}) if isinstance(payload, dict) else {}
    source = meta.get("source", {})
    modal_prices = [float(item["modal_price"]) for item in records if item.get("modal_price") is not None]
    return jsonify({
        "commodity": commodity,
        "prices": records,
        "count": len(records),
        "total": int(meta.get("total") or len(records)),
        "latest_date": max((str(item.get("date")) for item in records if item.get("date")), default=None),
        "lowest_modal_price": min(modal_prices) if modal_prices else None,
        "highest_modal_price": max(modal_prices) if modal_prices else None,
        "latest_feed_date": latest_feed_date,
        "used_fallback": used_fallback,
        "retrieved": source.get("retrieved"),
        "source_url": source.get("url", "https://www.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"),
        "state": state or "",
    })


        
           


    

# ---------------- Schemes ----------------
def get_scheme_catalog():
    central_schemes = [
        {
            "name": "PM-KISAN Samman Nidhi",
            "category": "Income support",
            "overview": "A Central Sector scheme that transfers ₹6,000 per eligible landholding farmer family each year in three equal instalments directly to the family’s bank account.",
            "eligibility": "Farmer families with cultivable land recorded in their names, subject to the scheme’s exclusion rules. Institutional landholders and specified higher-income or public-office categories are excluded. Aadhaar-linked eKYC and accurate land and bank records are required for payment.",
            "benefits": "₹2,000 per instalment, normally paid every four months. State and Union Territory authorities verify beneficiary records; the portal provides registration, beneficiary status, payment status, and grievance services.",
            "how_to": "Use the official portal to register or check status. Complete eKYC and correct any land, Aadhaar, or bank details flagged by the portal; contact the state nodal officer or helpdesk for unresolved records.",
            "url": "https://pmkisan.gov.in/",
            "link_label": "Register, eKYC and check payment status"
        },
        {
            "name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
            "category": "Crop insurance",
            "overview": "Crop insurance against notified, non-preventable risks such as drought, flood, pests, disease, and specified post-harvest losses. Coverage depends on the crop, area, season, and risks notified by the state.",
            "eligibility": "Farmers growing an insured crop in a notified insurance unit during the notified season and having an insurable interest. Non-loanee farmers can enrol voluntarily. A crop loan does not by itself guarantee coverage: check the current season and bank enrolment details.",
            "benefits": "The farmer premium is capped at 2% of the sum insured for Kharif food and oilseed crops, 1.5% for Rabi food and oilseed crops, and 5% for annual commercial or horticultural crops (or the actuarial rate if lower). Claims and covered risks follow the current operational guidelines and state notification.",
            "how_to": "Check whether your crop and area are notified, calculate the premium, enrol within the season deadline, and report crop loss promptly through the official portal, insurer, or helpline 14447.",
            "url": "https://pmfby.gov.in/",
            "link_label": "Check notified crops, enrolment and claim status"
        },
        {
            "name": "Soil Health Card (SHC) Scheme",
            "category": "Soil testing and recommendations",
            "overview": "Provides a soil test report for a farm holding and crop-specific advice on nutrients, fertiliser dosage, and soil amendments. The card reports key macro- and micro-nutrients and soil properties such as pH and organic carbon.",
            "eligibility": "Farmers can seek soil sampling and testing through the state agriculture department, soil testing laboratory, or authorised collection process. The state implements the scheme and schedules sampling and card generation.",
            "benefits": "A test-based nutrient plan can help avoid over- or under-application of fertiliser, improve nutrient balance, and maintain soil health. Recommendations depend on the actual sample and crop selected.",
            "how_to": "Contact your local agriculture office or use the portal to locate services and view available soil health records. Ask for a sample from the correct field and retain the card for future crop planning.",
            "url": "https://soilhealth.dac.gov.in/",
            "link_label": "Open the official Soil Health Card portal"
        },
        {
            "name": "Kisan Credit Card (KCC)",
            "category": "Agricultural credit",
            "overview": "A revolving credit facility from participating banks for timely farm and allied-activity credit, including crop cultivation, post-harvest needs, marketing, and working capital. The bank sets the limit based on the crop, scale of finance, and borrower profile.",
            "eligibility": "Owner cultivators, joint borrowers, tenant farmers, oral lessees, sharecroppers, and eligible farmer groups can apply. KCC is also available for working capital needs in animal husbandry and fisheries through participating lenders.",
            "benefits": "Flexible access to short-term credit through a bank account/card. Interest support may apply to eligible loans under the current government interest-subvention rules; rates, limits, collateral requirements, and repayment terms must be confirmed with the lender.",
            "how_to": "Apply through a bank, regional rural bank, cooperative bank, or eligible financial institution. Ask the lender for the current application, documents, interest terms, and whether your activity and loan qualify for interest support.",
            "url": "https://www.financialservices.gov.in/agriculture-credit",
            "link_label": "Read official KCC eligibility and credit information"
        },
        {
            "name": "PM-KUSUM",
            "category": "Solar energy for agriculture",
            "overview": "Supports decentralised solar power plants, standalone solar pumps, and solarisation of existing grid-connected agricultural pumps. State agencies implement the scheme and publish application windows and approved vendors.",
            "eligibility": "Individual farmers and, depending on the component, farmer groups, water-user associations, cooperatives, panchayats, FPOs, and PACS may be eligible. Availability, contribution, capacity, and land or pump requirements are component- and state-specific.",
            "benefits": "Can reduce dependence on diesel or grid power for irrigation; under some components, eligible participants can sell surplus electricity at the applicable state-regulated tariff. Subsidy shares and financing must be confirmed against the current state notice.",
            "how_to": "Check the MNRE portal and your state implementing agency for open applications. Apply only through the state agency or vendors listed by it; do not pay an unlisted intermediary.",
            "url": "https://pmkusum.mnre.gov.in/",
            "link_label": "Check scheme components and state implementation"
        },
        {
            "name": "e-NAM (National Agriculture Market)",
            "category": "Market access",
            "overview": "An electronic trading platform connecting participating regulated mandis. It supports transparent bidding, quality-based price discovery, market and arrival information, and electronic payments for participating markets.",
            "eligibility": "Farmers can register to sell through an e-NAM mandi. The produce, market, assaying process, and trading arrangements depend on the mandi and state rules. Registration is free on the e-NAM platform according to its farmer guidance.",
            "benefits": "Access to more buyers and price information, assaying-based offers where available, and online payment options. e-NAM does not guarantee a higher price; compare bids and deductions before accepting a sale.",
            "how_to": "Register online or visit a nearby participating e-NAM mandi with identity and bank details. Ask the mandi about lot entry, assaying, fees, and payment timelines for your commodity.",
            "url": "https://www.enam.gov.in/web/stakeholders-Involved/farmers",
            "link_label": "Farmer registration and e-NAM guidance"
        },
        {
            "name": "Agriculture Infrastructure Fund (AIF)",
            "category": "Post-harvest and community infrastructure",
            "overview": "A financing facility for eligible projects such as warehouses, cold-chain and primary processing infrastructure, and community farming assets, intended to improve post-harvest management and farm-gate value realisation.",
            "eligibility": "Eligible applicants include farmers, FPOs, PACS, cooperatives, agri-entrepreneurs, startups, and other entities specified in the current guidelines. Project eligibility and lending approval are assessed by the financing institution.",
            "benefits": "The scheme guidelines provide eligible loans with 3% annual interest subvention and credit-guarantee support for qualifying loans up to the stated ceiling, subject to current scheme rules and project approval. It is project finance, not an individual cash grant.",
            "how_to": "Review the current guidelines and submit a project proposal through a participating lender or the official portal. Confirm the eligible project, loan terms, guarantee coverage, and remaining application window before investing.",
            "url": "https://agriinfra.dac.gov.in/",
            "link_label": "Open the official AIF portal and guidelines"
        },
        {
            "name": "PM Krishi Sinchayee Yojana (PMKSY) – Per Drop More Crop",
            "category": "Irrigation efficiency",
            "overview": "Promotes efficient on-farm water use, including drip and sprinkler irrigation, under the Per Drop More Crop component. The state publishes annual plans, eligible equipment, cost norms, and application arrangements.",
            "eligibility": "Farmers with eligible land and irrigation proposals may apply through the state agriculture or horticulture department. Assistance depends on the technology, crop, state plan, approved unit costs, and available allocation.",
            "benefits": "Current published guidelines describe assistance of 55% for small and marginal farmers and 45% for other farmers for eligible micro-irrigation costs, within prescribed unit costs and subject to state implementation and funding.",
            "how_to": "Contact the state department before purchasing equipment. Confirm the current subsidy, approved supplier and system, required inspection, and whether prior approval is needed.",
            "url": "https://pmksy.gov.in/",
            "link_label": "Read official PMKSY information and guidelines"
        }
    ]

    state_schemes = [
        {
            "state": "Andhra Pradesh",
            "name": "Annadata Sukhibhava – PM-KISAN",
            "category": "State income support",
            "overview": "Andhra Pradesh’s agriculture department describes this as combined state and central income support for eligible farmer families. The published state description says ₹20,000 per year per eligible farmer family, including the ₹6,000 central PM-KISAN component; it also describes support for eligible landless cultivators from the state budget.",
            "eligibility": "The state page describes cultivable landholding families and eligible RoFR cultivators, and separately landless cultivators. Final eligibility, verification, and payment depend on current state rules and registered records.",
            "benefits": "The state and central components are administered under their respective rules. Check both the state agriculture authority and PM-KISAN status; do not assume a single combined payment or that every applicant qualifies.",
            "how_to": "Use the state agriculture department information and contact the local village/mandal agriculture office for registration, records, and current payment status.",
            "url": "https://tirupati.ap.gov.in/agriculture/",
            "link_label": "Andhra Pradesh Agriculture Department information"
        },
        {
            "state": "Telangana",
            "name": "Rythu Bharosa",
            "category": "State investment support",
            "overview": "Telangana’s current investment-support scheme provides ₹12,000 per acre per year, split into ₹6,000 per acre for each crop season, according to the state’s current scheme information. It replaced the previous Rythu Bandhu program.",
            "eligibility": "Eligibility and verified land area follow current Telangana rules and land records. Cultivable land, tenant or forest-rights cases, excluded non-arable land, and required documents must be checked with the state portal or agriculture office.",
            "benefits": "Seasonal direct support to help meet input costs. The scheme’s payment lists and current notices are maintained by the state; amounts and coverage must be checked there.",
            "how_to": "Use the official Rythu Bharosa portal for current announcements and status, or contact the state agriculture department/local agriculture officer about records and enrolment.",
            "url": "https://rythubharosa.telangana.gov.in/",
            "link_label": "Open Telangana’s official Rythu Bharosa portal"
        },
        {
            "state": "Telangana",
            "name": "Rythu Bima (Farmers Group Life Insurance)",
            "category": "Life insurance",
            "overview": "A Telangana government group life-insurance scheme intended to provide financial support to a farmer’s nominated family member after the insured farmer’s death. The government’s portal explains the scheme and its claim process.",
            "eligibility": "Registration and age/land-record conditions are set by the current state guidelines. Confirm the farmer’s active enrolment and nominee details with the agriculture department.",
            "benefits": "The state portal describes a ₹5 lakh insured amount for eligible cases. Claim eligibility, documentation, and processing timelines are governed by the current scheme rules.",
            "how_to": "Check enrolment and nominee details through the official state portal or the local agriculture officer; the nominee should contact the department promptly after a death.",
            "url": "https://rythubharosa.telangana.gov.in/Default_Home.aspx",
            "link_label": "Rythu Bharosa and Rythu Bima official information"
        }
    ]
    return central_schemes, state_schemes


@app.route("/schemes")
def schemes():
    central_schemes, state_schemes = get_scheme_catalog()
    return render_template(
        "agri_feature.html", page="schemes", central_schemes=central_schemes,
        state_schemes=state_schemes
    )



# ---------------- Weather ----------------

@app.route("/weather")
def weather():
    return render_template("agri_feature.html", page="weather")

@app.route("/api/weather-news")
@limiter.limit("10 per 5 minutes")
def weather_news():
    api_key = os.environ.get("NEWS_API_KEY")
    if not api_key:
        return jsonify({"articles": [], "error": "Weather news is not configured."}), 503
    try:
        response = requests.get(
            "https://newsapi.org/v2/everything",
            params={"q": "weather", "language": "en", "pageSize": 6, "apiKey": api_key},
            timeout=(3, 10),
        )
        response.raise_for_status()
        payload = response.json()
        articles = payload.get("articles", []) if isinstance(payload, dict) else []
        return jsonify({"articles": [
            {key: article.get(key) for key in ("title", "url", "urlToImage", "source", "publishedAt", "description")}
            for article in articles if isinstance(article, dict)
        ]})
    except (requests.RequestException, ValueError) as error:
        app.logger.warning("Weather news request failed (%s).", type(error).__name__)
        return jsonify({"articles": [], "error": "Weather news is temporarily unavailable."}), 503

@app.route("/get-weather")
@limiter.limit("30 per 5 minutes")
@cache.cached(timeout=300, query_string=True)
def get_weather_api():
    try:
        latitude = request.args.get("lat", type=float)
        longitude = request.args.get("lon", type=float)
        city = (request.args.get("city") or "").strip()
        location_name = city
        fallback_used = False

        if (latitude is None) != (longitude is None):
            return jsonify({"error": "Both latitude and longitude are required."}), 400

        if latitude is not None:
            if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                return jsonify({"error": "Invalid coordinates."}), 400
            location = {"latitude": latitude, "longitude": longitude, "name": "Your location"}
            try:
                reverse_response = requests.get(
                    "https://nominatim.openstreetmap.org/reverse",
                    params={
                        "lat": latitude,
                        "lon": longitude,
                        "format": "jsonv2",
                        "zoom": 10,
                        "addressdetails": 1,
                    },
                    headers={"User-Agent": "AgriSmart/1.0 (weather location lookup)"},
                    timeout=(3, 8),
                )
                reverse_response.raise_for_status()
                address = reverse_response.json().get("address", {})
                locality = next((address.get(key) for key in (
                    "village", "hamlet", "town", "city", "municipality", "suburb", "county"
                ) if address.get(key)), None)
                district = address.get("state_district") or address.get("county")
                state_name = address.get("state")
                location_name = ", ".join(dict.fromkeys(
                    part for part in (locality, district, state_name) if part
                )) or location_name
            except (requests.RequestException, ValueError, TypeError, AttributeError):
                # Weather lookup should still work if reverse geocoding is unavailable.
                pass
            if not location_name:
                location_name = "Your location"
        else:
            if not city:
                return jsonify({"error": "Enter a place or share your location."}), 400

            geocode_url = "https://geocoding-api.open-meteo.com/v1/search"
            geo_response = requests.get(geocode_url, params={
                "name": city, "count": 10, "language": "en", "format": "json"
            }, timeout=10)
            geo_response.raise_for_status()
            candidates = geo_response.json().get("results", [])
            # Prefer a result in India when names are shared by multiple places.
            location = next((item for item in candidates if item.get("country_code") == "IN"), None)
            location = location or (candidates[0] if candidates else None)

            # If the user included a district/state, retry those broader names
            # before reporting that a village could not be located.
            if not location and "," in city:
                broader_names = [part.strip() for part in city.split(",")[1:] if part.strip()]
                for broader_name in broader_names:
                    district_response = requests.get(geocode_url, params={
                        "name": f"{broader_name}, India", "count": 10,
                        "language": "en", "format": "json"
                    }, timeout=10)
                    district_response.raise_for_status()
                    broader_candidates = district_response.json().get("results", [])
                    location = next((item for item in broader_candidates
                                     if item.get("country_code") == "IN"
                                     and (item.get("name", "").casefold() == broader_name.casefold()
                                          or item.get("admin2", "").casefold() == broader_name.casefold())), None)
                    if location:
                        location_name = f"{city.split(',')[0].strip()} (weather for {location.get('name')})"
                        fallback_used = True
                        break

            # Gandlapenta is in Sri Sathya Sai district; Kadiri is a nearby
            # geocoded town in that district if the village name is unavailable.
            if not location and city.casefold().startswith("gandlapenta"):
                district_response = requests.get(geocode_url, params={
                    "name": "Kadiri, Andhra Pradesh, India", "count": 10,
                    "language": "en", "format": "json"
                }, timeout=10)
                district_response.raise_for_status()
                district_candidates = district_response.json().get("results", [])
                location = next((item for item in district_candidates
                                 if item.get("country_code") == "IN"
                                 and item.get("admin2") == "Sri Sathya Sai"), None)
                if location:
                    location_name = "Gandlapenta (nearest town: Kadiri)"
                    fallback_used = True

            if not location:
                return jsonify({
                    "error": "Place not found. Try the village's mandal, district, or nearest town."
                }), 404

            if not fallback_used:
                location_name = ", ".join(filter(None, [
                    location.get("name"), location.get("admin2"), location.get("admin1")
                ])) or city

        weather_response = requests.get("https://api.open-meteo.com/v1/forecast", params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum",
            "forecast_days": 7,
            "temperature_unit": "celsius",
            "wind_speed_unit": "kmh",
            "timezone": "auto"
        }, timeout=10)
        weather_response.raise_for_status()
        payload = weather_response.json()
        current = payload.get("current", {})
        if "temperature_2m" not in current:
            return jsonify({"error": "Weather data is temporarily unavailable for this place."}), 502

        code = current.get("weather_code")
        conditions = {
            0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
            45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle", 53: "Drizzle",
            55: "Dense drizzle", 56: "Freezing drizzle", 57: "Heavy freezing drizzle",
            61: "Slight rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain",
            67: "Heavy freezing rain", 71: "Slight snow", 73: "Snow", 75: "Heavy snow",
            77: "Snow grains", 80: "Rain showers", 81: "Rain showers", 82: "Heavy rain showers",
            85: "Snow showers", 86: "Heavy snow showers", 95: "Thunderstorm",
            96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail"
        }
        daily = payload.get("daily", {})
        forecast = []
        for index, forecast_date in enumerate(daily.get("time", [])):
            forecast.append({
                "date": forecast_date,
                "condition": conditions.get((daily.get("weather_code") or [None] * 7)[index], "Weather conditions unavailable"),
                "high_c": (daily.get("temperature_2m_max") or [None] * 7)[index],
                "low_c": (daily.get("temperature_2m_min") or [None] * 7)[index],
                "rain_chance_pct": (daily.get("precipitation_probability_max") or [None] * 7)[index],
                "rain_mm": (daily.get("precipitation_sum") or [None] * 7)[index],
            })
        return jsonify({
            "city": location_name,
            "temp": current.get("temperature_2m"),
            "feels_like": current.get("apparent_temperature"),
            "humidity": current.get("relative_humidity_2m"),
            "wind_kmh": current.get("wind_speed_10m"),
            "rain_mm": current.get("precipitation", 0),
            "condition": conditions.get(code, "Weather conditions unavailable"),
            "observed_at": current.get("time"),
            "timezone": payload.get("timezone", "UTC"),
            "fallback_used": fallback_used,
            "source": "Open-Meteo",
            "forecast": forecast,
        })
    except requests.RequestException:
        return jsonify({"error": "Weather service is temporarily unavailable. Please try again."}), 503
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid location details."}), 400

# ---------------- Farmer AI ----------------

@app.route("/farmer-ai")
def farmer_ai():
    return render_template("agri_feature.html", page="assistant")

@app.route("/chat", methods=["POST"])
@limiter.limit("30 per 5 minutes")
def chat():
    data = request.get_json(silent=True) or {}
    user_msg = str(data.get("message", "")).strip()
    if len(user_msg) > 2000:
        return jsonify({"status": "error", "reply": "Please keep your message under 2,000 characters."}), 413
    lang = data.get("lang") or session.get("lang", "en")
    if lang not in SUPPORTED_LANGUAGES:
        lang = session.get("lang", "en")

    reply = chatbot_reply(user_msg, lang)

    return jsonify({
        "status": "success",
        "reply": reply
    })

# ---------------- Soil ----------------

@app.route("/soil")
def soil():
    soil_profiles = df_soil.to_dict(orient="records")
    return render_template("agri_feature.html", page="soil", soil_profiles=soil_profiles)

@app.route("/get-soil")
@limiter.limit("60 per 5 minutes")
@cache.cached(timeout=3600, query_string=True)
def get_soil():
    soil_type = request.args.get("soil", "").strip()
    result = df_soil[df_soil["soil_type"] == soil_type]

    if result.empty:
        return jsonify({"error": "Soil data not found"}), 404

    return jsonify(result.iloc[0].to_dict())

# ---------------- Calendar ----------------

@app.route("/calendar")
def calendar():
    return render_template("agri_feature.html", page="calendar")

@app.route("/get-calendar")
@limiter.limit("30 per 5 minutes")
@cache.cached(timeout=3600, query_string=True)
def get_calendar():
    state = request.args.get("state", "").strip()
    district = request.args.get("district", "").strip()[:100]
    crop_requested = request.args.get("crop", "").strip()[:100]
    if not state:
        return jsonify({"error": "Select a state to view its calendar."}), 400

    try:
        df_cal = pd.read_csv(os.path.join(DATA_DIR, "farming_calendar.csv"))
        result = df_cal[(df_cal["state"] == state) & (df_cal["season"].str.lower() != "season")]
        result = result.drop_duplicates(subset=["state", "season"], keep="last")
        if result.empty:
            return jsonify({"error": "No calendar data found for this state."}), 404

        now = datetime.now(ZoneInfo("Asia/Kolkata"))
        month = now.month
        crop_examples = {
            "Andhra Pradesh": {"Kharif": "rice, cotton, groundnut, red gram and black gram", "Rabi": "rice, maize, groundnut, chickpea and sunflower"},
            "Telangana": {"Kharif": "rice, cotton, maize, soybean and red gram", "Rabi": "rice, chickpea, maize and oilseeds"},
            "Karnataka": {"Kharif": "rice, ragi, maize, cotton, groundnut and pigeon pea", "Rabi": "sorghum, chickpea, wheat and safflower"},
            "Tamil Nadu": {"Kharif": "rice, millets, groundnut, cotton and pulses", "Rabi": "rice, maize, groundnut and pulses"},
            "Kerala": {"Kharif": "rice, banana, tubers and vegetables", "Rabi": "rice, pulses, vegetables and tubers"},
            "Assam": {"Kharif": "rice, maize, jute and pulses", "Rabi": "rice, mustard, pulses and vegetables"},
            "Bihar": {"Kharif": "rice, maize, millets and pulses", "Rabi": "wheat, maize, chickpea, lentil and mustard"},
            "Chhattisgarh": {"Kharif": "rice, maize, millets and pulses", "Rabi": "chickpea, wheat, linseed and vegetables"},
            "Gujarat": {"Kharif": "groundnut, cotton, pearl millet, maize and pigeon pea", "Rabi": "wheat, chickpea, mustard and cumin"},
            "Haryana": {"Kharif": "rice, cotton, pearl millet and maize", "Rabi": "wheat, mustard, chickpea and barley"},
            "Himachal Pradesh": {"Kharif": "maize, rice, pulses and vegetables", "Rabi": "wheat, barley, mustard and peas"},
            "Jharkhand": {"Kharif": "rice, maize, millets and pulses", "Rabi": "mustard, chickpea, lentil and vegetables"},
            "Madhya Pradesh": {"Kharif": "soybean, maize, cotton and pigeon pea", "Rabi": "wheat, chickpea, lentil and mustard"},
            "Maharashtra": {"Kharif": "cotton, soybean, pearl millet, groundnut and pigeon pea", "Rabi": "chickpea, wheat, jowar and safflower"},
            "Odisha": {"Kharif": "rice, maize, pulses and groundnut", "Rabi": "rice, pulses, mustard and vegetables"},
            "Punjab": {"Kharif": "rice, maize, cotton and pearl millet", "Rabi": "wheat, mustard, chickpea and barley"},
            "Rajasthan": {"Kharif": "pearl millet, maize, pulses, sesame and cotton", "Rabi": "wheat, mustard, chickpea and barley"},
            "Uttar Pradesh": {"Kharif": "rice, maize, pearl millet and pulses", "Rabi": "wheat, chickpea, lentil, mustard and peas"},
            "West Bengal": {"Kharif": "rice, jute, maize and pulses", "Rabi": "rice, potato, mustard, pulses and vegetables"}
        }
        common_crops = {
            "Kharif": "rice, maize, millets, pulses and locally suitable oilseeds",
            "Rabi": "wheat, rice, chickpea, mustard, lentil and seasonal vegetables"
        }
        task_guidance = {
            "Sowing window": [
                "Choose a locally recommended crop and variety suited to your soil, water and season length.",
                "Use viable certified seed; check germination and follow local guidance for seed treatment.",
                "Sow when soil moisture and the local forecast are suitable; record the sowing date and variety."
            ],
            "Planting window": [
                "Check crop establishment and fill gaps early where recommended.",
                "Control weeds early and keep drains open after heavy rain; avoid water stress during establishment.",
                "Base nutrient applications on a soil test and the crop package of practices; avoid blanket doses."
            ],
            "Harvest window": [
                "Harvest at crop-specific maturity and, where possible, choose a dry-weather window.",
                "Dry, clean and store produce safely; protect grain and seed from moisture and storage pests.",
                "Record yield, input costs and sale price to improve next season's plan."
            ],
            "Crop growth and field care": [
                "Inspect fields regularly for weeds, pest damage, disease and nutrient stress; identify the cause before acting.",
                "Irrigate according to crop stage, soil moisture and rainfall; avoid waterlogging and unnecessary irrigation.",
                "Use integrated pest management; use only locally approved products when an extension expert confirms they are needed."
            ]
        }

        month_number = {name[:3].lower(): number for number, name in enumerate(
            ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], 1
        )}
        def months_in_window(value):
            parts = [part.strip()[:3].lower() for part in str(value).split("-")]
            start = month_number.get(parts[0]) if parts else None
            end = month_number.get(parts[1]) if len(parts) > 1 else start
            if not start or not end:
                return []
            months, cursor = [], start
            while True:
                months.append(cursor)
                if cursor == end:
                    return months
                cursor = cursor % 12 + 1

        seasons = []
        for season in result.to_dict(orient="records"):
            active = []
            for field, label in (("sowing", "Sowing window"), ("planting", "Planting window"), ("harvest", "Harvest window")):
                if month in months_in_window(season.get(field)):
                    active.append(label)
            stage = " and ".join(active) if active else "Crop growth and field care"
            crops = crop_requested or crop_examples.get(state, {}).get(season["season"], common_crops.get(season["season"], "locally recommended crops"))
            tasks = [task for period in (active or ["Crop growth and field care"]) for task in task_guidance[period]]
            seasons.append({
                **season,
                "crops": crops,
                "current_stage": stage,
                "is_current": bool(active),
                "tasks": tasks,
                "general_advice": [
                    "Dates are indicative; rainfall, irrigation, altitude and district conditions can shift the crop window.",
                    "Confirm varieties, seed rates and fertilizer doses with your soil test and nearest Krishi Vigyan Kendra (KVK)."
                ]
            })
        return jsonify({
            "state": state,
            "district": district,
            "crop": crop_requested,
            "month": now.strftime("%B"),
            "seasons": seasons,
            "guidance_scope": "State-level seasonal guide. District and crop inputs personalize the display only; timing is not a district forecast.",
        })
    except (OSError, ValueError, KeyError):
        app.logger.exception("Could not build farmer calendar for %s", state)
        return jsonify({"error": "Calendar information is temporarily unavailable."}), 500
# ---------------- Run ----------------

if __name__ == "__main__":
    # Keep local startup predictable: no interactive debugger or duplicate
    # model loading from the development reloader.
    # Werkzeug's INFO access log is noisy for local use; application warnings
    # and errors remain visible through Flask's own logger.
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    print("\n" + "=" * 54)
    print("  AgriSmart is live at: \033[1;92mhttp://127.0.0.1:5000\033[0m")
    print("=" * 54 + "\n", flush=True)
    app.run(host="127.0.0.1", debug=False, use_reloader=False)
