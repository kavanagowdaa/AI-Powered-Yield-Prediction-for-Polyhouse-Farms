# Crop Wizards - AI-Powered Farming Assistant

A production-grade agritech SaaS platform for polyhouse farmers, featuring AI-powered plant analysis, yield prediction, harvest scheduling, and multilingual support.

## 🌟 Features

### Core AI/ML Features
- **Plant Analysis**: YOLOv8-based detection of plants, fruits, flowers, pests, and diseases
- **Yield Prediction**: XGBoost models with automatic weather integration
- **Harvest Scheduling**: Automated harvest date prediction from planting data
- **Disease Classification**: CNN models for plant disease identification

### User Experience
- **Multilingual Support**: 8 languages with voice commands
- **Real-time Dashboards**: Live updates via WebSockets
- **Mobile Apps**: React Native iOS/Android with camera integration
- **Offline Capabilities**: PWA with offline-first architecture

### Farming Tools
- **Measurement Tools**: Plant density, polyhouse dimensions, yield scaling (no area conversion UI)
- **Weather Integration**: Automatic GPS-based weather data
- **IoT Integration**: MQTT sensor data and automated controls
- **Market Rates**: Real-time commodity prices and forecasting

### Business Features
- **Payment Processing**: Stripe + Razorpay integration
- **Subscription Management**: Free tier + premium plans
- **Analytics**: Comprehensive farming analytics and reporting
- **Notifications**: Email, SMS, and push notifications

## 🏗️ Architecture

### Tech Stack
- **Backend**: FastAPI, async SQLAlchemy, PostgreSQL, Redis
- **Frontend**: Gradio (web), React Native (mobile)
- **ML**: YOLOv8, XGBoost, PyTorch CNN, MLflow
- **Infrastructure**: Docker, Kubernetes, Terraform
- **Monitoring**: Prometheus, Grafana, Sentry, ELK

### Key Components
- **Authentication**: JWT with refresh tokens, OAuth2, TOTP 2FA
- **Real-time**: WebSocket connections with Redis Pub/Sub
- **Storage**: AWS S3 with local fallback
- **Task Queue**: Celery with Redis broker
- **Monitoring**: Comprehensive observability stack

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.11+
- Node.js 18+ (for mobile app)
- Git

### 1. Clone Repository
```bash
git clone https://github.com/your-org/crop-wizards.git
cd crop-wizards
```

### 2. Environment Setup
```bash
# Copy environment template
cp env.example .env

# Edit configuration
nano .env
```

### 3. Start Development Environment
```bash
# Start all services
make dev

# Or use Docker Compose directly
docker-compose -f INFRASTRUCTURE/docker/docker-compose.yml up -d
```

### 4. Access Applications
- **Web App**: http://localhost:7860
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **MLflow**: http://localhost:5000

## 📱 Mobile App Setup

### Prerequisites
- React Native CLI
- Android Studio / Xcode
- Node.js 18+

### Installation
```bash
cd FRONTEND/mobile_app/react_native

# Install dependencies
npm install

# iOS setup
cd ios && pod install && cd ..

# Run on Android
npm run android

# Run on iOS
npm run ios
```

## 🔧 Development

### Backend Development
```bash
cd BACKEND

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start development server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development
```bash
cd FRONTEND/gradio_app

# Install dependencies
pip install -r requirements.txt

# Start development server
python app.py
```

### ML Model Training
```bash
cd ML/training

# Train YOLOv8 model
python yolo/train_yolo.py

# Train yield prediction model
python yield/train_xgboost.py

# Train disease classification model
python disease/train_cnn.py
```

## 🧪 Testing

### Run Tests
```bash
# Unit tests
make test-unit

# Integration tests
make test-integration

# End-to-end tests
make test-e2e

# All tests with coverage
make test
```

### Load Testing
```bash
# Start load testing
make load-test

# Or manually
locust -f TESTS/load/locustfile.py --host=http://localhost:8000
```

## 🚀 Production Deployment

### AWS Deployment
```bash
# Initialize Terraform
cd INFRASTRUCTURE/terraform
terraform init

# Plan deployment
terraform plan

# Deploy infrastructure
terraform apply

