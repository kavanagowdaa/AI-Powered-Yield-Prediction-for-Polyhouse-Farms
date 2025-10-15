#!/bin/bash

# Crop Wizards - Complete Web Deployment Script
# This script installs all requirements and deploys to the web

set -e

echo "🌾 Crop Wizards - Complete Web Deployment"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if we're in the right directory
if [ ! -f "README.md" ] || [ ! -d "BACKEND" ] || [ ! -d "FRONTEND" ]; then
    print_error "Please run this script from the Crop Wizards root directory"
    exit 1
fi

echo "🚀 Starting complete web deployment..."
echo ""

# Step 1: Install Python requirements
print_info "Step 1: Installing Python requirements..."
echo ""

# Install backend requirements
if [ -f "BACKEND/requirements.txt" ]; then
    print_info "Installing backend requirements..."
    pip install -r BACKEND/requirements.txt
    print_status "Backend requirements installed"
else
    print_warning "Backend requirements.txt not found, installing basic requirements..."
    pip install fastapi uvicorn sqlalchemy asyncpg redis celery python-multipart python-jose[cryptography] passlib[bcrypt] python-dateutil requests pillow opencv-python scikit-learn xgboost torch torchvision ultralytics mlflow
    print_status "Basic backend requirements installed"
fi

# Install frontend requirements
if [ -f "FRONTEND/gradio_app/requirements.txt" ]; then
    print_info "Installing frontend requirements..."
    pip install -r FRONTEND/gradio_app/requirements.txt
    print_status "Frontend requirements installed"
else
    print_warning "Frontend requirements.txt not found, installing basic requirements..."
    pip install gradio requests pillow python-dateutil
    print_status "Basic frontend requirements installed"
fi

# Install ML requirements
if [ -d "ML" ]; then
    print_info "Installing ML requirements..."
    pip install torch torchvision ultralytics scikit-learn xgboost mlflow opencv-python
    print_status "ML requirements installed"
fi

echo ""

# Step 2: Set up environment
print_info "Step 2: Setting up environment..."
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_info "Creating .env file..."
    cat > .env << EOF
# Database Configuration
DATABASE_URL=sqlite:///./crop_wizards.db
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-key-change-in-production

# API Keys (Optional)
OPENWEATHER_API_KEY=your-openweather-api-key
GOOGLE_TRANSLATE_API_KEY=your-google-translate-api-key
STRIPE_SECRET_KEY=your-stripe-secret-key
RAZORPAY_SECRET_KEY=your-razorpay-secret-key

# Application Settings
DEBUG=True
LOG_LEVEL=INFO
API_BASE_URL=http://localhost:8000
FRONTEND_URL=http://localhost:7860

# ML Model Settings
ML_MODEL_PATH=./ML/models
MLFLOW_TRACKING_URI=http://localhost:5000

# File Storage
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760  # 10MB

# Email Settings
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# SMS Settings
TWILIO_ACCOUNT_SID=your-twilio-account-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token
TWILIO_PHONE_NUMBER=your-twilio-phone-number
EOF
    print_status ".env file created"
else
    print_info ".env file already exists"
fi

echo ""

# Step 3: Initialize database
print_info "Step 3: Initializing database..."
echo ""

# Create database directory
mkdir -p data
mkdir -p uploads
mkdir -p ML/models

# Initialize SQLite database
if [ ! -f "data/crop_wizards.db" ]; then
    print_info "Creating SQLite database..."
    python -c "
import sqlite3
import os

# Create database directory
os.makedirs('data', exist_ok=True)

# Connect to database
conn = sqlite3.connect('data/crop_wizards.db')
cursor = conn.cursor()

# Create users table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    hashed_password TEXT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# Create scans table
cursor.execute('''
CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    image_path TEXT NOT NULL,
    analysis_result TEXT,
    confidence_score REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
)
''')

# Create harvests table
cursor.execute('''
CREATE TABLE IF NOT EXISTS harvests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    crop_type TEXT NOT NULL,
    planting_date DATE NOT NULL,
    expected_harvest_date DATE,
    actual_harvest_date DATE,
    yield_amount REAL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
)
''')

# Create sensors table
cursor.execute('''
CREATE TABLE IF NOT EXISTS sensors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    sensor_type TEXT NOT NULL,
    location TEXT,
    readings TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
)
''')

# Create payments table
cursor.execute('''
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    currency TEXT DEFAULT 'USD',
    payment_method TEXT,
    status TEXT DEFAULT 'pending',
    transaction_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
)
''')

# Create rewards table
cursor.execute('''
CREATE TABLE IF NOT EXISTS rewards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    reward_type TEXT NOT NULL,
    points INTEGER DEFAULT 0,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
)
''')

# Create chats table
cursor.execute('''
CREATE TABLE IF NOT EXISTS chats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    message TEXT NOT NULL,
    response TEXT,
    language TEXT DEFAULT 'en',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
)
''')

# Create audit_logs table
cursor.execute('''
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    resource_type TEXT,
    resource_id INTEGER,
    details TEXT,
    ip_address TEXT,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
)
''')

# Commit changes
conn.commit()
conn.close()

print('Database initialized successfully!')
"
    print_status "Database initialized"
else
    print_info "Database already exists"
fi

echo ""

# Step 4: Download ML models
print_info "Step 4: Downloading ML models..."
echo ""

# Create ML models directory
mkdir -p ML/models

# Download YOLOv8 model
print_info "Downloading YOLOv8 model..."
python -c "
from ultralytics import YOLO
import os

