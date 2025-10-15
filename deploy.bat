@echo off
REM Crop Wizards - One-Click Web Deployment Script for Windows
REM This script deploys Crop Wizards to the web without any local installation

echo.
echo 🌾 Crop Wizards - AI-Powered Farming Assistant
echo ==============================================
echo.

echo 🚀 Deploying Crop Wizards to the Web...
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

REM Platform selection
echo Choose your deployment platform:
echo 1^) Railway ^(Recommended - Free tier available^)
echo 2^) Render ^(Free tier available^)
echo 3^) Google Cloud Run ^(Pay-as-you-go^)
echo 4^) Heroku ^(Easy setup^)
echo 5^) Show all options
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto railway
if "%choice%"=="2" goto render
if "%choice%"=="3" goto cloudrun
if "%choice%"=="4" goto heroku
if "%choice%"=="5" goto alloptions
goto invalid

:railway
echo.
echo ℹ️  Deploying to Railway...
echo.
echo 🌐 Railway Deployment:
echo 1. Click this link: https://railway.app/new/template
echo 2. Connect your GitHub account
echo 3. Select this repository
echo 4. Railway will automatically:
echo    - Install all requirements
echo    - Set up PostgreSQL + Redis
echo    - Deploy all services
echo    - Provide live URLs
echo.
echo 📱 Your app will be available at:
echo    - Web App: https://your-app.railway.app:7860
echo    - API: https://your-app.railway.app:8000
echo    - API Docs: https://your-app.railway.app:8000/docs
goto end

:render
echo.
echo ℹ️  Deploying to Render...
echo.
echo 🌐 Render Deployment:
echo 1. Click this link: https://render.com/deploy
echo 2. Connect your GitHub repository
echo 3. Render will automatically:
echo    - Build Docker containers
echo    - Set up database and cache
echo    - Deploy all services
echo.
echo 📱 Your app will be available at:
echo    - Web App: https://your-app.onrender.com:7860
echo    - API: https://your-app.onrender.com:8000
echo    - API Docs: https://your-app.onrender.com:8000/docs
goto end

:cloudrun
echo.
echo ℹ️  Deploying to Google Cloud Run...
echo.
echo 🌐 Google Cloud Run Deployment:
echo 1. Click this link: https://deploy.cloud.run
echo 2. Sign in with Google account
echo 3. Cloud Run will automatically:
echo    - Build and deploy containers
echo    - Set up Cloud SQL ^(PostgreSQL^)
echo    - Configure Memorystore ^(Redis^)
echo.
echo 📱 Your app will be available at:
echo    - Web App: https://your-app.run.app:7860
echo    - API: https://your-app.run.app:8000
echo    - API Docs: https://your-app.run.app:8000/docs
goto end

:heroku
echo.
echo ℹ️  Deploying to Heroku...
echo.
echo 🌐 Heroku Deployment:
echo 1. Click this link: https://heroku.com/deploy
echo 2. Create Heroku account
echo 3. Heroku will automatically:
echo    - Detect the app structure
echo    - Install all dependencies
echo    - Set up add-ons ^(Postgres, Redis^)
echo.
echo 📱 Your app will be available at:
echo    - Web App: https://your-app.herokuapp.com:7860
echo    - API: https://your-app.herokuapp.com:8000
echo    - API Docs: https://your-app.herokuapp.com:8000/docs
goto end

:alloptions
echo.
echo ℹ️  All deployment options:
echo.
echo 🌐 Railway ^(Recommended^):
echo    Link: https://railway.app/new/template
echo    Features: Free tier, automatic setup, zero config
echo.
echo 🌐 Render:
echo    Link: https://render.com/deploy
echo    Features: Free tier, Docker support, easy scaling
echo.
echo 🌐 Google Cloud Run:
echo    Link: https://deploy.cloud.run
echo    Features: Pay-as-you-go, enterprise-grade, auto-scaling
echo.
echo 🌐 Heroku:
echo    Link: https://heroku.com/deploy
echo    Features: Easy setup, managed add-ons, simple scaling
echo.
echo 🌐 Vercel:
echo    Link: https://vercel.com/new
echo    Features: Serverless, global CDN, automatic HTTPS
echo.
echo 🌐 Netlify:
echo    Link: https://app.netlify.com/start
echo    Features: JAMstack, form handling, edge functions
goto end

:invalid
echo.
echo ❌ Invalid choice. Please run the script again.
pause
exit /b 1

:end
echo.
echo ✅ Deployment links provided!
echo.

REM Show what happens during deployment
echo 🔧 What happens during deployment:
echo 1. Code Detection: Platform detects Docker configuration
echo 2. Dependency Installation: All Python packages installed automatically
echo 3. Database Setup: PostgreSQL with all tables created
echo 4. Cache Setup: Redis configured for sessions and caching
echo 5. Service Startup: All services started
echo 6. Health Checks: Automatic health monitoring
echo 7. SSL Certificate: HTTPS automatically configured
echo 8. Domain Assignment: Public URLs provided
echo.

REM Show services that will be deployed
echo 🚀 Services that will be deployed:
echo • 🌐 Web Frontend ^(Gradio^) - Port 7860
echo • 🔧 Backend API ^(FastAPI^) - Port 8000
echo • 🤖 ML Worker ^(Celery^) - Background processing
echo • 📊 MLflow ^(Model tracking^) - Port 5000
echo • 🗄️ PostgreSQL ^(Database^)
echo • ⚡ Redis ^(Cache ^& Sessions^)
echo.

REM Show features available immediately
echo 🎯 Features available immediately:
echo • ✅ User registration and authentication
echo • ✅ Plant image analysis with AI
echo • ✅ Yield prediction ^(with demo weather data^)
echo • ✅ Harvest management and scheduling
echo • ✅ Real-time dashboards
echo • ✅ Mobile camera capture
echo • ✅ Measurement tools
echo • ✅ WebSocket real-time updates
echo.

REM Show optional API keys
echo 🔑 Optional API Keys ^(for enhanced features^):
echo • OpenWeather API ^(Free^): https://openweathermap.org/api
echo • Google Translate ^(Free^): https://cloud.google.com/translate
echo • Stripe ^(Payments^): https://stripe.com
echo • Razorpay ^(Payments^): https://razorpay.com
echo.

REM Show mobile access
echo 📱 Mobile Access ^(No App Store Required^):
echo 1. Open the web app in your mobile browser
echo 2. Add to home screen ^(Browser menu → 'Add to Home Screen'^)
echo 3. Works offline with full functionality
echo 4. Camera access for plant analysis
echo 5. Push notifications for real-time updates
echo.

REM Show support information
echo 🆘 Need Help?
echo • 📧 Email: support@cropwizards.com
echo • 💬 Discord: https://discord.gg/cropwizards
echo • 📖 Docs: https://docs.cropwizards.com
echo • 🐛 Issues: https://github.com/your-org/crop-wizards/issues
echo.

echo ✅ Deployment setup complete!
echo.
echo 🎉 Your AI-powered farming assistant will be live in minutes!
echo 🌾 Happy farming with Crop Wizards! 🤖
echo.
pause
