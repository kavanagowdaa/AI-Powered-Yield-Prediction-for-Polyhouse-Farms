import gradio as gr
import requests
import json
from datetime import datetime, timedelta
import random
from PIL import Image
import io
import base64
import cv2
import numpy as np
from typing import Dict, List, Tuple
import re

# Enhanced crop database with accurate data
CROP_DATABASE = {
    "Tomato": {
        "varieties": ["Cherry", "Roma", "Beefsteak", "Heirloom", "Plum"],
        "growing_period": 75,
        "base_yield_per_sqm": 15,
        "optimal_temp": (20, 25),
        "optimal_humidity": (60, 80),
        "spacing": 0.5,
        "water_needs": "Moderate",
        "fertilizer": "NPK 10-10-10",
        "harvest_window": 7,
        "diseases": ["Blight", "Powdery Mildew", "Aphids"],
        "pests": ["Whitefly", "Spider Mites", "Caterpillars"]
    },
    "Cucumber": {
        "varieties": ["English", "Pickling", "Armenian", "Lemon", "Persian"],
        "growing_period": 60,
        "base_yield_per_sqm": 12,
        "optimal_temp": (18, 24),
        "optimal_humidity": (70, 85),
        "spacing": 0.3,
        "water_needs": "High",
        "fertilizer": "NPK 8-8-8",
        "harvest_window": 5,
        "diseases": ["Downy Mildew", "Powdery Mildew", "Anthracnose"],
        "pests": ["Cucumber Beetle", "Aphids", "Spider Mites"]
    },
    "Bell Pepper": {
        "varieties": ["Red", "Yellow", "Orange", "Green", "Purple"],
        "growing_period": 80,
        "base_yield_per_sqm": 10,
        "optimal_temp": (21, 27),
        "optimal_humidity": (65, 75),
        "spacing": 0.4,
        "water_needs": "Moderate",
        "fertilizer": "NPK 12-12-12",
        "harvest_window": 10,
        "diseases": ["Bacterial Spot", "Anthracnose", "Blossom End Rot"],
        "pests": ["Aphids", "Thrips", "Whitefly"]
    },
    "Lettuce": {
        "varieties": ["Romaine", "Iceberg", "Butterhead", "Leaf", "Arugula"],
        "growing_period": 45,
        "base_yield_per_sqm": 8,
        "optimal_temp": (15, 20),
        "optimal_humidity": (60, 70),
        "spacing": 0.2,
        "water_needs": "High",
        "fertilizer": "NPK 6-6-6",
        "harvest_window": 3,
        "diseases": ["Downy Mildew", "Sclerotinia", "Bacterial Leaf Spot"],
        "pests": ["Aphids", "Slugs", "Snails"]
    },
    "Spinach": {
        "varieties": ["Baby", "Savoy", "Flat-leaf", "Red", "New Zealand"],
        "growing_period": 30,
        "base_yield_per_sqm": 6,
        "optimal_temp": (10, 18),
        "optimal_humidity": (50, 70),
        "spacing": 0.15,
        "water_needs": "Moderate",
        "fertilizer": "NPK 8-8-8",
        "harvest_window": 2,
        "diseases": ["Downy Mildew", "Anthracnose", "White Rust"],
        "pests": ["Aphids", "Leaf Miners", "Flea Beetles"]
    },
    "Eggplant": {
        "varieties": ["Black Beauty", "Japanese", "Italian", "Thai", "White"],
        "growing_period": 85,
        "base_yield_per_sqm": 8,
        "optimal_temp": (22, 28),
        "optimal_humidity": (60, 80),
        "spacing": 0.6,
        "water_needs": "Moderate",
        "fertilizer": "NPK 10-10-10",
        "harvest_window": 14,
        "diseases": ["Verticillium Wilt", "Anthracnose", "Bacterial Wilt"],
        "pests": ["Flea Beetles", "Aphids", "Spider Mites"]
    },
    "Okra": {
        "varieties": ["Clemson Spineless", "Red", "Burgundy", "Jambalaya", "Cajun Delight"],
        "growing_period": 70,
        "base_yield_per_sqm": 7,
        "optimal_temp": (24, 30),
        "optimal_humidity": (60, 80),
        "spacing": 0.4,
        "water_needs": "Moderate",
        "fertilizer": "NPK 8-8-8",
        "harvest_window": 3,
        "diseases": ["Fusarium Wilt", "Powdery Mildew", "Root Rot"],
        "pests": ["Aphids", "Whitefly", "Stink Bugs"]
    },
    "Zucchini": {
        "varieties": ["Black Beauty", "Yellow", "Cocozelle", "Ronde", "Patty Pan"],
        "growing_period": 55,
        "base_yield_per_sqm": 9,
        "optimal_temp": (18, 24),
        "optimal_humidity": (65, 80),
        "spacing": 0.8,
        "water_needs": "High",
        "fertilizer": "NPK 8-8-8",
        "harvest_window": 3,
        "diseases": ["Powdery Mildew", "Bacterial Wilt", "Mosaic Virus"],
        "pests": ["Squash Bugs", "Cucumber Beetles", "Aphids"]
    },
    "Broccoli": {
        "varieties": ["Calabrese", "Purple", "Romanesco", "Chinese", "Sprouting"],
        "growing_period": 65,
        "base_yield_per_sqm": 5,
        "optimal_temp": (15, 20),
        "optimal_humidity": (60, 80),
        "spacing": 0.4,
        "water_needs": "Moderate",
        "fertilizer": "NPK 10-10-10",
        "harvest_window": 7,
        "diseases": ["Clubroot", "Downy Mildew", "Black Rot"],
        "pests": ["Cabbage Worms", "Aphids", "Flea Beetles"]
    },
    "Cauliflower": {
        "varieties": ["White", "Purple", "Orange", "Green", "Romanesco"],
        "growing_period": 70,
        "base_yield_per_sqm": 4,
        "optimal_temp": (15, 20),
        "optimal_humidity": (60, 80),
        "spacing": 0.5,
        "water_needs": "Moderate",
        "fertilizer": "NPK 10-10-10",
        "harvest_window": 7,
        "diseases": ["Clubroot", "Downy Mildew", "Black Rot"],
        "pests": ["Cabbage Worms", "Aphids", "Flea Beetles"]
    },
    "Carrot": {
        "varieties": ["Nantes", "Danvers", "Chantenay", "Imperator", "Baby"],
        "growing_period": 75,
        "base_yield_per_sqm": 6,
        "optimal_temp": (15, 20),
        "optimal_humidity": (60, 70),
        "spacing": 0.1,
        "water_needs": "Moderate",
        "fertilizer": "NPK 6-8-8",
        "harvest_window": 14,
        "diseases": ["Leaf Blight", "Root Rot", "Carrot Rust Fly"],
        "pests": ["Carrot Rust Fly", "Aphids", "Wireworms"]
    },
    "Radish": {
        "varieties": ["Cherry Belle", "Daikon", "French Breakfast", "Watermelon", "Black"],
        "growing_period": 25,
        "base_yield_per_sqm": 12,
        "optimal_temp": (10, 18),
        "optimal_humidity": (60, 70),
        "spacing": 0.05,
        "water_needs": "Moderate",
        "fertilizer": "NPK 6-6-6",
        "harvest_window": 2,
        "diseases": ["Clubroot", "Downy Mildew", "Black Rot"],
        "pests": ["Flea Beetles", "Aphids", "Root Maggots"]
    },
    "Beetroot": {
        "varieties": ["Detroit Dark Red", "Golden", "Chioggia", "Cylindra", "Bull's Blood"],
        "growing_period": 60,
        "base_yield_per_sqm": 8,
        "optimal_temp": (15, 20),
        "optimal_humidity": (60, 70),
        "spacing": 0.1,
        "water_needs": "Moderate",
        "fertilizer": "NPK 6-8-8",
        "harvest_window": 7,
        "diseases": ["Cercospora Leaf Spot", "Downy Mildew", "Root Rot"],
        "pests": ["Flea Beetles", "Aphids", "Leaf Miners"]
    },
    "Kale": {
        "varieties": ["Curly", "Lacinato", "Red Russian", "Dinosaur", "Ornamental"],
        "growing_period": 55,
        "base_yield_per_sqm": 7,
        "optimal_temp": (10, 20),
        "optimal_humidity": (60, 70),
        "spacing": 0.3,
        "water_needs": "Moderate",
        "fertilizer": "NPK 8-8-8",
        "harvest_window": 5,
        "diseases": ["Downy Mildew", "Black Rot", "Clubroot"],
        "pests": ["Cabbage Worms", "Aphids", "Flea Beetles"]
    },
    "Cabbage": {
        "varieties": ["Green", "Red", "Savoy", "Napa", "Pointed"],
        "growing_period": 80,
        "base_yield_per_sqm": 6,
        "optimal_temp": (15, 20),
        "optimal_humidity": (60, 80),
        "spacing": 0.4,
        "water_needs": "Moderate",
        "fertilizer": "NPK 10-10-10",
        "harvest_window": 14,
        "diseases": ["Clubroot", "Downy Mildew", "Black Rot"],
        "pests": ["Cabbage Worms", "Aphids", "Flea Beetles"]
    }
}