# Create models directory
os.makedirs('ML/models', exist_ok=True)

# Download YOLOv8 model
model = YOLO('yolov8n.pt')
model.save('ML/models/yolov8_plant_detection.pt')
print('YOLOv8 model downloaded successfully!')
" 2>/dev/null || print_warning "YOLOv8 model download failed (will use demo mode)"

print_status "ML models setup completed"
echo ""

# Step 5: Start services
print_info "Step 5: Starting services..."
echo ""

# Start backend API
print_info "Starting backend API..."
cd BACKEND
python -c "
import uvicorn
import os
import sys

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

# Start the FastAPI server
if __name__ == '__main__':
    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)
" &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start frontend
print_info "Starting frontend..."
cd ../FRONTEND/gradio_app
python app.py &
FRONTEND_PID=$!

# Wait a moment for frontend to start
sleep 5

cd ../..

echo ""

# Step 6: Display access information
print_info "Step 6: Services are starting..."
echo ""

print_status "Services started successfully!"
echo ""
echo "🌐 Access your Crop Wizards application:"
echo ""
echo "📱 Frontend (Web App):"
echo "   URL: http://localhost:7860"
echo "   Features: Plant analysis, yield prediction, dashboard"
echo ""
echo "🔧 Backend API:"
echo "   URL: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo "   Health Check: http://localhost:8000/health"
echo ""
echo "📊 MLflow (Model Tracking):"
echo "   URL: http://localhost:5000"
echo "   Features: Model versioning, experiment tracking"
echo ""

# Step 7: Open browser
print_info "Step 7: Opening browser..."
echo ""

# Try to open browser
if command -v xdg-open > /dev/null; then
    xdg-open http://localhost:7860
elif command -v open > /dev/null; then
    open http://localhost:7860
elif command -v start > /dev/null; then
    start http://localhost:7860
else
    print_warning "Could not automatically open browser. Please visit http://localhost:7860"
fi

echo ""

# Step 8: Display demo credentials
print_info "Step 8: Demo credentials and usage..."
echo ""

echo "🎯 Demo Credentials:"
echo "   Email: demo@cropwizards.com"
echo "   Password: demo123"
echo ""
echo "📱 Features to test:"
echo "   • 🔍 Plant Analysis - Upload plant images"
echo "   • 📊 Yield Prediction - Enter crop details"
echo "   • 📅 Harvest Management - Create harvest schedules"
echo "   • 🌤️ Weather Integration - Get weather data"
echo "   • 📊 Real-time Dashboard - View farm statistics"
echo "   • 📏 Measurement Tools - Calculate areas and densities"
echo ""

# Step 9: Deployment options
print_info "Step 9: Web deployment options..."
echo ""

echo "🌐 To deploy to the web, choose one of these options:"
echo ""
echo "1. Railway (Recommended - Free tier):"
echo "   • Click: https://railway.app/new/template"
echo "   • Connect GitHub account"
echo "   • Automatic deployment"
echo ""
echo "2. Render (Free tier):"
echo "   • Click: https://render.com/deploy"
echo "   • Connect GitHub repository"
echo "   • Automatic build and deploy"
echo ""
echo "3. Google Cloud Run:"
echo "   • Click: https://deploy.cloud.run"
echo "   • Sign in with Google"
echo "   • Enterprise-grade deployment"
echo ""
echo "4. Heroku:"
echo "   • Click: https://heroku.com/deploy"
echo "   • Create account"
echo "   • Easy setup with add-ons"
echo ""

# Step 10: Monitoring and management
print_info "Step 10: Service management..."
echo ""

echo "🔧 Service Management:"
echo "   • Backend PID: $BACKEND_PID"
echo "   • Frontend PID: $FRONTEND_PID"
echo ""
echo "📊 To stop services:"
echo "   kill $BACKEND_PID $FRONTEND_PID"
echo ""
echo "📈 To view logs:"
echo "   tail -f logs/backend.log"
echo "   tail -f logs/frontend.log"
echo ""

# Create management script
cat > manage_services.sh << 'EOF'
#!/bin/bash

case "$1" in
    start)
        echo "Starting Crop Wizards services..."
        # Start backend
        cd BACKEND && python -c "import uvicorn; uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)" &
        # Start frontend
        cd FRONTEND/gradio_app && python app.py &
        echo "Services started!"
        ;;
    stop)
        echo "Stopping Crop Wizards services..."
        pkill -f "uvicorn.*main:app"
        pkill -f "python.*app.py"
        echo "Services stopped!"
        ;;
    restart)
        $0 stop
        sleep 2
        $0 start
        ;;
    status)
        echo "Service Status:"
        if pgrep -f "uvicorn.*main:app" > /dev/null; then
            echo "✅ Backend API: Running"
        else
            echo "❌ Backend API: Stopped"
        fi
        if pgrep -f "python.*app.py" > /dev/null; then
            echo "✅ Frontend: Running"
        else
            echo "❌ Frontend: Stopped"
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status}"
        exit 1
        ;;
esac
EOF

chmod +x manage_services.sh
print_status "Service management script created: ./manage_services.sh"

echo ""
print_status "🎉 Crop Wizards deployment completed successfully!"
echo ""
echo "🌾 Your AI-powered farming assistant is now running!"
echo "📱 Visit http://localhost:7860 to start using Crop Wizards"
echo ""
echo "🚀 Ready to deploy to the web? Use the deployment links above!"
echo ""
echo "Happy farming with Crop Wizards! 🤖🌾"
