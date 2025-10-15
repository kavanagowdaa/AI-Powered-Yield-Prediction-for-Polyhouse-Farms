import gradio as gr
import requests
import json
from datetime import datetime, timedelta
import random
from PIL import Image
import io
import base64

# Demo data for demonstration
DEMO_PLANTS = [
    {"name": "Tomato", "variety": "Cherry", "planting_date": "2024-01-15", "expected_yield": "15-20 kg/m²"},
    {"name": "Cucumber", "variety": "English", "planting_date": "2024-01-20", "expected_yield": "12-18 kg/m²"},
    {"name": "Bell Pepper", "variety": "Red", "planting_date": "2024-01-25", "expected_yield": "8-12 kg/m²"},
    {"name": "Lettuce", "variety": "Romaine", "planting_date": "2024-02-01", "expected_yield": "6-8 kg/m²"},
]

DEMO_DISEASES = [
    {"name": "Powdery Mildew", "severity": "Medium", "treatment": "Apply fungicide spray"},
    {"name": "Aphid Infestation", "severity": "Low", "treatment": "Introduce beneficial insects"},
    {"name": "Bacterial Blight", "severity": "High", "treatment": "Remove affected plants"},
    {"name": "Nutrient Deficiency", "severity": "Low", "treatment": "Apply balanced fertilizer"},
]

def analyze_plant_image(image):
    """Simulate plant analysis with AI"""
    if image is None:
        return "Please upload an image to analyze."
    
    # Simulate AI analysis
    detected_plants = random.choice(DEMO_PLANTS)
    detected_diseases = random.choice(DEMO_DISEASES)
    
    analysis_result = f"""
🌱 **Plant Analysis Results**

**Detected Plant:**
- Name: {detected_plants['name']}
- Variety: {detected_plants['variety']}
- Health Status: Healthy ✅

**Disease Detection:**
- Disease: {detected_diseases['name']}
- Severity: {detected_diseases['severity']}
- Treatment: {detected_diseases['treatment']}

**Recommendations:**
- Monitor plant growth weekly
- Check soil moisture levels
- Apply preventive treatments
- Maintain optimal temperature (20-25°C)
"""
    
    return analysis_result

def predict_yield(crop_type, planting_date, polyhouse_area, plant_density):
    """Simulate yield prediction"""
    if not all([crop_type, planting_date, polyhouse_area, plant_density]):
        return "Please fill in all fields for yield prediction."
    
    # Simulate yield calculation
    base_yield = {
        "Tomato": 15,
        "Cucumber": 12,
        "Bell Pepper": 10,
        "Lettuce": 8,
        "Spinach": 6
    }.get(crop_type, 10)
    
    # Calculate expected yield
    expected_yield = base_yield * float(polyhouse_area) * float(plant_density) / 100
    
    # Add some randomness for realistic simulation
    variation = random.uniform(0.8, 1.2)
    final_yield = expected_yield * variation
    
    result = f"""
📊 **Yield Prediction Results**

**Crop Information:**
- Crop Type: {crop_type}
- Planting Date: {planting_date}
- Polyhouse Area: {polyhouse_area} m²
- Plant Density: {plant_density} plants/m²

**Predicted Yield:**
- Expected Yield: {final_yield:.1f} kg
- Yield Range: {final_yield * 0.9:.1f} - {final_yield * 1.1:.1f} kg
- Yield per m²: {final_yield / float(polyhouse_area):.1f} kg/m²

**Factors Considered:**
- Weather conditions (simulated)
- Soil quality (good)
- Plant health (healthy)
- Growing season length
"""
    
    return result

