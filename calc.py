"""Fertilizer & medicine calculator: data + logic.
Doses are typical label / extension values. The product label and the local agriculture officer (KVK) always win."""
ACRE_PER_HA = 2.471

# key: (name_en, name_hi, unit, dose per litre of water)
CHEM = {
    "mancozeb": ("Mancozeb 75% WP", "मैन्कोज़ेब 75% WP", "g", 2.5),
    "chlorothalonil": ("Chlorothalonil 75% WP", "क्लोरोथैलोनिल 75% WP", "g", 2.0),
    "copper": ("Copper Oxychloride 50% WP", "कॉपर ऑक्सीक्लोराइड 50% WP", "g", 3.0),
    "captan": ("Captan 50% WP", "कैप्टान 50% WP", "g", 2.0),
    "metalaxyl": ("Metalaxyl 8% + Mancozeb 64% WP", "मेटालैक्सिल 8% + मैन्कोज़ेब 64% WP", "g", 2.5),
    "propiconazole": ("Propiconazole 25% EC", "प्रोपिकोनाज़ोल 25% EC", "ml", 1.0),
    "hexaconazole": ("Hexaconazole 5% EC", "हेक्साकोनाज़ोल 5% EC", "ml", 2.0),
    "sulfur": ("Wettable Sulfur 80% WP", "घुलनशील सल्फर 80% WP", "g", 2.5),
    "strepto": ("Streptocycline (use together with copper)", "स्ट्रेप्टोसाइक्लिन (कॉपर के साथ)", "g", 0.1),
    "abamectin": ("Abamectin 1.8% EC", "एबामेक्टिन 1.8% EC", "ml", 1.0),
    "neem": ("Neem oil (1500 ppm)", "नीम तेल (1500 ppm)", "ml", 5.0),
    "imidacloprid": ("Imidacloprid 17.8% SL", "इमिडाक्लोप्रिड 17.8% SL", "ml", 0.3),
}
PLANS = {  # class name -> (chemicals, note key)
    "Apple___Apple_scab": (["mancozeb", "captan"], None),
    "Apple___Black_rot": (["captan", "copper"], None),
    "Apple___Cedar_apple_rust": (["mancozeb"], None),
    "Cherry_(including_sour)___Powdery_mildew": (["sulfur", "hexaconazole"], "sulfur"),
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": (["mancozeb", "propiconazole"], None),
    "Corn_(maize)___Common_rust_": (["mancozeb", "propiconazole"], None),
    "Corn_(maize)___Northern_Leaf_Blight": (["mancozeb", "propiconazole"], None),
    "Grape___Black_rot": (["mancozeb", "copper"], None),
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": (["mancozeb", "copper"], None),
    "Orange___Haunglongbing_(Citrus_greening)": (["imidacloprid"], "vector"),
    "Peach___Bacterial_spot": (["copper", "strepto"], None),
    "Pepper,_bell___Bacterial_spot": (["copper", "strepto"], None),
    "Potato___Early_blight": (["mancozeb", "chlorothalonil"], None),
    "Potato___Late_blight": (["metalaxyl", "chlorothalonil"], None),
    "Squash___Powdery_mildew": (["sulfur", "hexaconazole"], "sulfur"),
    "Strawberry___Leaf_scorch": (["captan", "copper"], None),
    "Tomato___Bacterial_spot": (["copper", "strepto"], None),
    "Tomato___Early_blight": (["mancozeb", "chlorothalonil"], None),
    "Tomato___Late_blight": (["metalaxyl", "chlorothalonil"], None),
    "Tomato___Leaf_Mold": (["chlorothalonil", "mancozeb"], None),
    "Tomato___Septoria_leaf_spot": (["chlorothalonil", "mancozeb"], None),
    "Tomato___Spider_mites Two-spotted_spider_mite": (["abamectin", "neem"], None),
    "Tomato___Target_Spot": (["chlorothalonil", "mancozeb"], None),
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": (["imidacloprid", "neem"], "vector"),
}
NO_CURE = {  # no spray helps
    "Grape___Esca_(Black_Measles)": ("No spray cures Esca. Cut out dead or infected wood in dry weather and protect the cuts. Ask your horticulture officer.",
                                     "एस्का का कोई छिड़काव इलाज नहीं है। सूखे मौसम में मृत या संक्रमित लकड़ी काटें और कटे हिस्से सुरक्षित करें। उद्यान अधिकारी से सलाह लें।"),
    "Tomato___Tomato_mosaic_virus": ("No chemical cures a virus. Uproot and destroy infected plants and wash hands and tools with soap.",
                                     "विषाणु रोग का कोई रासायनिक इलाज नहीं है। संक्रमित पौधे उखाड़कर नष्ट करें और हाथ-औज़ार साबुन से धोएं।"),
}
NOTES = {
    "sulfur": ("Do not spray sulfur when the temperature is above 32 °C; it can burn the leaves.",
               "तापमान 32 °C से ऊपर हो तो सल्फर का छिड़काव न करें, पत्ते जल सकते हैं।"),
    "vector": ("This only controls the insect that spreads the disease. Infected plants or trees cannot be cured.",
               "यह सिर्फ रोग फैलाने वाले कीट को रोकता है। संक्रमित पौधे या पेड़ ठीक नहीं होते।"),
}
WOODY = {"Apple", "Cherry", "Grape", "Orange", "Peach", "Blueberry", "Raspberry"}
SPRAY_ML = {"annual": {"young": 50, "medium": 100, "mature": 200}, "woody": {"young": 500, "medium": 2000, "mature": 5000}}
# crop: (N, P2O5, K2O kg per hectare, default plants per hectare) - annual crops only
NPK = {
    "Tomato": (120, 60, 60, 37000), "Potato": (150, 60, 100, 83000), "Corn (maize)": (120, 60, 40, 83000),
    "Pepper, bell": (120, 60, 60, 37000), "Strawberry": (100, 60, 60, 55000), "Squash": (100, 50, 50, 11000),
    "Soybean": (30, 60, 40, 444000),
}
PRODUCTS = {"urea": ("Urea (46% N)", "यूरिया (46% N)"), "dap": ("DAP (18-46-0)", "डीएपी (18-46-0)"), "mop": ("MOP / Potash (60% K₂O)", "एमओपी / पोटाश (60% K₂O)")}