# Deploy application
make deploy-k8s
```

### Manual Deployment
```bash
# Build Docker images
make build

# Deploy to Kubernetes
kubectl apply -f INFRASTRUCTURE/kubernetes/

# Check deployment status
kubectl get pods
kubectl get services
```

## 📊 Monitoring

### Access Monitoring Stack
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)
- **Sentry**: Configured for error tracking

### Key Metrics
- API response times
- Model inference performance
- Database query performance
- WebSocket connection counts
- User activity metrics

## 🔐 Security

### Security Features
- JWT authentication with refresh tokens
- Rate limiting (100 req/min default)
- Input validation and sanitization
- File upload scanning
- CSRF protection
- SQL injection prevention
- XSS protection

### Security Scanning
```bash
# Run security scans
make security

# Manual scans
bandit -r BACKEND/
safety check
```

## 📚 API Documentation

### Authentication
All API endpoints require authentication except:
- `/api/v1/auth/register`
- `/api/v1/auth/login`
- `/health`

### Key Endpoints
- `POST /api/v1/predictions/yield` - Yield prediction
- `POST /api/v1/predictions/analyze-plant` - Plant analysis
- `POST /api/v1/harvests/` - Create harvest
- `GET /api/v1/harvests/` - List harvests
- `WS /api/v1/ws/streams/{channel}` - WebSocket connection

### WebSocket Channels
- `scans` - Plant analysis updates
- `harvests` - Harvest management updates
- `sensors` - IoT sensor data
- `payments` - Payment status updates
- `alerts` - System alerts

## 🌍 Multilingual Support

### Supported Languages
- English (en)
- Hindi (hi)
- Odia (or)
- Kannada (kn)
- Tamil (ta)
- Telugu (te)
- Bengali (bn)
- Marathi (mr)

### Language Features
- Real-time translation
- Voice commands in local languages
- UI element translation
- PDF reports in preferred language
- SMS alerts in local language

## 🤖 AI/ML Models

### Model Versions
- **YOLOv8**: v3.0 (Plant detection)
- **XGBoost**: v2.0 (Yield prediction)
- **CNN**: v1.0 (Disease classification)
- **Harvest ETA**: v1.0 (Harvest date prediction)

### Model Performance
- **YOLOv8**: mAP50 > 0.85
- **XGBoost**: R² > 0.80
- **CNN**: Accuracy > 0.90

## 📈 Analytics

### Key Metrics
- User engagement
- Model performance
- Yield prediction accuracy
- Harvest timing accuracy
- Revenue metrics
- User retention

### Reports
- Daily/weekly/monthly summaries
- Crop performance analysis
- Weather impact analysis
- Financial reports

## 🆘 Troubleshooting

### Common Issues

#### Database Connection Issues
```bash
# Check database status
docker-compose ps postgres

# View database logs
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up -d postgres
```

#### Redis Connection Issues
```bash
# Check Redis status
docker-compose ps redis

# Test Redis connection
redis-cli ping
```

#### ML Model Loading Issues
```bash
# Check model files
ls -la ML/models/

# Retrain models
cd ML/training
python yolo/train_yolo.py
python yield/train_xgboost.py
```

### Logs
```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Run tests and linting
5. Submit a pull request

### Code Standards
- Follow PEP 8 for Python
- Use Black for formatting
- Write comprehensive tests
- Document all functions
- Use type hints

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

### Documentation
- [API Documentation](DOCS/API.md)
- [Architecture Overview](DOCS/ARCHITECTURE.md)
- [User Guide](DOCS/USER_GUIDE.md)
- [Deployment Guide](DOCS/DEPLOYMENT.md)

### Contact
- **Email**: support@cropwizards.com
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions

## 🎯 Roadmap

### Upcoming Features
- [ ] Advanced IoT integration
- [ ] Blockchain-based supply chain tracking
- [ ] Satellite imagery integration
- [ ] Advanced weather modeling
- [ ] Mobile app offline sync
- [ ] Multi-tenant architecture

### Performance Goals
- [ ] < 100ms API response times
- [ ] 99.9% uptime SLA
- [ ] Support for 10,000+ concurrent users
- [ ] < 1s model inference times