def predict_harvest_date(crop_type, planting_date):
    """Predict harvest date based on crop type and planting date"""
    if not crop_type or not planting_date:
        return "Please select crop type and planting date."
    
    # Harvest periods for different crops (in days)
    harvest_periods = {
        "Tomato": 75,
        "Cucumber": 60,
        "Bell Pepper": 80,
        "Lettuce": 45,
        "Spinach": 30
    }
    
    planting_dt = datetime.strptime(planting_date, "%Y-%m-%d")
    harvest_days = harvest_periods.get(crop_type, 60)
    harvest_date = planting_dt + timedelta(days=harvest_days)
    
    result = f"""
📅 **Harvest Date Prediction**

**Crop Information:**
- Crop Type: {crop_type}
- Planting Date: {planting_date}
- Growing Period: {harvest_periods.get(crop_type, 60)} days

**Predicted Harvest:**
- Harvest Date: {harvest_date.strftime('%Y-%m-%d')}
- Days to Harvest: {harvest_days} days
- Harvest Window: {harvest_date.strftime('%B %d, %Y')}

**Harvest Tips:**
- Monitor plant maturity indicators
- Check fruit/vegetable size and color
- Test for optimal ripeness
- Plan harvesting schedule
"""
    
    return result

def get_weather_info():
    """Simulate weather information"""
    weather_data = {
        "temperature": random.randint(18, 28),
        "humidity": random.randint(60, 80),
        "rainfall": random.uniform(0, 5),
        "wind_speed": random.uniform(2, 8)
    }
    
    result = f"""
🌤️ **Current Weather Conditions**

**Temperature:** {weather_data['temperature']}°C
**Humidity:** {weather_data['humidity']}%
**Rainfall:** {weather_data['rainfall']:.1f} mm
**Wind Speed:** {weather_data['wind_speed']:.1f} m/s

**Growing Conditions:** Optimal ✅
**Recommendation:** Continue current care routine
"""
    
    return result

def create_dashboard():
    """Create a simple dashboard"""
    dashboard_html = """
    <div style="padding: 20px; font-family: Arial, sans-serif;">
        <h2>🌾 Crop Wizards Dashboard</h2>
        
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-top: 20px;">
            <div style="background: #f0f8ff; padding: 15px; border-radius: 8px; border-left: 4px solid #007bff;">
                <h3>📊 Total Plants</h3>
                <p style="font-size: 24px; margin: 0; color: #007bff;">1,250</p>
                <p style="margin: 5px 0 0 0; color: #666;">+5% from last week</p>
            </div>
            
            <div style="background: #f0fff0; padding: 15px; border-radius: 8px; border-left: 4px solid #28a745;">
                <h3>🌱 Healthy Plants</h3>
                <p style="font-size: 24px; margin: 0; color: #28a745;">1,180</p>
                <p style="margin: 5px 0 0 0; color: #666;">94% health rate</p>
            </div>
            
            <div style="background: #fff8f0; padding: 15px; border-radius: 8px; border-left: 4px solid #ff8c00;">
                <h3>📈 Expected Yield</h3>
                <p style="font-size: 24px; margin: 0; color: #ff8c00;">2,450 kg</p>
                <p style="margin: 5px 0 0 0; color: #666;">This season</p>
            </div>
            
            <div style="background: #f8f0ff; padding: 15px; border-radius: 8px; border-left: 4px solid #6f42c1;">
                <h3>💰 Revenue</h3>
                <p style="font-size: 24px; margin: 0; color: #6f42c1;">$12,250</p>
                <p style="margin: 5px 0 0 0; color: #666;">Projected</p>
            </div>
        </div>
        
        <div style="margin-top: 30px;">
            <h3>📅 Upcoming Tasks</h3>
            <ul style="list-style: none; padding: 0;">
                <li style="padding: 10px; background: #f8f9fa; margin: 5px 0; border-radius: 5px;">
                    🌱 Water tomato plants (Due: Today)
                </li>
                <li style="padding: 10px; background: #f8f9fa; margin: 5px 0; border-radius: 5px;">
                    🍅 Harvest cherry tomatoes (Due: Tomorrow)
                </li>
                <li style="padding: 10px; background: #f8f9fa; margin: 5px 0; border-radius: 5px;">
                    🌿 Apply fertilizer (Due: In 3 days)
                </li>
            </ul>
        </div>
    </div>
    """
    return dashboard_html

