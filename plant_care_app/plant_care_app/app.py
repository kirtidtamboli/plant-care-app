from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from groq import Groq
import base64
import os
from PIL import Image
import io
import json
import re

load_dotenv()

app = Flask(__name__)
groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

PLANT_DATABASE = {
    "monstera": {
        "name": "Monstera", "scientific": "Monstera deliciosa",
        "family": "Araceae", "origin": "Central America",
        "emoji": "🌿", "difficulty": "Easy",
        "watering": "Every 1-2 weeks. Allow soil to dry out between waterings. Water less in winter.",
        "sunlight": "Bright indirect light. Avoid direct sun which burns leaves.",
        "soil": "Well-draining potting mix with perlite. Slightly acidic pH 5.5-7.",
        "temperature": "18-30°C. Keep away from cold drafts.",
        "humidity": "High humidity 60%+. Mist leaves or use a humidifier.",
        "fertilizer": "Monthly in spring/summer with balanced liquid fertilizer.",
        "pruning": "Prune yellow or damaged leaves. Trim to control size in spring.",
        "problems": "Yellow leaves = overwatering. Brown tips = low humidity. Root rot = poor drainage.",
        "toxicity": "⚠️ Toxic to pets and humans if ingested.",
        "facts": "The iconic split leaves are called fenestrations. They help the plant survive tropical storms by letting wind pass through!"
    },
    "rose": {
        "name": "Rose", "scientific": "Rosa spp.",
        "family": "Rosaceae", "origin": "Asia",
        "emoji": "🌹", "difficulty": "Medium",
        "watering": "2-3 times per week in summer, once a week in winter. Water at base, not leaves.",
        "sunlight": "Full sun, at least 6 hours of direct sunlight daily.",
        "soil": "Rich, well-draining loamy soil. pH 6.0-6.5.",
        "temperature": "15-25°C ideal. Hardy in most climates.",
        "humidity": "Moderate. Avoid wetting foliage to prevent fungal diseases.",
        "fertilizer": "Every 2 weeks during growing season with rose-specific fertilizer.",
        "pruning": "Prune in early spring. Deadhead spent blooms to encourage more flowers.",
        "problems": "Black spot, aphids, powdery mildew. Ensure good air circulation.",
        "toxicity": "✅ Non-toxic to humans. Mildly toxic to pets.",
        "facts": "Roses have been cultivated for over 5,000 years! There are over 300 species and tens of thousands of cultivars."
    },
    "tulsi": {
        "name": "Tulsi (Holy Basil)", "scientific": "Ocimum tenuiflorum",
        "family": "Lamiaceae", "origin": "Indian Subcontinent",
        "emoji": "🌱", "difficulty": "Easy",
        "watering": "Every 2-3 days. Keep soil moist but not waterlogged.",
        "sunlight": "Full sun, 6-8 hours daily. Great for Indian balconies!",
        "soil": "Well-draining fertile soil. pH 6.0-7.5.",
        "temperature": "20-35°C. Perfect for Indian climate.",
        "humidity": "Moderate to high. Regular misting helps.",
        "fertilizer": "Monthly with organic compost or neem cake.",
        "pruning": "Pinch flower buds regularly to encourage bushy growth and more leaves.",
        "problems": "Root rot from overwatering. Aphids and whiteflies in monsoon season.",
        "toxicity": "✅ Completely safe. Used in Ayurvedic medicine and cooking.",
        "facts": "Tulsi is sacred in Hindu tradition. It has powerful antimicrobial and adaptogenic properties. Growing it at home is believed to purify the air!"
    },
    "snake plant": {
        "name": "Snake Plant", "scientific": "Sansevieria trifasciata",
        "family": "Asparagaceae", "origin": "West Africa",
        "emoji": "🪴", "difficulty": "Easy",
        "watering": "Every 2-6 weeks. One of the most drought-tolerant plants. Less in winter.",
        "sunlight": "Tolerates low light but grows best in indirect bright light.",
        "soil": "Sandy, well-draining cactus mix. Hates soggy soil.",
        "temperature": "15-35°C. Very adaptable.",
        "humidity": "Low to moderate. Handles dry indoor air very well.",
        "fertilizer": "Once or twice a year with a diluted balanced fertilizer.",
        "pruning": "Remove damaged leaves at the base. Very minimal pruning needed.",
        "problems": "Root rot from overwatering is the #1 issue. Rarely gets pests.",
        "toxicity": "⚠️ Mildly toxic to cats and dogs.",
        "facts": "NASA studies showed snake plants remove toxins like formaldehyde and benzene from air. They also release oxygen at night — perfect bedroom plant!"
    },
    "aloe vera": {
        "name": "Aloe Vera", "scientific": "Aloe barbadensis miller",
        "family": "Asphodelaceae", "origin": "Arabian Peninsula",
        "emoji": "🌵", "difficulty": "Easy",
        "watering": "Every 2-3 weeks in summer, once a month in winter. Deep but infrequent.",
        "sunlight": "Bright indirect to direct sun. 6+ hours ideal.",
        "soil": "Sandy cactus/succulent mix with excellent drainage.",
        "temperature": "13-27°C. Frost sensitive.",
        "humidity": "Low. Perfect for dry climates.",
        "fertilizer": "Once in spring with diluted succulent fertilizer.",
        "pruning": "Remove outer leaves from base as needed. Cut off brown tips.",
        "problems": "Overwatering causes mushy leaves and root rot. Too little sun causes leggy growth.",
        "toxicity": "⚠️ Toxic to pets if ingested. Gel is safe for human skin use.",
        "facts": "Aloe vera gel has been used medicinally for 6,000 years! Ancient Egyptians called it the 'plant of immortality'. The gel is 99% water!"
    },
    "peace lily": {
        "name": "Peace Lily", "scientific": "Spathiphyllum wallisii",
        "family": "Araceae", "origin": "Tropical Americas",
        "emoji": "🌸", "difficulty": "Easy",
        "watering": "Once a week. It will droop slightly when thirsty — a helpful signal!",
        "sunlight": "Low to medium indirect light. One of few flowering plants for low light.",
        "soil": "Rich, well-draining potting mix. Keep slightly moist.",
        "temperature": "18-30°C. No cold drafts.",
        "humidity": "High humidity preferred. Mist regularly.",
        "fertilizer": "Every 6 weeks in growing season with balanced fertilizer.",
        "pruning": "Remove spent blooms and yellow leaves at the base.",
        "problems": "Brown leaf tips = low humidity or fluoride in water. Yellow leaves = overwatering.",
        "toxicity": "⚠️ Toxic to cats, dogs, and children. Keep out of reach.",
        "facts": "Peace lilies are one of NASA's top air-purifying plants! They can remove ammonia, benzene, and formaldehyde from your home."
    },
    "pothos": {
        "name": "Pothos", "scientific": "Epipremnum aureum",
        "family": "Araceae", "origin": "Southeast Asia",
        "emoji": "🌿", "difficulty": "Easy",
        "watering": "Every 1-2 weeks. Let top inch of soil dry out.",
        "sunlight": "Low to bright indirect light. Very adaptable.",
        "soil": "Standard well-draining potting mix.",
        "temperature": "15-30°C.",
        "humidity": "Average household humidity is fine.",
        "fertilizer": "Monthly in spring/summer.",
        "pruning": "Trim long vines to encourage bushiness. Very easy to propagate in water!",
        "problems": "Yellow leaves = overwatering. Leggy growth = needs more light.",
        "toxicity": "⚠️ Toxic to pets and children.",
        "facts": "Pothos is nicknamed 'Devil's Ivy' because it stays green even in the dark! It's nearly impossible to kill and is perfect for beginners."
    },
    "spider plant": {
        "name": "Spider Plant", "scientific": "Chlorophytum comosum",
        "family": "Asparagaceae", "origin": "Southern Africa",
        "emoji": "🌱", "difficulty": "Easy",
        "watering": "Once a week in summer, every 2 weeks in winter.",
        "sunlight": "Indirect bright to moderate light. Avoid direct harsh sun.",
        "soil": "Well-draining all-purpose potting mix.",
        "temperature": "13-27°C.",
        "humidity": "Average. Tolerates dry air well.",
        "fertilizer": "Every 2 weeks in spring/summer.",
        "pruning": "Remove brown tips. Cut off spiderettes to propagate new plants!",
        "problems": "Brown tips = fluoride sensitivity (use filtered water). Root bound = needs repotting.",
        "toxicity": "✅ Safe for pets and children. One of the safest houseplants!",
        "facts": "Spider plants produce baby plants called spiderettes that hang down like spiders on a web! They're also mildly hallucinogenic to cats (like catnip)."
    },
    "cactus": {
        "name": "Cactus", "scientific": "Cactaceae family",
        "family": "Cactaceae", "origin": "Americas",
        "emoji": "🌵", "difficulty": "Easy",
        "watering": "Every 2-4 weeks in summer, once a month or less in winter.",
        "sunlight": "Full direct sun, 4-6+ hours daily.",
        "soil": "Sandy, gritty cactus mix with excellent drainage.",
        "temperature": "15-35°C. Tolerates extreme heat.",
        "humidity": "Very low. Desert conditions.",
        "fertilizer": "Once in spring with low-nitrogen cactus fertilizer.",
        "pruning": "Minimal. Remove dead or damaged sections carefully.",
        "problems": "Root rot from overwatering. Etiolation (stretching) from insufficient light.",
        "toxicity": "✅ Generally non-toxic but spines cause physical injury!",
        "facts": "Cacti can store hundreds of liters of water in their stems! The saguaro cactus can live for 200 years and grow to 12 meters tall."
    },
    "fiddle leaf fig": {
        "name": "Fiddle Leaf Fig", "scientific": "Ficus lyrata",
        "family": "Moraceae", "origin": "West Africa",
        "emoji": "🌳", "difficulty": "Hard",
        "watering": "Every 7-10 days. Let top 2 inches dry out. Consistent schedule is key.",
        "sunlight": "Bright indirect light. 6+ hours. Rotate monthly for even growth.",
        "soil": "Well-draining potting mix with perlite.",
        "temperature": "16-24°C. Hates drafts and temperature changes.",
        "humidity": "Moderate to high, 30-65%.",
        "fertilizer": "Monthly in spring/summer with high-nitrogen fertilizer.",
        "pruning": "Minimal. Remove damaged leaves. Notch stem to encourage branching.",
        "problems": "Very dramatic — drops leaves when stressed. Brown spots = root rot or bacterial infection.",
        "toxicity": "⚠️ Mildly toxic to pets and humans. Sap can irritate skin.",
        "facts": "Fiddle leaf figs are notoriously finicky — they hate being moved! Find a good spot and leave them there. They can grow up to 15 meters in the wild."
    },
    "lavender": {
        "name": "Lavender", "scientific": "Lavandula angustifolia",
        "family": "Lamiaceae", "origin": "Mediterranean",
        "emoji": "💜", "difficulty": "Medium",
        "watering": "Every 1-2 weeks. Drought tolerant once established. Never overwater.",
        "sunlight": "Full sun, 6-8 hours of direct sun daily.",
        "soil": "Sandy, alkaline, well-draining soil. pH 6.5-7.5.",
        "temperature": "15-25°C. Cold hardy but hates humidity.",
        "humidity": "Low. Good air circulation is essential.",
        "fertilizer": "Lightly in spring only. Too much fertilizer reduces fragrance.",
        "pruning": "Prune after flowering. Cut back by 1/3 to maintain shape.",
        "problems": "Root rot in wet soil. Shab (fungal disease) in humid conditions.",
        "toxicity": "✅ Safe for humans. Mildly toxic to cats and dogs.",
        "facts": "Lavender has been used for 2,500 years! Ancient Romans used it to scent baths. The scent reduces anxiety and improves sleep."
    },
    "bamboo": {
        "name": "Lucky Bamboo", "scientific": "Dracaena sanderiana",
        "family": "Asparagaceae", "origin": "Central Africa",
        "emoji": "🎋", "difficulty": "Easy",
        "watering": "Change water every 1-2 weeks if growing in water. Keep 2-3cm of water always.",
        "sunlight": "Indirect light. Direct sun scorches leaves.",
        "soil": "Can grow in just water with pebbles, or well-draining soil.",
        "temperature": "18-35°C.",
        "humidity": "Moderate. Mist occasionally.",
        "fertilizer": "Few drops of liquid fertilizer in water every month.",
        "pruning": "Trim yellow leaves. Cut stems to desired height with clean scissors.",
        "problems": "Yellow leaves = too much sun or fluoride in water. Use filtered water.",
        "toxicity": "⚠️ Toxic to cats and dogs.",
        "facts": "Lucky Bamboo is not actually bamboo! In Feng Shui, 3 stalks = happiness, 5 = wealth, 7 = health!"
    },
    "sunflower": {
        "name": "Sunflower", "scientific": "Helianthus annuus",
        "family": "Asteraceae", "origin": "North America",
        "emoji": "🌻", "difficulty": "Easy",
        "watering": "Once a week. Deep watering at the base. Drought tolerant once mature.",
        "sunlight": "Full sun, 6-8 hours minimum. They literally follow the sun!",
        "soil": "Well-draining, slightly acidic soil. pH 6.0-7.5.",
        "temperature": "21-26°C. Frost sensitive.",
        "humidity": "Low to moderate.",
        "fertilizer": "Monthly with low-nitrogen fertilizer.",
        "pruning": "Deadhead to encourage more blooms in branching varieties.",
        "problems": "Powdery mildew, birds eating seeds, downy mildew.",
        "toxicity": "✅ Completely safe for humans and pets. Seeds are edible!",
        "facts": "Young sunflowers track the sun from east to west! A single sunflower head is actually made of up to 2,000 tiny flowers called florets."
    },
    "orchid": {
        "name": "Orchid", "scientific": "Orchidaceae family",
        "family": "Orchidaceae", "origin": "Worldwide tropical regions",
        "emoji": "🌺", "difficulty": "Medium",
        "watering": "Every 7-10 days. Soak roots then let drain completely. Never let sit in water.",
        "sunlight": "Bright indirect light. East or west facing window is ideal.",
        "soil": "Special orchid bark mix, NOT regular potting soil.",
        "temperature": "18-24°C day, 13-18°C night (cool nights trigger blooming!).",
        "humidity": "50-70%. Use a pebble tray with water.",
        "fertilizer": "Weekly with diluted orchid fertilizer.",
        "pruning": "After blooms fall, cut spike above a node to encourage reblooming.",
        "problems": "Root rot from overwatering. No blooms = needs temperature drop at night.",
        "toxicity": "✅ Non-toxic to pets and humans.",
        "facts": "Orchids are the largest family of flowering plants with 25,000+ species! Vanilla flavoring comes from an orchid!"
    },
    "jasmine": {
        "name": "Jasmine", "scientific": "Jasminum sambac",
        "family": "Oleaceae", "origin": "South Asia",
        "emoji": "🌼", "difficulty": "Medium",
        "watering": "2-3 times a week in summer, once a week in winter.",
        "sunlight": "Full sun to partial shade. 4-6 hours of direct sun.",
        "soil": "Well-draining, fertile soil. pH 6.0-7.0.",
        "temperature": "20-33°C. Loves warm Indian climate!",
        "humidity": "Moderate to high.",
        "fertilizer": "Every 2 weeks in growing season with phosphorus-rich fertilizer.",
        "pruning": "After flowering, trim back by 1/3. Encourages more blooms.",
        "problems": "Spider mites in dry weather. Scale insects on stems.",
        "toxicity": "✅ Generally safe. Some species may cause mild reaction.",
        "facts": "Jasmine is the national flower of Pakistan and Indonesia. In India, mogra is used in garlands, hair decorations, and religious ceremonies!"
    },
    "mint": {
        "name": "Mint", "scientific": "Mentha spp.",
        "family": "Lamiaceae", "origin": "Mediterranean / Asia",
        "emoji": "🌿", "difficulty": "Easy",
        "watering": "Every 2-3 days. Likes moist soil. Don't let it dry out completely.",
        "sunlight": "Partial to full sun. 3-6 hours daily.",
        "soil": "Rich, moist, well-draining soil. pH 6.0-7.0.",
        "temperature": "18-25°C.",
        "humidity": "Moderate to high.",
        "fertilizer": "Monthly with balanced fertilizer.",
        "pruning": "Pinch tips regularly to prevent flowering and encourage bushy growth.",
        "problems": "Mint rust (orange spots). Spider mites. Spreads aggressively — grow in containers!",
        "toxicity": "✅ Safe for humans. Toxic to dogs and cats in large amounts.",
        "facts": "Mint spreads so aggressively it can take over a garden! Always grow in containers. Ancient Greeks and Romans used mint to scent their baths!"
    },
    "rubber plant": {
        "name": "Rubber Plant", "scientific": "Ficus elastica",
        "family": "Moraceae", "origin": "South/Southeast Asia",
        "emoji": "🌳", "difficulty": "Easy",
        "watering": "Every 1-2 weeks. Let top inch dry. Wipe leaves with damp cloth.",
        "sunlight": "Bright indirect light. Can tolerate some direct morning sun.",
        "soil": "Well-draining all-purpose potting mix.",
        "temperature": "15-30°C.",
        "humidity": "Average to high.",
        "fertilizer": "Monthly in spring/summer.",
        "pruning": "Prune in spring to control height and encourage branching.",
        "problems": "Yellow leaves = overwatering. Dropping leaves = cold drafts or low light.",
        "toxicity": "⚠️ Toxic to pets. Sap irritates skin — wear gloves when pruning.",
        "facts": "Rubber plants were once the primary source of natural rubber! They can grow up to 30 meters in the wild."
    },
    "money plant": {
        "name": "Money Plant", "scientific": "Epipremnum aureum / Pothos",
        "family": "Araceae", "origin": "Southeast Asia",
        "emoji": "💚", "difficulty": "Easy",
        "watering": "Once a week. Let soil dry slightly between waterings.",
        "sunlight": "Low to bright indirect light. Very adaptable.",
        "soil": "Standard potting mix with good drainage.",
        "temperature": "15-30°C. Perfect for Indian homes.",
        "humidity": "Average household humidity is fine.",
        "fertilizer": "Monthly in growing season.",
        "pruning": "Trim long vines. Can be propagated easily in water.",
        "problems": "Yellow leaves = overwatering. Pale leaves = needs more light.",
        "toxicity": "⚠️ Mildly toxic to pets and children.",
        "facts": "In Feng Shui, money plant is believed to bring good luck and prosperity! It is one of the most popular houseplants in India."
    },
    "tomato": {
        "name": "Tomato", "scientific": "Solanum lycopersicum",
        "family": "Solanaceae", "origin": "South America",
        "emoji": "🍅", "difficulty": "Medium",
        "watering": "Daily in summer. Keep soil consistently moist. Mulch to retain moisture.",
        "sunlight": "Full sun, 8+ hours daily. Essential for fruit production.",
        "soil": "Rich, well-draining soil with compost. pH 6.0-6.8.",
        "temperature": "21-27°C. Fruit won't set above 35°C.",
        "humidity": "Moderate. Good airflow prevents disease.",
        "fertilizer": "Weekly with tomato-specific fertilizer once flowering starts.",
        "pruning": "Remove suckers for indeterminate varieties. Stake for support.",
        "problems": "Blight, blossom end rot (calcium deficiency), hornworms.",
        "toxicity": "✅ Fruit is safe. Leaves and stems are mildly toxic.",
        "facts": "Tomatoes are technically a fruit (berry)! There are over 10,000 varieties. They were originally thought to be poisonous in Europe!"
    },
    "hibiscus": {
        "name": "Hibiscus", "scientific": "Hibiscus rosa-sinensis",
        "family": "Malvaceae", "origin": "Asia",
        "emoji": "🌺", "difficulty": "Easy",
        "watering": "Daily in summer, every 2 days in winter. Loves water!",
        "sunlight": "Full sun, 6+ hours. More sun = more flowers.",
        "soil": "Well-draining fertile soil. pH 6.0-7.0.",
        "temperature": "20-35°C. Thrives in Indian climate!",
        "humidity": "Moderate to high.",
        "fertilizer": "Every 2 weeks with high-potassium fertilizer for more blooms.",
        "pruning": "Prune by 1/3 in early spring. Pinch tips for bushier growth.",
        "problems": "Aphids, mealybugs, and spider mites. Bud drop from sudden temperature change.",
        "toxicity": "✅ Safe for humans. Flowers are edible and used in Hibiscus tea!",
        "facts": "Hibiscus is the national flower of Malaysia. In India, it is used in Hindu worship and Ayurvedic hair care!"
    },
    "fern": {
        "name": "Boston Fern", "scientific": "Nephrolepis exaltata",
        "family": "Lomariopsidaceae", "origin": "Tropical regions worldwide",
        "emoji": "🌿", "difficulty": "Medium",
        "watering": "Every 2-3 days. Keep soil consistently moist. Never let dry out.",
        "sunlight": "Indirect bright light. No direct sun.",
        "soil": "Peat-based, moisture-retaining potting mix.",
        "temperature": "15-24°C. Sensitive to temperature extremes.",
        "humidity": "Very high, 50-80%. Mist daily or use humidifier.",
        "fertilizer": "Monthly in growing season with diluted liquid fertilizer.",
        "pruning": "Remove dead fronds at base. Divide crowded plants.",
        "problems": "Brown fronds = low humidity. Yellow fronds = overwatering. Scale insects.",
        "toxicity": "✅ Non-toxic to pets and humans.",
        "facts": "Ferns are ancient plants — they have been on Earth for 360 million years, predating dinosaurs! They reproduce via spores, not seeds or flowers."
    }
}