def default_ppa(crop):
    return round(NPK[crop][3] / ACRE_PER_HA) if crop in NPK else None

def compute(crop, cls, stage, plants, ppa):
    out = {"plants": plants, "treatment": None, "nutrition": None}
    if cls in NO_CURE:
        out["treatment"] = {"none": True, "msg_en": NO_CURE[cls][0], "msg_hi": NO_CURE[cls][1]}
    elif cls in PLANS:
        keys, note = PLANS[cls]
        ml = SPRAY_ML["woody" if crop in WOODY else "annual"].get(stage, 100)
        chems = []
        for k in keys:
            en, hi, unit, dose = CHEM[k]
            per_plant = dose * ml / 1000
            chems.append({"name": en, "name_hi": hi, "unit": unit, "dose_per_l": dose,
                          "per_plant": round(per_plant, 3), "total": round(per_plant * plants, 1)})
        out["treatment"] = {"none": False, "chems": chems, "ml_per_plant": ml, "liquid_l": round(ml * plants / 1000, 1),
                            "note_en": NOTES[note][0] if note else "", "note_hi": NOTES[note][1] if note else ""}
    if crop in NPK:
        n, p, k, pph = NPK[crop]
        pph = ppa * ACRE_PER_HA if ppa else pph
        dap = p / 0.46                                   # kg/ha
        urea = max(n - dap * 0.18, 0) / 0.46
        mop = k / 0.60
        prods = []
        for key, kg_ha in (("urea", urea), ("dap", dap), ("mop", mop)):
            g_plant = kg_ha * 1000 / pph
            prods.append({"name": PRODUCTS[key][0], "name_hi": PRODUCTS[key][1], "per_acre_kg": round(kg_ha / ACRE_PER_HA, 1),
                          "per_plant_g": round(g_plant, 1), "per_plant_ok": g_plant >= 0.5, "total_g": round(g_plant * plants)})
        out["nutrition"] = {"products": prods}
    return out