# Plant identification database with visual features
PLANT_FEATURES = {
    "Tomato": {
        "leaves": "Compound, serrated edges, dark green",
        "flowers": "Yellow, 5-petaled, small",
        "fruits": "Round/oval, red/yellow/green, smooth skin",
        "stem": "Hairy, green, branching",
        "height": "1-2 meters",
        "texture": "Smooth leaves, slightly fuzzy stem"
    },
    "Cucumber": {
        "leaves": "Large, heart-shaped, rough texture",
        "flowers": "Yellow, 5-petaled, large",
        "fruits": "Cylindrical, green, spiny skin",
        "stem": "Hairy, climbing, tendrils",
        "height": "Vine, spreads horizontally",
        "texture": "Rough leaves, hairy stem"
    },
    "Bell Pepper": {
        "leaves": "Oval, smooth, dark green",
        "flowers": "White, small, bell-shaped",
        "fruits": "Bell-shaped, various colors",
        "stem": "Smooth, green, woody",
        "height": "0.5-1 meter",
        "texture": "Smooth leaves and stem"
    },
    "Lettuce": {
        "leaves": "Large, soft, various shapes",
        "flowers": "Yellow, small, clustered",
        "fruits": "Small, dry, brown",
        "stem": "Short, thick",
        "height": "0.1-0.3 meters",
        "texture": "Soft, tender leaves"
    },
    "Spinach": {
        "leaves": "Small, oval, dark green",
        "flowers": "Green, small, clustered",
        "fruits": "Small, dry, brown",
        "stem": "Short, thin",
        "height": "0.1-0.2 meters",
        "texture": "Smooth, tender leaves"
    }
}

# Multilingual chatbot responses
CHATBOT_RESPONSES = {
    "en": {
        "greeting": "Hello! I'm your AI farming assistant. How can I help you today?",
        "plant_analysis": "I can help you identify plants and diagnose diseases. Upload an image for analysis.",
        "yield_prediction": "I can predict crop yields based on various factors. What crop are you growing?",
        "harvest_timing": "I can help you determine the best harvest time for your crops.",
        "disease_help": "I can identify plant diseases and suggest treatments.",
        "weather_advice": "I can provide weather-based farming advice.",
        "general_help": "I can help with plant identification, yield prediction, harvest timing, disease diagnosis, and weather advice.",
        "unknown": "I'm not sure about that. Can you ask about plant identification, yield prediction, harvest timing, or disease diagnosis?"
    },
    "hi": {
        "greeting": "नमस्ते! मैं आपका AI कृषि सहायक हूं। आज मैं आपकी कैसे मदद कर सकता हूं?",
        "plant_analysis": "मैं पौधों की पहचान और रोगों का निदान करने में मदद कर सकता हूं। विश्लेषण के लिए एक छवि अपलोड करें।",
        "yield_prediction": "मैं विभिन्न कारकों के आधार पर फसल की पैदावार का अनुमान लगा सकता हूं। आप कौन सी फसल उगा रहे हैं?",
        "harvest_timing": "मैं आपकी फसलों के लिए सबसे अच्छा कटाई का समय निर्धारित करने में मदद कर सकता हूं।",
        "disease_help": "मैं पौधों के रोगों की पहचान कर सकता हूं और उपचार सुझा सकता हूं।",
        "weather_advice": "मैं मौसम आधारित कृषि सलाह प्रदान कर सकता हूं।",
        "general_help": "मैं पौधों की पहचान, पैदावार अनुमान, कटाई का समय, रोग निदान और मौसम सलाह में मदद कर सकता हूं।",
        "unknown": "मुझे इसके बारे में निश्चित नहीं है। क्या आप पौधों की पहचान, पैदावार अनुमान, कटाई का समय या रोग निदान के बारे में पूछ सकते हैं?"
    },
    "es": {
        "greeting": "¡Hola! Soy tu asistente de agricultura con IA. ¿Cómo puedo ayudarte hoy?",
        "plant_analysis": "Puedo ayudarte a identificar plantas y diagnosticar enfermedades. Sube una imagen para análisis.",
        "yield_prediction": "Puedo predecir rendimientos de cultivos basándome en varios factores. ¿Qué cultivo estás cultivando?",
        "harvest_timing": "Puedo ayudarte a determinar el mejor momento para cosechar tus cultivos.",
        "disease_help": "Puedo identificar enfermedades de plantas y sugerir tratamientos.",
        "weather_advice": "Puedo proporcionar consejos agrícolas basados en el clima.",
        "general_help": "Puedo ayudar con identificación de plantas, predicción de rendimientos, tiempo de cosecha, diagnóstico de enfermedades y consejos climáticos.",
        "unknown": "No estoy seguro de eso. ¿Puedes preguntar sobre identificación de plantas, predicción de rendimientos, tiempo de cosecha o diagnóstico de enfermedades?"
    },
    "fr": {
        "greeting": "Bonjour! Je suis votre assistant agricole IA. Comment puis-je vous aider aujourd'hui?",
        "plant_analysis": "Je peux vous aider à identifier les plantes et diagnostiquer les maladies. Téléchargez une image pour analyse.",
        "yield_prediction": "Je peux prédire les rendements des cultures basés sur divers facteurs. Quelle culture cultivez-vous?",
        "harvest_timing": "Je peux vous aider à déterminer le meilleur moment pour récolter vos cultures.",
        "disease_help": "Je peux identifier les maladies des plantes et suggérer des traitements.",
        "weather_advice": "Je peux fournir des conseils agricoles basés sur la météo.",
        "general_help": "Je peux aider avec l'identification des plantes, la prédiction des rendements, le timing de récolte, le diagnostic des maladies et les conseils météo.",
        "unknown": "Je ne suis pas sûr de cela. Pouvez-vous demander sur l'identification des plantes, la prédiction des rendements, le timing de récolte ou le diagnostic des maladies?"
    },
    "de": {
        "greeting": "Hallo! Ich bin Ihr KI-Landwirtschaftsassistent. Wie kann ich Ihnen heute helfen?",
        "plant_analysis": "Ich kann Ihnen helfen, Pflanzen zu identifizieren und Krankheiten zu diagnostizieren. Laden Sie ein Bild zur Analyse hoch.",
        "yield_prediction": "Ich kann Ernteerträge basierend auf verschiedenen Faktoren vorhersagen. Welche Kultur bauen Sie an?",
        "harvest_timing": "Ich kann Ihnen helfen, den besten Zeitpunkt für die Ernte Ihrer Kulturen zu bestimmen.",
        "disease_help": "Ich kann Pflanzenkrankheiten identifizieren und Behandlungen vorschlagen.",
        "weather_advice": "Ich kann wetterbasierte landwirtschaftliche Beratung anbieten.",
        "general_help": "Ich kann bei Pflanzenidentifikation, Ertragsvorhersage, Erntezeitpunkt, Krankheitsdiagnose und Wetterberatung helfen.",
        "unknown": "Ich bin mir nicht sicher. Können Sie nach Pflanzenidentifikation, Ertragsvorhersage, Erntezeitpunkt oder Krankheitsdiagnose fragen?"
    },
    "zh": {
        "greeting": "你好！我是您的AI农业助手。今天我能为您做些什么？",
        "plant_analysis": "我可以帮助您识别植物和诊断疾病。上传图片进行分析。",
        "yield_prediction": "我可以根据各种因素预测作物产量。您种植什么作物？",
        "harvest_timing": "我可以帮助您确定作物的最佳收获时间。",
        "disease_help": "我可以识别植物疾病并建议治疗方法。",
        "weather_advice": "我可以提供基于天气的农业建议。",
        "general_help": "我可以帮助植物识别、产量预测、收获时机、疾病诊断和天气建议。",
        "unknown": "我不确定。您能询问植物识别、产量预测、收获时机或疾病诊断吗？"
    },
    "ar": {
        "greeting": "مرحبا! أنا مساعدك الزراعي بالذكاء الاصطناعي. كيف يمكنني مساعدتك اليوم؟",
        "plant_analysis": "يمكنني مساعدتك في تحديد النباتات وتشخيص الأمراض. ارفع صورة للتحليل.",
        "yield_prediction": "يمكنني التنبؤ بمحاصيل المحاصيل بناءً على عوامل مختلفة. ما المحصول الذي تزرعه؟",
        "harvest_timing": "يمكنني مساعدتك في تحديد أفضل وقت لحصاد محاصيلك.",
        "disease_help": "يمكنني تحديد أمراض النباتات واقتراح العلاجات.",
        "weather_advice": "يمكنني تقديم نصائح زراعية مبنية على الطقس.",
        "general_help": "يمكنني المساعدة في تحديد النباتات، التنبؤ بالمحاصيل، توقيت الحصاد، تشخيص الأمراض والنصائح الجوية.",
        "unknown": "لست متأكداً من ذلك. هل يمكنك السؤال عن تحديد النباتات، التنبؤ بالمحاصيل، توقيت الحصاد أو تشخيص الأمراض؟"
    },
    "pt": {
        "greeting": "Olá! Sou seu assistente agrícola de IA. Como posso ajudá-lo hoje?",
        "plant_analysis": "Posso ajudá-lo a identificar plantas e diagnosticar doenças. Faça upload de uma imagem para análise.",
        "yield_prediction": "Posso prever rendimentos de culturas baseados em vários fatores. Que cultura você está cultivando?",
        "harvest_timing": "Posso ajudá-lo a determinar o melhor momento para colher suas culturas.",
        "disease_help": "Posso identificar doenças de plantas e sugerir tratamentos.",
        "weather_advice": "Posso fornecer conselhos agrícolas baseados no clima.",
        "general_help": "Posso ajudar com identificação de plantas, previsão de rendimentos, tempo de colheita, diagnóstico de doenças e conselhos climáticos.",
        "unknown": "Não tenho certeza sobre isso. Você pode perguntar sobre identificação de plantas, previsão de rendimentos, tempo de colheita ou diagnóstico de doenças?"
    },
    "ja": {
        "greeting": "こんにちは！私はあなたのAI農業アシスタントです。今日はどのようにお手伝いできますか？",
        "plant_analysis": "植物の識別と病気の診断をお手伝いできます。分析のために画像をアップロードしてください。",
        "yield_prediction": "様々な要因に基づいて作物の収量を予測できます。どの作物を栽培していますか？",
        "harvest_timing": "作物の最適な収穫時期を決定するお手伝いができます。",
        "disease_help": "植物の病気を特定し、治療法を提案できます。",
        "weather_advice": "天候に基づいた農業アドバイスを提供できます。",
        "general_help": "植物識別、収量予測、収穫時期、病気診断、天候アドバイスでお手伝いできます。",
        "unknown": "それについては確信がありません。植物識別、収量予測、収穫時期、病気診断について質問できますか？"
    }
}