def find_plant(query):
    query = query.lower().strip()
    if query in PLANT_DATABASE:
        return PLANT_DATABASE[query]
    for key, plant in PLANT_DATABASE.items():
        if query in key or key in query:
            return plant
        if query in plant["name"].lower() or query in plant["scientific"].lower():
            return plant
    query_words = query.split()
    for key, plant in PLANT_DATABASE.items():
        for word in query_words:
            if len(word) > 3 and (word in key or word in plant["name"].lower()):
                return plant
    return None

def get_suggestions(query):
    query = query.lower()
    suggestions = []
    for key, plant in PLANT_DATABASE.items():
        score = sum(1 for c in query if c in key)
        suggestions.append((score, plant["name"]))
    suggestions.sort(reverse=True)
    return [s[1] for s in suggestions[:5]]

def encode_image(image_file):
    img = Image.open(image_file)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/search", methods=["POST"])
def search_plant():
    data = request.get_json()
    query = data.get("query", "").strip()
    if not query:
        return jsonify({"error": "Please enter a plant name"}), 400

    # First try local database
    plant = find_plant(query)
    if plant:
        return jsonify({"found": True, "plant": plant, "source": "database"})

    # If not found in database, ask Groq AI
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": """You are a plant expert. When given a plant name, return ONLY a valid JSON object with these exact keys:
name, scientific, family, origin, emoji, difficulty, watering, sunlight, soil, temperature, humidity, fertilizer, pruning, problems, toxicity, facts.
No extra text, no markdown, just the raw JSON object."""
                },
                {
                    "role": "user",
                    "content": f"Give me complete care info for: {query}"
                }
            ],
            max_tokens=1024
        )
        raw = response.choices[0].message.content.strip()
        # Clean any markdown if present
        raw = re.sub(r"```json|```", "", raw).strip()
        plant_data = json.loads(raw)
        return jsonify({"found": True, "plant": plant_data, "source": "ai"})
    except Exception as e:
        suggestions = get_suggestions(query)
        return jsonify({"found": False, "message": f"Plant '{query}' not found.", "suggestions": suggestions})

@app.route("/all-plants", methods=["GET"])
def all_plants():
    plants = [{"key": k, "name": v["name"], "emoji": v["emoji"], "difficulty": v["difficulty"], "scientific": v["scientific"]} for k, v in PLANT_DATABASE.items()]
    return jsonify({"plants": plants})

@app.route("/random", methods=["GET"])
def random_plant():
    import random
    plant = random.choice(list(PLANT_DATABASE.values()))
    return jsonify({"found": True, "plant": plant})

@app.route("/health-tips", methods=["POST"])
def health_tips():
    data = request.get_json()
    symptoms = data.get("symptoms", [])
    symptom_guide = {
        "yellow_leaves": {
            "title": "Yellow Leaves",
            "causes": ["Overwatering (most common)", "Underwatering", "Too little light", "Nutrient deficiency", "Natural aging (lower leaves)"],
            "solutions": ["Check soil moisture — let it dry between waterings", "Move to brighter location", "Feed with balanced fertilizer", "Check for root rot — trim black/mushy roots", "Remove yellowed leaves to redirect plant energy"]
        },
        "brown_tips": {
            "title": "Brown Leaf Tips",
            "causes": ["Low humidity", "Fluoride/chlorine in tap water", "Over-fertilizing", "Underwatering"],
            "solutions": ["Increase humidity — mist or use pebble tray", "Use filtered/rainwater", "Flush soil with water to remove salt buildup", "Water more consistently"]
        },
        "drooping": {
            "title": "Drooping / Wilting",
            "causes": ["Underwatering", "Overwatering (roots can't absorb water)", "Too much direct sun", "Root bound", "Temperature stress"],
            "solutions": ["Check soil — water if dry, reduce if soggy", "Move away from harsh direct sun", "Check if roots are coming out of drainage holes (repot if so)", "Keep away from AC/heater vents"]
        },
        "no_growth": {
            "title": "No Growth / Stunted",
            "causes": ["Insufficient light", "Root bound", "Nutrient deficiency", "Dormancy (winter)"],
            "solutions": ["Move to brighter location", "Repot into larger container", "Start monthly fertilizing in spring", "Be patient — plants grow slowly in winter"]
        },
        "pests": {
            "title": "Pests",
            "causes": ["Overwatering", "Poor air circulation", "New plant brought in pests", "Dry conditions (spider mites)"],
            "solutions": ["Isolate affected plant immediately", "Wipe leaves with neem oil solution", "Spray with diluted dish soap + water", "Use systemic insecticide for severe infestations", "Improve air circulation"]
        },
        "root_rot": {
            "title": "Root Rot",
            "causes": ["Overwatering", "Poor drainage", "Wrong soil type"],
            "solutions": ["Remove plant from pot immediately", "Trim all black/brown/mushy roots with sterile scissors", "Let roots air dry for a few hours", "Repot in fresh, well-draining soil", "Water much less going forward"]
        }
    }
    tips = [symptom_guide[s] for s in symptoms if s in symptom_guide]
    if not tips:
        tips = list(symptom_guide.values())
    return jsonify({"tips": tips})

@app.route("/identify", methods=["POST"])
def identify_plant():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    try:
        img_b64 = encode_image(file)
        response = groq_client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}
                        },
                        {
                            "type": "text",
                            "text": """You are a plant expert. Look at this image and:
