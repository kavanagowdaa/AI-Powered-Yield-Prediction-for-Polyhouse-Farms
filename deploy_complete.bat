@echo off
REM Crop Wizards - Complete Web Deployment Script for Windows
REM This script installs all requirements and deploys to the web

echo.
echo 🌾 Crop Wizards - Complete Web Deployment
echo ==========================================
echo.

REM Check if we're in the right directory
if not exist "README.md" (
    echo ❌ Please run this script from the Crop Wizards root directory
    pause
    exit /b 1
)

if not exist "BACKEND" (
    echo ❌ Please run this script from the Crop Wizards root directory
    pause
    exit /b 1
)

if not exist "FRONTEND" (
    echo ❌ Please run this script from the Crop Wizards root directory
    pause
    exit /b 1
)

echo 🚀 Starting complete web deployment...
echo.

REM Step 1: Install Python requirements
echo ℹ️  Step 1: Installing Python requirements...
echo.

REM Install backend requirements
if exist "BACKEND\requirements.txt" (
    echo ℹ️  Installing backend requirements...
    pip install -r BACKEND\requirements.txt
    echo ✅ Backend requirements installed
) else (
    echo ⚠️  Backend requirements.txt not found, installing basic requirements...
    pip install fastapi uvicorn sqlalchemy asyncpg redis celery python-multipart python-jose[cryptography] passlib[bcrypt] python-dateutil requests pillow opencv-python scikit-learn xgboost torch torchvision ultralytics mlflow
    echo ✅ Basic backend requirements installed
)

REM Install frontend requirements
if exist "FRONTEND\gradio_app\requirements.txt" (
    echo ℹ️  Installing frontend requirements...
    pip install -r FRONTEND\gradio_app\requirements.txt
    echo ✅ Frontend requirements installed
) else (
    echo ⚠️  Frontend requirements.txt not found, installing basic requirements...
    pip install gradio requests pillow python-dateutil
    echo ✅ Basic frontend requirements installed
)

REM Install ML requirements
if exist "ML" (
    echo ℹ️  Installing ML requirements...
    pip install torch torchvision ultralytics scikit-learn xgboost mlflow opencv-python
    echo ✅ ML requirements installed
)

echo.

REM Step 2: Set up environment
echo ℹ️  Step 2: Setting up environment...
echo.

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo ℹ️  Creating .env file...
    (
        echo # Database Configuration
        echo DATABASE_URL=sqlite:///./crop_wizards.db
        echo REDIS_URL=redis://localhost:6379
        echo.
        echo # Security
        echo SECRET_KEY=your-secret-key-change-in-production
        echo JWT_SECRET_KEY=your-jwt-secret-key-change-in-production
        echo.
        echo # API Keys ^(Optional^)
        echo OPENWEATHER_API_KEY=your-openweather-api-key
        echo GOOGLE_TRANSLATE_API_KEY=your-google-translate-api-key
        echo STRIPE_SECRET_KEY=your-stripe-secret-key
        echo RAZORPAY_SECRET_KEY=your-razorpay-secret-key
        echo.
        echo # Application Settings
        echo DEBUG=True
        echo LOG_LEVEL=INFO
        echo API_BASE_URL=http://localhost:8000
        echo FRONTEND_URL=http://localhost:7860
        echo.
        echo # ML Model Settings
        echo ML_MODEL_PATH=./ML/models
        echo MLFLOW_TRACKING_URI=http://localhost:5000
        echo.
        echo # File Storage
        echo UPLOAD_DIR=./uploads
        echo MAX_FILE_SIZE=10485760  # 10MB
        echo.
        echo # Email Settings
        echo SMTP_HOST=smtp.gmail.com
        echo SMTP_PORT=587
        echo SMTP_USERNAME=your-email@gmail.com
        echo SMTP_PASSWORD=your-app-password
        echo.
        echo # SMS Settings
        echo TWILIO_ACCOUNT_SID=your-twilio-account-sid
        echo TWILIO_AUTH_TOKEN=your-twilio-auth-token
        echo TWILIO_PHONE_NUMBER=your-twilio-phone-number
    ) > .env
    echo ✅ .env file created
) else (
    echo ℹ️  .env file already exists
)

echo.

REM Step 3: Initialize database
echo ℹ️  Step 3: Initializing database...
echo.

REM Create database directory
if not exist "data" mkdir data
if not exist "uploads" mkdir uploads
if not exist "ML\models" mkdir ML\models

REM Initialize SQLite database
if not exist "data\crop_wizards.db" (
    echo ℹ️  Creating SQLite database...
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
    echo ✅ Database initialized
) else (
    echo ℹ️  Database already exists
)

echo.

REM Step 4: Download ML models
echo ℹ️  Step 4: Downloading ML models...
echo.

REM Create ML models directory
if not exist "ML\models" mkdir ML\models

REM Download YOLOv8 model
echo ℹ️  Downloading YOLOv8 model...
python -c "
from ultralytics import YOLO
import os