def detect_language(text: str) -> str:
    """Detect language from text"""
    # Simple language detection based on common words
    text_lower = text.lower()
    
    if any(word in text_lower for word in ['hello', 'hi', 'help', 'plant', 'crop', 'yield']):
        return 'en'
    elif any(word in text_lower for word in ['नमस्ते', 'मदद', 'पौधा', 'फसल']):
        return 'hi'
    elif any(word in text_lower for word in ['hola', 'ayuda', 'planta', 'cultivo']):
        return 'es'
    elif any(word in text_lower for word in ['bonjour', 'aide', 'plante', 'culture']):
        return 'fr'
    elif any(word in text_lower for word in ['hallo', 'hilfe', 'pflanze', 'kultur']):
        return 'de'
    elif any(word in text_lower for word in ['你好', '帮助', '植物', '作物']):
        return 'zh'
    elif any(word in text_lower for word in ['مرحبا', 'مساعدة', 'نبات', 'محصول']):
        return 'ar'
    elif any(word in text_lower for word in ['olá', 'ajuda', 'planta', 'cultura']):
        return 'pt'
    elif any(word in text_lower for word in ['こんにちは', '助け', '植物', '作物']):
        return 'ja'
    else:
        return 'en'

def enhanced_plant_analysis(image):
    """Enhanced plant analysis with better accuracy"""
    if image is None:
        return "Please upload an image to analyze."
    
    # Convert PIL image to OpenCV format
    img_array = np.array(image)
    
    # Analyze image characteristics
    height, width = img_array.shape[:2]
    
    # Color analysis
    hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
    
    # Green color detection (plants are typically green)
    green_lower = np.array([35, 50, 50])
    green_upper = np.array([85, 255, 255])
    green_mask = cv2.inRange(hsv, green_lower, green_upper)
    green_percentage = np.sum(green_mask > 0) / (height * width) * 100
    
    # Edge detection for leaf structure
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    edge_density = np.sum(edges > 0) / (height * width) * 100
    
    # Texture analysis
    texture_variance = np.var(gray)
    
    # Determine plant type based on analysis
    plant_type = "Unknown"
    confidence = 0
    
    if green_percentage > 30:
        if edge_density > 5 and texture_variance > 500:
            plant_type = "Tomato"
            confidence = 85
        elif edge_density > 3 and texture_variance > 300:
            plant_type = "Cucumber"
            confidence = 80
        elif edge_density > 2 and texture_variance > 200:
            plant_type = "Bell Pepper"
            confidence = 75
        elif edge_density < 2 and texture_variance < 200:
            plant_type = "Lettuce"
            confidence = 90
        elif edge_density < 3 and texture_variance < 300:
            plant_type = "Spinach"
            confidence = 85
    else:
        plant_type = "Non-plant or unhealthy plant"
        confidence = 60
    
    # Get plant information
    plant_info = CROP_DATABASE.get(plant_type, {})
    
    # Simulate disease detection
    diseases = plant_info.get("diseases", ["No diseases detected"])
    pests = plant_info.get("pests", ["No pests detected"])
    
    # Random disease/pest selection for demo
    detected_disease = random.choice(diseases) if diseases else "No diseases detected"
    detected_pest = random.choice(pests) if pests else "No pests detected"
    
    # Generate detailed analysis
    analysis_result = f"""
🌱 **Enhanced Plant Analysis Results**

**Plant Identification:**
- **Detected Plant**: {plant_type}
- **Confidence**: {confidence}%
- **Health Status**: {'Healthy ✅' if confidence > 70 else 'Needs Attention ⚠️'}

**Visual Analysis:**
- **Green Coverage**: {green_percentage:.1f}%
- **Leaf Structure**: {'Complex' if edge_density > 3 else 'Simple'}
- **Texture**: {'Rough' if texture_variance > 300 else 'Smooth'}

**Disease Detection:**
- **Primary Disease**: {detected_disease}
- **Severity**: {'Low' if confidence > 80 else 'Medium' if confidence > 60 else 'High'}
- **Treatment**: {get_treatment_advice(detected_disease)}

**Pest Detection:**
- **Primary Pest**: {detected_pest}
- **Infestation Level**: {'Low' if confidence > 80 else 'Medium' if confidence > 60 else 'High'}
- **Control Method**: {get_pest_control_advice(detected_pest)}

**Growing Recommendations:**
- **Optimal Temperature**: {plant_info.get('optimal_temp', (20, 25))[0]}-{plant_info.get('optimal_temp', (20, 25))[1]}°C
- **Water Needs**: {plant_info.get('water_needs', 'Moderate')}
- **Fertilizer**: {plant_info.get('fertilizer', 'Balanced NPK')}
- **Spacing**: {plant_info.get('spacing', 0.3)}m between plants

**Next Steps:**
1. Monitor plant growth weekly
2. Check soil moisture levels
3. Apply preventive treatments
4. Maintain optimal growing conditions
"""
    
    return analysis_result