1. 🌿 Identify the plant (common name and scientific name)
2. 📊 Confidence level (High / Medium / Low)
3. 💧 Watering frequency
4. ☀️ Sunlight needs
5. 🌱 Soil type
6. 🌡️ Temperature range
7. 🧪 Fertilizing schedule
8. 🐛 Common problems and solutions
9. ✨ Fun fact about this plant
10. 🐾 Toxicity info (safe for pets/children or not)

Format with emojis and clear sections. If you cannot identify the plant, say so honestly."""
                        }
                    ]
                }
            ],
            max_tokens=1024
        )
        return jsonify({"result": response.choices[0].message.content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/scan", methods=["POST"])
def scan_plant():
    if "image" not in request.files:
        return jsonify({"error": "No image captured"}), 400
    file = request.files["image"]
    try:
        img_b64 = encode_image(file)
        response = groq_client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}
                        },
                        {
                            "type": "text",
                            "text": """Quick plant scan! Give me:
1. 🌿 Plant name (common + scientific)
2. ✅ Health status — does it look healthy? Any visible issues?
3. 💧 Immediate care tip — what does this plant need right now?
4. ⭐ Care difficulty (Easy / Medium / Hard)
5. 🏠 Best location in home
Keep it concise and actionable!"""
                        }
                    ]
                }
            ],
            max_tokens=512
        )
        return jsonify({"result": response.choices[0].message.content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/health-check", methods=["POST"])
def health_check():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    file = request.files["image"]
    try:
        img_b64 = encode_image(file)
        response = groq_client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}
                        },
                        {
                            "type": "text",
                            "text": """You are a plant doctor. Analyze the health of this plant:
🏥 Health Diagnosis:
- Overall health score (1-10)
- Visible symptoms (yellowing, spots, wilting, etc.)
- Likely cause of any issues

💊 Treatment Plan:
- Immediate actions needed
- Step-by-step recovery guide

⚠️ Warning Signs to Watch

✅ Prevention Tips

Be specific and practical!"""
                        }
                    ]
                }
            ],
            max_tokens=768
        )
        return jsonify({"result": response.choices[0].message.content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("🌿 PlantCare App starting...")
    print("📍 Open http://localhost:5000")
    app.run(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