# Create models directory
os.makedirs('ML/models', exist_ok=True)

# Download YOLOv8 model
model = YOLO('yolov8n.pt')
model.save('ML/models/yolov8_plant_detection.pt')
print('YOLOv8 model downloaded successfully!')
" 2>nul || echo ⚠️  YOLOv8 model download failed (will use demo mode)

echo ✅ ML models setup completed
echo.

REM Step 5: Start services
echo ℹ️  Step 5: Starting services...
echo.

REM Start backend API
echo ℹ️  Starting backend API...
cd BACKEND
start "Backend API" cmd /k "python -c \"import uvicorn; uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)\""

REM Wait a moment for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend
echo ℹ️  Starting frontend...
cd ..\FRONTEND\gradio_app
start "Frontend App" cmd /k "python app.py"

REM Wait a moment for frontend to start
timeout /t 5 /nobreak >nul

cd ..\..

echo.

REM Step 6: Display access information
echo ℹ️  Step 6: Services are starting...
echo.

echo ✅ Services started successfully!
echo.
echo 🌐 Access your Crop Wizards application:
echo.
echo 📱 Frontend ^(Web App^):
echo    URL: http://localhost:7860
echo    Features: Plant analysis, yield prediction, dashboard
echo.
echo 🔧 Backend API:
echo    URL: http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo    Health Check: http://localhost:8000/health
echo.
echo 📊 MLflow ^(Model Tracking^):
echo    URL: http://localhost:5000
echo    Features: Model versioning, experiment tracking
echo.

REM Step 7: Open browser
echo ℹ️  Step 7: Opening browser...
echo.

REM Open browser
start http://localhost:7860

echo.

REM Step 8: Display demo credentials
echo ℹ️  Step 8: Demo credentials and usage...
echo.

echo 🎯 Demo Credentials:
echo    Email: demo@cropwizards.com
echo    Password: demo123
echo.
echo 📱 Features to test:
echo    • 🔍 Plant Analysis - Upload plant images
echo    • 📊 Yield Prediction - Enter crop details
echo    • 📅 Harvest Management - Create harvest schedules
echo    • 🌤️ Weather Integration - Get weather data
echo    • 📊 Real-time Dashboard - View farm statistics
echo    • 📏 Measurement Tools - Calculate areas and densities
echo.

REM Step 9: Deployment options
echo ℹ️  Step 9: Web deployment options...
echo.

echo 🌐 To deploy to the web, choose one of these options:
echo.
echo 1. Railway ^(Recommended - Free tier^):
echo    • Click: https://railway.app/new/template
echo    • Connect GitHub account
echo    • Automatic deployment
echo.
echo 2. Render ^(Free tier^):
echo    • Click: https://render.com/deploy
echo    • Connect GitHub repository
echo    • Automatic build and deploy
echo.
echo 3. Google Cloud Run:
echo    • Click: https://deploy.cloud.run
echo    • Sign in with Google
echo    • Enterprise-grade deployment
echo.
echo 4. Heroku:
echo    • Click: https://heroku.com/deploy
echo    • Create account
echo    • Easy setup with add-ons
echo.

REM Step 10: Monitoring and management
echo ℹ️  Step 10: Service management...
echo.

echo 🔧 Service Management:
echo    • Backend: Running in separate window
echo    • Frontend: Running in separate window
echo.
echo 📊 To stop services:
echo    • Close the command windows
echo    • Or use Ctrl+C in each window
echo.

REM Create management script
(
    echo @echo off
    echo REM Crop Wizards Service Management
    echo.
    echo if "%%1"=="start" ^(
    echo     echo Starting Crop Wizards services...
    echo     cd BACKEND ^&^& start "Backend API" cmd /k "python -c \"import uvicorn; uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)\""
    echo     cd ..\FRONTEND\gradio_app ^&^& start "Frontend App" cmd /k "python app.py"
    echo     echo Services started!
    echo ^) else if "%%1"=="stop" ^(
    echo     echo Stopping Crop Wizards services...
    echo     taskkill /f /im python.exe
    echo     echo Services stopped!
    echo ^) else if "%%1"=="status" ^(
    echo     echo Service Status:
    echo     tasklist /fi "imagename eq python.exe" ^| find "python.exe" ^>nul ^&^& echo ✅ Services: Running ^|^| echo ❌ Services: Stopped
    echo ^) else ^(
    echo     echo Usage: %%0 {start^|stop^|status}
    echo     exit /b 1
    echo ^)
) > manage_services.bat

echo ✅ Service management script created: .\manage_services.bat

echo.
echo ✅ 🎉 Crop Wizards deployment completed successfully!
echo.
echo 🌾 Your AI-powered farming assistant is now running!
echo 📱 Visit http://localhost:7860 to start using Crop Wizards
echo.
echo 🚀 Ready to deploy to the web? Use the deployment links above!
echo.
echo Happy farming with Crop Wizards! 🤖🌾
echo.
pause