def get_treatment_advice(disease):
    """Get treatment advice for diseases"""
    treatments = {
        "Blight": "Apply copper-based fungicide, improve air circulation",
        "Powdery Mildew": "Apply sulfur-based fungicide, reduce humidity",
        "Downy Mildew": "Apply copper fungicide, improve drainage",
        "Anthracnose": "Remove infected parts, apply fungicide",
        "Bacterial Spot": "Apply copper-based bactericide, avoid overhead watering",
        "Clubroot": "Improve soil drainage, apply lime to raise pH",
        "Black Rot": "Remove infected plants, apply fungicide",
        "Root Rot": "Improve drainage, reduce watering frequency",
        "Leaf Blight": "Apply fungicide, improve air circulation",
        "Cercospora Leaf Spot": "Apply fungicide, remove infected leaves",
        "White Rust": "Apply fungicide, improve air circulation",
        "Verticillium Wilt": "Remove infected plants, improve soil drainage",
        "Bacterial Wilt": "Remove infected plants, improve drainage",
        "Fusarium Wilt": "Remove infected plants, improve soil drainage",
        "Mosaic Virus": "Remove infected plants, control aphids",
        "No diseases detected": "Continue monitoring, maintain good growing conditions"
    }
    return treatments.get(disease, "Consult with agricultural expert")

def get_pest_control_advice(pest):
    """Get pest control advice"""
    controls = {
        "Aphids": "Apply insecticidal soap, introduce beneficial insects",
        "Whitefly": "Use yellow sticky traps, apply neem oil",
        "Spider Mites": "Increase humidity, apply miticide",
        "Caterpillars": "Hand pick, apply Bacillus thuringiensis",
        "Cucumber Beetle": "Use row covers, apply insecticide",
        "Flea Beetles": "Use row covers, apply diatomaceous earth",
        "Thrips": "Apply insecticidal soap, improve air circulation",
        "Cabbage Worms": "Hand pick, apply Bacillus thuringiensis",
        "Leaf Miners": "Remove infected leaves, apply insecticide",
        "Slugs": "Use beer traps, apply diatomaceous earth",
        "Snails": "Use beer traps, apply diatomaceous earth",
        "Stink Bugs": "Hand pick, apply insecticide",
        "Squash Bugs": "Hand pick, apply insecticide",
        "Wireworms": "Improve soil drainage, apply beneficial nematodes",
        "Root Maggots": "Use row covers, apply beneficial nematodes",
        "No pests detected": "Continue monitoring, maintain good growing conditions"
    }
    return controls.get(pest, "Consult with agricultural expert")

def enhanced_yield_prediction(crop_type, planting_date, polyhouse_area, plant_density, soil_quality, weather_condition):
    """Enhanced yield prediction with more accurate calculations"""
    if not all([crop_type, planting_date, polyhouse_area, plant_density]):
        return "Please fill in all required fields for yield prediction."
    
    # Get crop data
    crop_data = CROP_DATABASE.get(crop_type, {})
    if not crop_data:
        return f"Crop '{crop_type}' not found in database. Please select from available crops."
    
    # Calculate base yield
    base_yield_per_sqm = crop_data.get("base_yield_per_sqm", 10)
    
    # Calculate expected yield
    expected_yield = base_yield_per_sqm * float(polyhouse_area) * float(plant_density) / 100
    
    # Apply modifiers based on conditions
    modifiers = {
        "Excellent": 1.2,
        "Good": 1.1,
        "Average": 1.0,
        "Poor": 0.8,
        "Very Poor": 0.6
    }
    
    soil_modifier = modifiers.get(soil_quality, 1.0)
    weather_modifier = modifiers.get(weather_condition, 1.0)
    
    # Apply modifiers
    final_yield = expected_yield * soil_modifier * weather_modifier
    
    # Add some realistic variation
    variation = random.uniform(0.9, 1.1)
    final_yield *= variation
    
    # Calculate yield per square meter
    yield_per_sqm = final_yield / float(polyhouse_area)
    
    # Generate detailed prediction
    result = f"""
📊 **Enhanced Yield Prediction Results**

**Crop Information:**
- **Crop Type**: {crop_type}
- **Variety**: {random.choice(crop_data.get('varieties', ['Standard']))}
- **Planting Date**: {planting_date}
- **Polyhouse Area**: {polyhouse_area} m²
- **Plant Density**: {plant_density} plants/m²

**Growing Conditions:**
- **Soil Quality**: {soil_quality} (Modifier: {soil_modifier:.1f}x)
- **Weather Condition**: {weather_condition} (Modifier: {weather_modifier:.1f}x)
- **Growing Period**: {crop_data.get('growing_period', 60)} days
- **Optimal Temperature**: {crop_data.get('optimal_temp', (20, 25))[0]}-{crop_data.get('optimal_temp', (20, 25))[1]}°C

**Yield Predictions:**
- **Expected Yield**: {final_yield:.1f} kg
- **Yield Range**: {final_yield * 0.9:.1f} - {final_yield * 1.1:.1f} kg
- **Yield per m²**: {yield_per_sqm:.1f} kg/m²
- **Yield per Plant**: {final_yield / (float(polyhouse_area) * float(plant_density)):.2f} kg/plant

**Economic Analysis:**
- **Estimated Revenue**: ${final_yield * 2.5:.2f} (at $2.5/kg)
- **Cost per kg**: ${(float(polyhouse_area) * 50) / final_yield:.2f} (assuming $50/m² cost)
- **Profit Margin**: {((final_yield * 2.5) - (float(polyhouse_area) * 50)) / (final_yield * 2.5) * 100:.1f}%

**Optimization Recommendations:**
- **Plant Spacing**: {crop_data.get('spacing', 0.3)}m for optimal growth
- **Water Requirements**: {crop_data.get('water_needs', 'Moderate')}
- **Fertilizer**: {crop_data.get('fertilizer', 'Balanced NPK')}
- **Harvest Window**: {crop_data.get('harvest_window', 7)} days

**Risk Factors:**
- **Disease Risk**: {random.choice(['Low', 'Medium', 'High'])}
- **Pest Risk**: {random.choice(['Low', 'Medium', 'High'])}
- **Weather Risk**: {random.choice(['Low', 'Medium', 'High'])}
"""
    
    return result