# Create the Gradio interface
with gr.Blocks(title="🌾 Crop Wizards - AI-Powered Farming Assistant", theme=gr.themes.Soft()) as app:
    gr.Markdown("""
    # 🌾 Crop Wizards - AI-Powered Farming Assistant
    
    Welcome to Crop Wizards! Your intelligent farming companion for polyhouse agriculture.
    """)
    
    with gr.Tabs():
        # Plant Analysis Tab
        with gr.Tab("🔍 Plant Analysis"):
            gr.Markdown("### Upload a plant image for AI analysis")
            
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
                        label="Analysis Results",
                        value="Upload an image to see AI analysis results..."
                    )
            
            analyze_btn.click(
                analyze_plant_image,
                inputs=[plant_image],
                outputs=[analysis_output]
            )
        
        # Yield Prediction Tab
        with gr.Tab("📊 Yield Prediction"):
            gr.Markdown("### Predict your crop yield")
            
            with gr.Row():
                with gr.Column():
                    crop_type = gr.Dropdown(
                        choices=["Tomato", "Cucumber", "Bell Pepper", "Lettuce", "Spinach"],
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
                    predict_yield_btn = gr.Button("📊 Predict Yield", variant="primary")
                
                with gr.Column():
                    yield_output = gr.Markdown(
                        label="Yield Prediction",
                        value="Fill in the details to see yield prediction..."
                    )
            
            predict_yield_btn.click(
                predict_yield,
                inputs=[crop_type, planting_date, polyhouse_area, plant_density],
                outputs=[yield_output]
            )
        
        # Harvest Prediction Tab
        with gr.Tab("📅 Harvest Prediction"):
            gr.Markdown("### Predict harvest dates")
            
            with gr.Row():
                with gr.Column():
                    harvest_crop_type = gr.Dropdown(
                        choices=["Tomato", "Cucumber", "Bell Pepper", "Lettuce", "Spinach"],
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
                        label="Harvest Prediction",
                        value="Select crop type and planting date to see harvest prediction..."
                    )
            
            predict_harvest_btn.click(
                predict_harvest_date,
                inputs=[harvest_crop_type, harvest_planting_date],
                outputs=[harvest_output]
            )
        
        # Weather Tab
        with gr.Tab("🌤️ Weather"):
            gr.Markdown("### Current weather conditions")
            
            weather_btn = gr.Button("🌤️ Get Weather Info", variant="primary")
            weather_output = gr.Markdown(
                label="Weather Information",
                value="Click the button to get current weather information..."
            )
            
            weather_btn.click(
                get_weather_info,
                outputs=[weather_output]
            )
        
        # Dashboard Tab
        with gr.Tab("📊 Dashboard"):
            gr.Markdown("### Farm Dashboard")
            
            dashboard_btn = gr.Button("🔄 Refresh Dashboard", variant="primary")
            dashboard_output = gr.HTML(
                value=create_dashboard(),
                label="Farm Dashboard"
            )
            
            dashboard_btn.click(
                create_dashboard,
                outputs=[dashboard_output]
            )
        
        # Measurement Tools Tab
        with gr.Tab("📏 Measurement Tools"):
            gr.Markdown("### Farming measurement tools")
            
            with gr.Row():
                with gr.Column():
                    gr.Markdown("""
                    #### Available Tools:
                    - **Plant Density Calculator**: Calculate optimal plant spacing
                    - **Polyhouse Dimensions**: Measure polyhouse area
                    - **Yield Scaling**: Scale yields for different areas
                    - **Fertilizer Calculator**: Calculate fertilizer requirements
                    """)
                    
                    # Simple calculators
                    area_length = gr.Number(label="Length (m)", value=10)
                    area_width = gr.Number(label="Width (m)", value=10)
                    calculate_area_btn = gr.Button("📐 Calculate Area", variant="primary")
                    
                with gr.Column():
                    area_result = gr.Markdown(
                        label="Area Calculation",
                        value="Enter length and width to calculate area..."
                    )
            
            def calculate_area(length, width):
                if length and width:
                    area = length * width
                    return f"**Area Calculation:**\n\n- Length: {length} m\n- Width: {width} m\n- **Total Area: {area} m²**"
                return "Please enter both length and width."
            
            calculate_area_btn.click(
                calculate_area,
                inputs=[area_length, area_width],
                outputs=[area_result]
            )

# Launch the app
if __name__ == "__main__":
    app.launch(
        server_name="0.0.0.0",
        server_port=7861,
        share=True,
        debug=True
    )
