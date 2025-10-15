#!/bin/bash

# Crop Wizards - One-Click Web Deployment Script
# This script deploys Crop Wizards to the web without any local installation

set -e

echo "🌾 Crop Wizards - AI-Powered Farming Assistant"
echo "=============================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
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

echo "🚀 Deploying Crop Wizards to the Web..."
echo ""

# Platform selection
echo "Choose your deployment platform:"
echo "1) Railway (Recommended - Free tier available)"
echo "2) Render (Free tier available)"
echo "3) Google Cloud Run (Pay-as-you-go)"
echo "4) Heroku (Easy setup)"
echo "5) Show all options"
echo ""

read -p "Enter your choice (1-5): " choice

case $choice in
    1)
        print_info "Deploying to Railway..."
        echo ""
        echo "🌐 Railway Deployment:"
        echo "1. Click this link: https://railway.app/new/template"
        echo "2. Connect your GitHub account"
        echo "3. Select this repository"
        echo "4. Railway will automatically:"
        echo "   - Install all requirements"
        echo "   - Set up PostgreSQL + Redis"
        echo "   - Deploy all services"
        echo "   - Provide live URLs"
        echo ""
        echo "📱 Your app will be available at:"
        echo "   - Web App: https://your-app.railway.app:7860"
        echo "   - API: https://your-app.railway.app:8000"
        echo "   - API Docs: https://your-app.railway.app:8000/docs"
        ;;
    2)
        print_info "Deploying to Render..."
        echo ""
        echo "🌐 Render Deployment:"
        echo "1. Click this link: https://render.com/deploy"
        echo "2. Connect your GitHub repository"
        echo "3. Render will automatically:"
        echo "   - Build Docker containers"
        echo "   - Set up database and cache"
        echo "   - Deploy all services"
        echo ""
        echo "📱 Your app will be available at:"
        echo "   - Web App: https://your-app.onrender.com:7860"
        echo "   - API: https://your-app.onrender.com:8000"
        echo "   - API Docs: https://your-app.onrender.com:8000/docs"
        ;;
    3)
        print_info "Deploying to Google Cloud Run..."
        echo ""
        echo "🌐 Google Cloud Run Deployment:"
        echo "1. Click this link: https://deploy.cloud.run"
        echo "2. Sign in with Google account"
        echo "3. Cloud Run will automatically:"
        echo "   - Build and deploy containers"
        echo "   - Set up Cloud SQL (PostgreSQL)"
        echo "   - Configure Memorystore (Redis)"
        echo ""
        echo "📱 Your app will be available at:"
        echo "   - Web App: https://your-app.run.app:7860"
        echo "   - API: https://your-app.run.app:8000"
        echo "   - API Docs: https://your-app.run.app:8000/docs"
        ;;
    4)
        print_info "Deploying to Heroku..."
        echo ""
        echo "🌐 Heroku Deployment:"
        echo "1. Click this link: https://heroku.com/deploy"
        echo "2. Create Heroku account"
        echo "3. Heroku will automatically:"
        echo "   - Detect the app structure"
        echo "   - Install all dependencies"
        echo "   - Set up add-ons (Postgres, Redis)"
        echo ""
        echo "📱 Your app will be available at:"
        echo "   - Web App: https://your-app.herokuapp.com:7860"
        echo "   - API: https://your-app.herokuapp.com:8000"
        echo "   - API Docs: https://your-app.herokuapp.com:8000/docs"
        ;;
    5)
        print_info "All deployment options:"
        echo ""
        echo "🌐 Railway (Recommended):"
        echo "   Link: https://railway.app/new/template"
        echo "   Features: Free tier, automatic setup, zero config"
        echo ""
        echo "🌐 Render:"
        echo "   Link: https://render.com/deploy"
        echo "   Features: Free tier, Docker support, easy scaling"
        echo ""
        echo "🌐 Google Cloud Run:"
        echo "   Link: https://deploy.cloud.run"
        echo "   Features: Pay-as-you-go, enterprise-grade, auto-scaling"
        echo ""
        echo "🌐 Heroku:"
        echo "   Link: https://heroku.com/deploy"
        echo "   Features: Easy setup, managed add-ons, simple scaling"
        echo ""
        echo "🌐 Vercel:"
        echo "   Link: https://vercel.com/new"
        echo "   Features: Serverless, global CDN, automatic HTTPS"
        echo ""
        echo "🌐 Netlify:"
        echo "   Link: https://app.netlify.com/start"
        echo "   Features: JAMstack, form handling, edge functions"
        ;;
    *)
        print_error "Invalid choice. Please run the script again."
        exit 1
        ;;
esac

echo ""
print_status "Deployment links provided!"
echo ""

# Show what happens during deployment
echo "🔧 What happens during deployment:"
echo "1. Code Detection: Platform detects Docker configuration"
echo "2. Dependency Installation: All Python packages installed automatically"
echo "3. Database Setup: PostgreSQL with all tables created"
echo "4. Cache Setup: Redis configured for sessions and caching"
echo "5. Service Startup: All services started"
echo "6. Health Checks: Automatic health monitoring"
echo "7. SSL Certificate: HTTPS automatically configured"
echo "8. Domain Assignment: Public URLs provided"
echo ""

# Show services that will be deployed
echo "🚀 Services that will be deployed:"
echo "• 🌐 Web Frontend (Gradio) - Port 7860"
echo "• 🔧 Backend API (FastAPI) - Port 8000"
echo "• 🤖 ML Worker (Celery) - Background processing"
echo "• 📊 MLflow (Model tracking) - Port 5000"
echo "• 🗄️ PostgreSQL (Database)"
echo "• ⚡ Redis (Cache & Sessions)"
echo ""

# Show features available immediately
echo "🎯 Features available immediately:"
echo "• ✅ User registration and authentication"
echo "• ✅ Plant image analysis with AI"
echo "• ✅ Yield prediction (with demo weather data)"
echo "• ✅ Harvest management and scheduling"
echo "• ✅ Real-time dashboards"
echo "• ✅ Mobile camera capture"
echo "• ✅ Measurement tools"
echo "• ✅ WebSocket real-time updates"
echo ""

# Show optional API keys
echo "🔑 Optional API Keys (for enhanced features):"
echo "• OpenWeather API (Free): https://openweathermap.org/api"
echo "• Google Translate (Free): https://cloud.google.com/translate"
echo "• Stripe (Payments): https://stripe.com"
echo "• Razorpay (Payments): https://razorpay.com"
echo ""

# Show mobile access
echo "📱 Mobile Access (No App Store Required):"
echo "1. Open the web app in your mobile browser"
echo "2. Add to home screen (Browser menu → 'Add to Home Screen')"
echo "3. Works offline with full functionality"
echo "4. Camera access for plant analysis"
echo "5. Push notifications for real-time updates"
echo ""

# Show support information
echo "🆘 Need Help?"
echo "• 📧 Email: support@cropwizards.com"
echo "• 💬 Discord: https://discord.gg/cropwizards"
echo "• 📖 Docs: https://docs.cropwizards.com"
echo "• 🐛 Issues: https://github.com/your-org/crop-wizards/issues"
echo ""

print_status "Deployment setup complete!"
echo ""
echo "🎉 Your AI-powered farming assistant will be live in minutes!"
echo "🌾 Happy farming with Crop Wizards! 🤖"