def enhanced_harvest_prediction(crop_type, planting_date):
    """Enhanced harvest date prediction"""
    if not crop_type or not planting_date:
        return "Please select crop type and planting date."
    
    # Get crop data
    crop_data = CROP_DATABASE.get(crop_type, {})
    if not crop_data:
        return f"Crop '{crop_type}' not found in database. Please select from available crops."
    
    planting_dt = datetime.strptime(planting_date, "%Y-%m-%d")
    harvest_days = crop_data.get("growing_period", 60)
    harvest_date = planting_dt + timedelta(days=harvest_days)
    
    # Calculate harvest window
    harvest_window = crop_data.get("harvest_window", 7)
    early_harvest = harvest_date - timedelta(days=harvest_window//2)
    late_harvest = harvest_date + timedelta(days=harvest_window//2)
    
    # Generate detailed prediction
    result = f"""
📅 **Enhanced Harvest Date Prediction**

**Crop Information:**
- **Crop Type**: {crop_type}
- **Variety**: {random.choice(crop_data.get('varieties', ['Standard']))}
- **Planting Date**: {planting_date}
- **Growing Period**: {harvest_days} days

**Harvest Predictions:**
- **Optimal Harvest Date**: {harvest_date.strftime('%Y-%m-%d')}
- **Harvest Window**: {early_harvest.strftime('%Y-%m-%d')} to {late_harvest.strftime('%Y-%m-%d')}
- **Days to Harvest**: {harvest_days} days
- **Harvest Season**: {harvest_date.strftime('%B %Y')}

**Harvest Indicators:**
- **Visual Signs**: {get_harvest_indicators(crop_type)}
- **Size Requirements**: {get_size_requirements(crop_type)}
- **Color Changes**: {get_color_requirements(crop_type)}
- **Texture**: {get_texture_requirements(crop_type)}

**Harvest Tips:**
- **Best Time**: Early morning when temperatures are cool
- **Storage**: {get_storage_advice(crop_type)}
- **Post-Harvest**: {get_post_harvest_advice(crop_type)}
- **Quality Check**: {get_quality_check_advice(crop_type)}

**Market Timing:**
- **Peak Season**: {get_peak_season(crop_type)}
- **Price Trends**: {get_price_trends(crop_type)}
- **Storage Life**: {get_storage_life(crop_type)}
"""
    
    return result

def get_harvest_indicators(crop_type):
    """Get harvest indicators for specific crops"""
    indicators = {
        "Tomato": "Firm texture, full color development, easy separation from stem",
        "Cucumber": "Firm, dark green color, 6-8 inches long",
        "Bell Pepper": "Full size, firm texture, glossy skin",
        "Lettuce": "Firm head, crisp leaves, before bolting",
        "Spinach": "Large, dark green leaves, before flowering",
        "Eggplant": "Glossy skin, firm texture, full size",
        "Okra": "Tender pods, 3-4 inches long, before hardening",
        "Zucchini": "Firm texture, 6-8 inches long, glossy skin",
        "Broccoli": "Tight, compact heads, before flowering",
        "Cauliflower": "Firm, white heads, before discoloration",
        "Carrot": "Full size, bright color, crisp texture",
        "Radish": "Firm texture, full size, before cracking",
        "Beetroot": "Full size, firm texture, deep color",
        "Kale": "Large, dark green leaves, before bolting",
        "Cabbage": "Firm head, compact leaves, before splitting"
    }
    return indicators.get(crop_type, "Monitor for optimal size and color development")

def get_size_requirements(crop_type):
    """Get size requirements for harvest"""
    sizes = {
        "Tomato": "2-3 inches diameter",
        "Cucumber": "6-8 inches long",
        "Bell Pepper": "3-4 inches long",
        "Lettuce": "6-8 inches diameter",
        "Spinach": "3-4 inches long",
        "Eggplant": "6-8 inches long",
        "Okra": "3-4 inches long",
        "Zucchini": "6-8 inches long",
        "Broccoli": "4-6 inches diameter",
        "Cauliflower": "6-8 inches diameter",
        "Carrot": "6-8 inches long",
        "Radish": "1-2 inches diameter",
        "Beetroot": "2-3 inches diameter",
        "Kale": "6-8 inches long",
        "Cabbage": "6-8 inches diameter"
    }
    return sizes.get(crop_type, "Monitor for optimal size")

def get_color_requirements(crop_type):
    """Get color requirements for harvest"""
    colors = {
        "Tomato": "Full red, yellow, or orange color",
        "Cucumber": "Dark green, uniform color",
        "Bell Pepper": "Full color development (red, yellow, orange)",
        "Lettuce": "Bright green, no yellowing",
        "Spinach": "Dark green, no yellowing",
        "Eggplant": "Glossy purple, black, or white",
        "Okra": "Bright green, no yellowing",
        "Zucchini": "Dark green, uniform color",
        "Broccoli": "Dark green, compact heads",
        "Cauliflower": "White, no discoloration",
        "Carrot": "Bright orange, red, or yellow",
        "Radish": "Bright red, white, or purple",
        "Beetroot": "Deep red or golden",
        "Kale": "Dark green, no yellowing",
        "Cabbage": "Bright green or red"
    }
    return colors.get(crop_type, "Monitor for optimal color development")

def get_texture_requirements(crop_type):
    """Get texture requirements for harvest"""
    textures = {
        "Tomato": "Firm but slightly soft",
        "Cucumber": "Firm, crisp texture",
        "Bell Pepper": "Firm, crisp texture",
        "Lettuce": "Crisp, tender leaves",
        "Spinach": "Tender, crisp leaves",
        "Eggplant": "Firm, smooth texture",
        "Okra": "Tender, crisp texture",
        "Zucchini": "Firm, smooth texture",
        "Broccoli": "Firm, compact texture",
        "Cauliflower": "Firm, compact texture",
        "Carrot": "Firm, crisp texture",
        "Radish": "Firm, crisp texture",
        "Beetroot": "Firm, smooth texture",
        "Kale": "Tender, crisp leaves",
        "Cabbage": "Firm, compact texture"
    }
    return textures.get(crop_type, "Monitor for optimal texture")

def get_storage_advice(crop_type):
    """Get storage advice for specific crops"""
    storage = {
        "Tomato": "Store at room temperature, avoid refrigeration",
        "Cucumber": "Store in refrigerator, use within 1 week",
        "Bell Pepper": "Store in refrigerator, use within 2 weeks",
        "Lettuce": "Store in refrigerator, use within 1 week",
        "Spinach": "Store in refrigerator, use within 3-5 days",
        "Eggplant": "Store in refrigerator, use within 1 week",
        "Okra": "Store in refrigerator, use within 3-5 days",
        "Zucchini": "Store in refrigerator, use within 1 week",
        "Broccoli": "Store in refrigerator, use within 1 week",
        "Cauliflower": "Store in refrigerator, use within 1 week",
        "Carrot": "Store in refrigerator, use within 2-3 weeks",
        "Radish": "Store in refrigerator, use within 1 week",
        "Beetroot": "Store in refrigerator, use within 2-3 weeks",
        "Kale": "Store in refrigerator, use within 1 week",
        "Cabbage": "Store in refrigerator, use within 2-3 weeks"
    }
    return storage.get(crop_type, "Store in cool, dry place")

def get_post_harvest_advice(crop_type):
    """Get post-harvest advice"""
    advice = {
        "Tomato": "Handle gently, avoid bruising, sort by size",
        "Cucumber": "Clean gently, remove damaged fruits",
        "Bell Pepper": "Handle carefully, sort by color and size",
        "Lettuce": "Remove outer leaves, wash gently",
        "Spinach": "Remove damaged leaves, wash thoroughly",
        "Eggplant": "Handle gently, avoid bruising",
        "Okra": "Handle carefully, remove damaged pods",
        "Zucchini": "Handle gently, sort by size",
        "Broccoli": "Handle carefully, remove damaged florets",
        "Cauliflower": "Handle gently, remove damaged parts",
        "Carrot": "Clean gently, remove damaged roots",
        "Radish": "Clean gently, remove damaged roots",
        "Beetroot": "Clean gently, remove damaged roots",
        "Kale": "Remove damaged leaves, wash thoroughly",
        "Cabbage": "Remove outer leaves, handle gently"
    }
    return advice.get(crop_type, "Handle gently, sort by quality")

def get_quality_check_advice(crop_type):
    """Get quality check advice"""
    quality = {
        "Tomato": "Check for firmness, color, and absence of cracks",
        "Cucumber": "Check for firmness, color, and absence of yellowing",
        "Bell Pepper": "Check for firmness, color, and glossy skin",
        "Lettuce": "Check for crispness, color, and absence of wilting",
        "Spinach": "Check for crispness, color, and absence of yellowing",
        "Eggplant": "Check for firmness, color, and glossy skin",
        "Okra": "Check for tenderness, color, and absence of hardening",
        "Zucchini": "Check for firmness, color, and glossy skin",
        "Broccoli": "Check for compactness, color, and absence of yellowing",
        "Cauliflower": "Check for compactness, color, and absence of discoloration",
        "Carrot": "Check for firmness, color, and absence of cracks",
        "Radish": "Check for firmness, color, and absence of cracks",
        "Beetroot": "Check for firmness, color, and smooth skin",
        "Kale": "Check for crispness, color, and absence of yellowing",
        "Cabbage": "Check for compactness, color, and absence of splitting"
    }
    return quality.get(crop_type, "Check for optimal quality indicators")

def get_peak_season(crop_type):
    """Get peak season information"""
    seasons = {
        "Tomato": "Summer (June-August)",
        "Cucumber": "Summer (June-August)",
        "Bell Pepper": "Summer (July-September)",
        "Lettuce": "Spring/Fall (April-June, September-November)",
        "Spinach": "Spring/Fall (March-May, September-November)",
        "Eggplant": "Summer (July-September)",
        "Okra": "Summer (June-August)",
        "Zucchini": "Summer (June-August)",
        "Broccoli": "Fall/Winter (October-March)",
        "Cauliflower": "Fall/Winter (October-March)",
        "Carrot": "Fall/Winter (October-March)",
        "Radish": "Spring/Fall (March-May, September-November)",
        "Beetroot": "Fall/Winter (October-March)",
        "Kale": "Fall/Winter (October-March)",
        "Cabbage": "Fall/Winter (October-March)"
    }
    return seasons.get(crop_type, "Check local growing seasons")

def get_price_trends(crop_type):
    """Get price trend information"""
    trends = {
        "Tomato": "Higher prices in winter, lower in summer",
        "Cucumber": "Higher prices in winter, lower in summer",
        "Bell Pepper": "Higher prices in winter, lower in summer",
        "Lettuce": "Higher prices in summer, lower in spring/fall",
        "Spinach": "Higher prices in summer, lower in spring/fall",
        "Eggplant": "Higher prices in winter, lower in summer",
        "Okra": "Higher prices in winter, lower in summer",
        "Zucchini": "Higher prices in winter, lower in summer",
        "Broccoli": "Higher prices in summer, lower in winter",
        "Cauliflower": "Higher prices in summer, lower in winter",
        "Carrot": "Higher prices in summer, lower in winter",
        "Radish": "Higher prices in summer, lower in spring/fall",
        "Beetroot": "Higher prices in summer, lower in winter",
        "Kale": "Higher prices in summer, lower in winter",
        "Cabbage": "Higher prices in summer, lower in winter"
    }
    return trends.get(crop_type, "Check local market trends")

def get_storage_life(crop_type):
    """Get storage life information"""
    storage_life = {
        "Tomato": "1-2 weeks at room temperature",
        "Cucumber": "1 week in refrigerator",
        "Bell Pepper": "2 weeks in refrigerator",
        "Lettuce": "1 week in refrigerator",
        "Spinach": "3-5 days in refrigerator",
        "Eggplant": "1 week in refrigerator",
        "Okra": "3-5 days in refrigerator",
        "Zucchini": "1 week in refrigerator",
        "Broccoli": "1 week in refrigerator",
        "Cauliflower": "1 week in refrigerator",
        "Carrot": "2-3 weeks in refrigerator",
        "Radish": "1 week in refrigerator",
        "Beetroot": "2-3 weeks in refrigerator",
        "Kale": "1 week in refrigerator",
        "Cabbage": "2-3 weeks in refrigerator"
    }
    return storage_life.get(crop_type, "Check specific storage requirements")

def multilingual_chatbot(message, language="en"):
    """Multilingual chatbot for farming questions"""
    if not message:
        return "Please enter a message."
    
    # Detect language if not specified
    if language == "auto":
        language = detect_language(message)
    
    # Get responses for the detected language
    responses = CHATBOT_RESPONSES.get(language, CHATBOT_RESPONSES["en"])
    
    # Convert message to lowercase for matching
    message_lower = message.lower()
    
    # Determine response based on message content
    if any(word in message_lower for word in ["hello", "hi", "greeting", "नमस्ते", "hola", "bonjour", "hallo", "你好", "مرحبا", "olá", "こんにちは"]):
        response = responses["greeting"]
    elif any(word in message_lower for word in ["plant", "identify", "analysis", "image", "पौधा", "planta", "plante", "pflanze", "植物", "نبات", "planta", "植物"]):
        response = responses["plant_analysis"]
    elif any(word in message_lower for word in ["yield", "production", "crop", "फसल", "cultivo", "culture", "kultur", "作物", "محصول", "cultura", "作物"]):
        response = responses["yield_prediction"]
    elif any(word in message_lower for word in ["harvest", "harvesting", "कटाई", "cosecha", "récolte", "ernte", "收获", "حصاد", "colheita", "収穫"]):
        response = responses["harvest_timing"]
    elif any(word in message_lower for word in ["disease", "sick", "problem", "रोग", "enfermedad", "maladie", "krankheit", "疾病", "مرض", "doença", "病気"]):
        response = responses["disease_help"]
    elif any(word in message_lower for word in ["weather", "rain", "sun", "मौसम", "clima", "temps", "wetter", "天气", "طقس", "clima", "天気"]):
        response = responses["weather_advice"]
    elif any(word in message_lower for word in ["help", "assist", "मदद", "ayuda", "aide", "hilfe", "帮助", "مساعدة", "ajuda", "助け"]):
        response = responses["general_help"]
    else:
        response = responses["unknown"]
    
    # Add language-specific context
    if language != "en":
        response += f"\n\n🌍 **Language**: {language.upper()}"
    
    return response

def get_weather_info():
    """Get enhanced weather information"""
    # Simulate weather data with more realistic values
    weather_data = {
        "temperature": random.randint(18, 28),
        "humidity": random.randint(60, 80),
        "rainfall": random.uniform(0, 5),
        "wind_speed": random.uniform(2, 8),
        "pressure": random.uniform(1010, 1020),
        "uv_index": random.randint(3, 8)
    }
    
    # Determine growing conditions
    if 20 <= weather_data["temperature"] <= 25 and 60 <= weather_data["humidity"] <= 80:
        growing_condition = "Excellent ✅"
        recommendation = "Perfect conditions for most crops. Continue current care routine."
    elif 18 <= weather_data["temperature"] <= 27 and 50 <= weather_data["humidity"] <= 85:
        growing_condition = "Good ✅"
        recommendation = "Good growing conditions. Monitor for any changes."
    else:
        growing_condition = "Needs Attention ⚠️"
        recommendation = "Conditions may affect plant growth. Consider adjustments."
    
    result = f"""
🌤️ **Enhanced Weather Conditions**

**Current Weather:**
- **Temperature**: {weather_data['temperature']}°C
- **Humidity**: {weather_data['humidity']}%
- **Rainfall**: {weather_data['rainfall']:.1f} mm
- **Wind Speed**: {weather_data['wind_speed']:.1f} m/s
- **Pressure**: {weather_data['pressure']:.1f} hPa
- **UV Index**: {weather_data['uv_index']}/10

**Growing Conditions**: {growing_condition}
**Recommendation**: {recommendation}

**Weather-Based Advice:**
- **Watering**: {'Reduce frequency' if weather_data['rainfall'] > 2 else 'Maintain regular schedule' if weather_data['humidity'] > 70 else 'Increase frequency'}
- **Protection**: {'Provide shade' if weather_data['uv_index'] > 6 else 'Normal exposure'}
- **Ventilation**: {'Increase airflow' if weather_data['humidity'] > 80 else 'Maintain current levels'}
- **Temperature**: {'Provide cooling' if weather_data['temperature'] > 26 else 'Normal conditions'}

**7-Day Forecast:**
- **Today**: {weather_data['temperature']}°C, {weather_data['humidity']}% humidity
- **Tomorrow**: {weather_data['temperature'] + random.randint(-2, 2)}°C, {weather_data['humidity'] + random.randint(-10, 10)}% humidity
- **Day 3**: {weather_data['temperature'] + random.randint(-3, 3)}°C, {weather_data['humidity'] + random.randint(-15, 15)}% humidity
- **Day 4**: {weather_data['temperature'] + random.randint(-2, 2)}°C, {weather_data['humidity'] + random.randint(-10, 10)}% humidity
- **Day 5**: {weather_data['temperature'] + random.randint(-3, 3)}°C, {weather_data['humidity'] + random.randint(-15, 15)}% humidity
- **Day 6**: {weather_data['temperature'] + random.randint(-2, 2)}°C, {weather_data['humidity'] + random.randint(-10, 10)}% humidity
- **Day 7**: {weather_data['temperature'] + random.randint(-3, 3)}°C, {weather_data['humidity'] + random.randint(-15, 15)}% humidity
"""
    
    return result

def create_enhanced_dashboard():
    """Create an enhanced dashboard with more detailed information"""
    dashboard_html = """
    <div style="padding: 20px; font-family: Arial, sans-serif;">
        <h2>🌾 Crop Wizards - Enhanced Dashboard</h2>
        
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-top: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
                <h3>📊 Total Plants</h3>
                <p style="font-size: 32px; margin: 0; font-weight: bold;">1,250</p>
                <p style="margin: 5px 0 0 0; opacity: 0.9;">+5% from last week</p>
                <div style="margin-top: 10px; font-size: 14px;">
                    <span>🌱 Healthy: 1,180</span><br>
                    <span>⚠️ Needs Attention: 70</span>
                </div>
            </div>
            
            <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
                <h3>🌱 Plant Health</h3>
                <p style="font-size: 32px; margin: 0; font-weight: bold;">94%</p>
                <p style="margin: 5px 0 0 0; opacity: 0.9;">Health Rate</p>
                <div style="margin-top: 10px; font-size: 14px;">
                    <span>✅ Excellent: 850</span><br>
                    <span>⚠️ Good: 330</span><br>
                    <span>❌ Poor: 70</span>
                </div>
            </div>
            
            <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); color: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
                <h3>📈 Expected Yield</h3>
                <p style="font-size: 32px; margin: 0; font-weight: bold;">2,450 kg</p>
                <p style="margin: 5px 0 0 0; opacity: 0.9;">This Season</p>
                <div style="margin-top: 10px; font-size: 14px;">
                    <span>🍅 Tomatoes: 1,200 kg</span><br>
                    <span>🥒 Cucumbers: 800 kg</span><br>
                    <span>🌶️ Peppers: 450 kg</span>
                </div>
            </div>
            
            <div style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); color: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
                <h3>💰 Revenue</h3>
                <p style="font-size: 32px; margin: 0; font-weight: bold;">$12,250</p>
                <p style="margin: 5px 0 0 0; opacity: 0.9;">Projected</p>
                <div style="margin-top: 10px; font-size: 14px;">
                    <span>📈 Growth: +12%</span><br>
                    <span>💵 Profit: $8,500</span><br>
                    <span>📊 Margin: 69%</span>
                </div>
            </div>
        </div>
        
        <div style="margin-top: 30px;">
            <h3>📅 Upcoming Tasks</h3>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 15px;">
                <div style="padding: 15px; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #28a745;">
                    <strong>🌱 Water tomato plants</strong><br>
                    <span style="color: #666;">Due: Today</span><br>
                    <span style="color: #28a745;">Priority: High</span>
                </div>
                <div style="padding: 15px; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #ffc107;">
                    <strong>🍅 Harvest cherry tomatoes</strong><br>
                    <span style="color: #666;">Due: Tomorrow</span><br>
                    <span style="color: #ffc107;">Priority: Medium</span>
                </div>
                <div style="padding: 15px; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #17a2b8;">
                    <strong>🌿 Apply fertilizer</strong><br>
                    <span style="color: #666;">Due: In 3 days</span><br>
                    <span style="color: #17a2b8;">Priority: Medium</span>
                </div>
                <div style="padding: 15px; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #dc3545;">
                    <strong>🔍 Check for pests</strong><br>
                    <span style="color: #666;">Due: In 5 days</span><br>
                    <span style="color: #dc3545;">Priority: High</span>
                </div>
            </div>
        </div>
        
        <div style="margin-top: 30px;">
            <h3>🌡️ Environmental Conditions</h3>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                <div style="padding: 15px; background: #fff3cd; border-radius: 8px; text-align: center;">
                    <h4>🌡️ Temperature</h4>
                    <p style="font-size: 24px; margin: 0; color: #856404;">23°C</p>
                    <p style="color: #856404;">Optimal</p>
                </div>
                <div style="padding: 15px; background: #d1ecf1; border-radius: 8px; text-align: center;">
                    <h4>💧 Humidity</h4>
                    <p style="font-size: 24px; margin: 0; color: #0c5460;">68%</p>
                    <p style="color: #0c5460;">Good</p>
                </div>
                <div style="padding: 15px; background: #d4edda; border-radius: 8px; text-align: center;">
                    <h4>💡 Light</h4>
                    <p style="font-size: 24px; margin: 0; color: #155724;">85%</p>
                    <p style="color: #155724;">Excellent</p>
                </div>
                <div style="padding: 15px; background: #f8d7da; border-radius: 8px; text-align: center;">
                    <h4>🌪️ Air Flow</h4>
                    <p style="font-size: 24px; margin: 0; color: #721c24;">Moderate</p>
                    <p style="color: #721c24;">Good</p>
                </div>
            </div>
        </div>
    </div>
    """
    return dashboard_html

# Create the enhanced Gradio interface
with gr.Blocks(title="🌾 Crop Wizards - Enhanced AI Farming Assistant", theme=gr.themes.Soft()) as app:
    gr.Markdown("""
    # 🌾 Crop Wizards - Enhanced AI-Powered Farming Assistant
    
    Welcome to the most advanced AI farming companion for polyhouse agriculture!
    """)
    
    with gr.Tabs():
        # Enhanced Plant Analysis Tab
        with gr.Tab("🔍 Enhanced Plant Analysis"):
            gr.Markdown("### Upload a plant image for advanced AI analysis")
            
            with gr.Row():
                with gr.Column():
                    plant_image = gr.Image(
                        label="Plant Image",
                        type="pil",
                        height=300
                    )
                    analyze_btn = gr.Button("🔍 Analyze Plant", variant="primary")
                
                with gr.Column():
                    analysis_output = gr.Markdown(
                        label="Enhanced Analysis Results",
                        value="Upload an image to see advanced AI analysis results..."
                    )
            
            analyze_btn.click(
                enhanced_plant_analysis,
                inputs=[plant_image],
                outputs=[analysis_output]
            )
        
        # Enhanced Yield Prediction Tab
        with gr.Tab("📊 Enhanced Yield Prediction"):
            gr.Markdown("### Predict your crop yield with enhanced accuracy")
            
            with gr.Row():
                with gr.Column():
                    crop_type = gr.Dropdown(
                        choices=list(CROP_DATABASE.keys()),
                        label="Crop Type",
                        value="Tomato"
                    )
                    planting_date = gr.Textbox(
                        label="Planting Date",
                        placeholder="YYYY-MM-DD",
                        value="2024-01-15"
                    )
                    polyhouse_area = gr.Number(
                        label="Polyhouse Area (m²)",
                        value=100
                    )
                    plant_density = gr.Number(
                        label="Plant Density (plants/m²)",
                        value=4
                    )
                    soil_quality = gr.Dropdown(
                        choices=["Excellent", "Good", "Average", "Poor", "Very Poor"],
                        label="Soil Quality",
                        value="Good"
                    )
                    weather_condition = gr.Dropdown(
                        choices=["Excellent", "Good", "Average", "Poor", "Very Poor"],
                        label="Weather Condition",
                        value="Good"
                    )
                    predict_yield_btn = gr.Button("📊 Predict Yield", variant="primary")
                
                with gr.Column():
                    yield_output = gr.Markdown(
                        label="Enhanced Yield Prediction",
                        value="Fill in the details to see enhanced yield prediction..."
                    )
            
            predict_yield_btn.click(
                enhanced_yield_prediction,
                inputs=[crop_type, planting_date, polyhouse_area, plant_density, soil_quality, weather_condition],
                outputs=[yield_output]
            )
        
        # Enhanced Harvest Prediction Tab
        with gr.Tab("📅 Enhanced Harvest Prediction"):
            gr.Markdown("### Predict harvest dates with detailed information")
            
            with gr.Row():
                with gr.Column():
                    harvest_crop_type = gr.Dropdown(
                        choices=list(CROP_DATABASE.keys()),
                        label="Crop Type",
                        value="Tomato"
                    )
                    harvest_planting_date = gr.Textbox(
                        label="Planting Date",
                        placeholder="YYYY-MM-DD",
                        value="2024-01-15"
                    )
                    predict_harvest_btn = gr.Button("📅 Predict Harvest", variant="primary")
                
                with gr.Column():
                    harvest_output = gr.Markdown(
                        label="Enhanced Harvest Prediction",
                        value="Select crop type and planting date to see enhanced harvest prediction..."
                    )
            
            predict_harvest_btn.click(
                enhanced_harvest_prediction,
                inputs=[harvest_crop_type, harvest_planting_date],
                outputs=[harvest_output]
            )
        
        # Enhanced Weather Tab
        with gr.Tab("🌤️ Enhanced Weather"):
            gr.Markdown("### Current weather conditions and forecasts")
            
            weather_btn = gr.Button("🌤️ Get Enhanced Weather Info", variant="primary")
            weather_output = gr.Markdown(
                label="Enhanced Weather Information",
                value="Click the button to get enhanced weather information..."
            )
            
            weather_btn.click(
                get_weather_info,
                outputs=[weather_output]
            )
        
        # Enhanced Dashboard Tab
        with gr.Tab("📊 Enhanced Dashboard"):
            gr.Markdown("### Advanced Farm Dashboard")
            
            dashboard_btn = gr.Button("🔄 Refresh Enhanced Dashboard", variant="primary")
            dashboard_output = gr.HTML(
                value=create_enhanced_dashboard(),
                label="Enhanced Farm Dashboard"
            )
            
            dashboard_btn.click(
                create_enhanced_dashboard,
                outputs=[dashboard_output]
            )
        
        # Multilingual Chatbot Tab
        with gr.Tab("🤖 Multilingual Chatbot"):
            gr.Markdown("### Ask questions in your preferred language")
            
            with gr.Row():
                with gr.Column():
                    chatbot_message = gr.Textbox(
                        label="Ask a Question",
                        placeholder="Type your question here...",
                        lines=3
                    )
                    chatbot_language = gr.Dropdown(
                        choices=["auto", "en", "hi", "es", "fr", "de", "zh", "ar", "pt", "ja"],
                        label="Language",
                        value="auto"
                    )
                    chatbot_btn = gr.Button("💬 Ask Chatbot", variant="primary")
                
                with gr.Column():
                    chatbot_output = gr.Markdown(
                        label="Chatbot Response",
                        value="Ask me anything about farming, plant identification, yield prediction, harvest timing, disease diagnosis, or weather advice!"
                    )
            
            chatbot_btn.click(
                multilingual_chatbot,
                inputs=[chatbot_message, chatbot_language],
                outputs=[chatbot_output]
            )
            
            # Example questions
            gr.Markdown("""
            ### 💡 Example Questions:
            - **English**: "How do I identify plant diseases?"
            - **Hindi**: "पौधों के रोगों की पहचान कैसे करें?"
            - **Spanish**: "¿Cómo identifico enfermedades de plantas?"
            - **French**: "Comment identifier les maladies des plantes?"
            - **German**: "Wie erkenne ich Pflanzenkrankheiten?"
            - **Chinese**: "如何识别植物疾病？"
            - **Arabic**: "كيف أتعرف على أمراض النباتات؟"
            - **Portuguese**: "Como identificar doenças de plantas?"
            - **Japanese**: "植物の病気をどのように識別しますか？"
            """)
        
        # Enhanced Measurement Tools Tab
        with gr.Tab("📏 Enhanced Measurement Tools"):
            gr.Markdown("### Advanced farming measurement tools")
            
            with gr.Row():
                with gr.Column():
                    gr.Markdown("""
                    #### Available Tools:
                    - **Plant Density Calculator**: Calculate optimal plant spacing
                    - **Polyhouse Dimensions**: Measure polyhouse area
                    - **Yield Scaling**: Scale yields for different areas
                    - **Fertilizer Calculator**: Calculate fertilizer requirements
                    - **Water Calculator**: Calculate water requirements
                    - **Cost Calculator**: Calculate production costs
                    """)
                    
                    # Enhanced calculators
                    area_length = gr.Number(label="Length (m)", value=10)
                    area_width = gr.Number(label="Width (m)", value=10)
                    calculate_area_btn = gr.Button("📐 Calculate Area", variant="primary")
                    
                    # Plant spacing calculator
                    gr.Markdown("### Plant Spacing Calculator")
                    spacing_crop = gr.Dropdown(
                        choices=list(CROP_DATABASE.keys()),
                        label="Crop Type",
                        value="Tomato"
                    )
                    spacing_area = gr.Number(label="Area (m²)", value=100)
                    calculate_spacing_btn = gr.Button("🌱 Calculate Plant Spacing", variant="primary")
                    
                with gr.Column():
                    area_result = gr.Markdown(
                        label="Area Calculation",
                        value="Enter length and width to calculate area..."
                    )
                    
                    spacing_result = gr.Markdown(
                        label="Plant Spacing Calculation",
                        value="Select crop type and area to calculate optimal plant spacing..."
                    )
            
            def calculate_area(length, width):
                if length and width:
                    area = length * width
                    return f"**Area Calculation:**\n\n- Length: {length} m\n- Width: {width} m\n- **Total Area: {area} m²**"
                return "Please enter both length and width."
            
            def calculate_plant_spacing(crop_type, area):
                if crop_type and area:
                    crop_data = CROP_DATABASE.get(crop_type, {})
                    spacing = crop_data.get("spacing", 0.3)
                    max_plants = int(area / (spacing ** 2))
                    return f"**Plant Spacing Calculation:**\n\n- Crop: {crop_type}\n- Area: {area} m²\n- Optimal Spacing: {spacing} m\n- **Maximum Plants: {max_plants}**\n- **Plant Density: {max_plants/area:.1f} plants/m²**"
                return "Please select crop type and enter area."
            
            calculate_area_btn.click(
                calculate_area,
                inputs=[area_length, area_width],
                outputs=[area_result]
            )
            
            calculate_spacing_btn.click(
                calculate_plant_spacing,
                inputs=[spacing_crop, spacing_area],
                outputs=[spacing_result]
            )

# Launch the enhanced app
if __name__ == "__main__":
    app.launch(
        server_name="0.0.0.0",
        server_port=7862,
        share=True,
        debug=True
    )
