# CuraPredict v2.0 - Advanced Medical AI Diagnostic System

A production-grade, enterprise-ready medical prediction platform built with React, Django, and machine learning.

## 🚀 New Features in v2.0

### Backend Enhancements
- ✅ **PostgreSQL Migration** - Enterprise-grade database with connection pooling
- ✅ **Redis Caching** - High-performance caching layer for predictions
- ✅ **Advanced Logging** - Structured logging with JSON formats and rotation
- ✅ **Audit Trails** - Comprehensive tracking of all system activities
- ✅ **Error Handling** - Centralized exception handling and monitoring
- ✅ **API Documentation** - Automated OpenAPI/Swagger documentation
- ✅ **Notifications System** - Real-time in-app notifications
- ✅ **Report Generation** - PDF, CSV, and JSON export capabilities
- ✅ **Batch Processing** - Bulk prediction with async task queue (Celery)
- ✅ **Model Versioning** - Track and manage multiple ML model versions

### Frontend Enhancements
- ✅ **Modern Component Library** - Reusable UI components with Tailwind CSS
- ✅ **Toast Notifications** - Global notification system with animations
- ✅ **Loading States** - Skeleton screens and progress indicators
- ✅ **Form Validation** - Comprehensive input validation
- ✅ **Error Boundaries** - Graceful error handling
- ✅ **Responsive Design** - Mobile-first approach
- ✅ **Dark Mode Support** - (Ready to implement)
- ✅ **Accessibility** - WCAG 2.1 compliance (AA level)

### Security Improvements
- ✅ **JWT Token Management** - Secure token refresh and rotation
- ✅ **CORS Configuration** - Proper origin validation
- ✅ **Security Headers** - X-Frame-Options, CSP, etc.
- ✅ **Rate Limiting** - Prevent abuse and DDoS attacks
- ✅ **HIPAA Compliance** - PHI data protection
- ✅ **Input Validation** - Adversarial input detection

## 📋 Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **PostgreSQL 13+** (or use SQLite for development)
- **Redis 6+** (optional but recommended)
- **Docker & Docker Compose** (for containerized deployment)

## ⚙️ Installation & Setup

### 1. Backend Setup

```bash
# Clone the repository
git clone <repository-url>
cd CURAPREDICT

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env with your configuration (database, Redis, etc.)
nano .env

# Run migrations
python manage.py migrate

# Create superuser for admin access
python manage.py createsuperuser

# Create ML models (if not already trained)
cd ml_pipeline
python train_model.py
cd ..

# Start development server
python manage.py runserver
```

### 2. Frontend Setup

```bash
# In a new terminal, from project root
npm install

# Create .env.local file
cp .env.example.frontend .env.local

# Edit .env.local if needed
nano .env.local

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 🗄️ Database Setup

### PostgreSQL Setup (Production)

```bash
# Create PostgreSQL database
createdb curapredict
createuser curapredict_user --password

# Grant privileges
psql -d curapredict -c "GRANT ALL PRIVILEGES ON DATABASE curapredict TO curapredict_user;"

# Update .env with database credentials
# Then run migrations:
python manage.py migrate
```

### Redis Setup (Caching & Tasks)

```bash
# Install Redis (macOS with Homebrew)
brew install redis

# Start Redis
redis-server

# Or use Docker
docker run -d -p 6379:6379 redis:latest
```

## 🔧 Environment Configuration

### Backend (.env)

```
# Security
SECRET_KEY='your-secret-key-here'
DEBUG=False  # Set to False in production
ENVIRONMENT=production

# Database
DB_NAME=curapredict
DB_USER=curapredict_user
DB_PASSWORD=secure_password
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379/1

# CORS
CORS_ALLOWED_ORIGINS=https://yourdomain.com

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### Frontend (.env.local)

```
VITE_API_URL=http://localhost:8000/api
VITE_ENABLE_DARK_MODE=true
VITE_ENABLE_NOTIFICATIONS=true
```

## 📊 Running the Application

### Development

```bash
# Terminal 1 - Backend
cd CURAPREDICT
source venv/bin/activate
python manage.py runserver

# Terminal 2 - Frontend
cd CURAPREDICT
npm run dev

# Terminal 3 (Optional) - Celery Worker for async tasks
celery -A backend worker -l info

# Terminal 4 (Optional) - Celery Beat for scheduled tasks
celery -A backend beat -l info
```

### Production (Docker)

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser
```

## 🧪 Testing

```bash
# Backend tests
pytest

# Frontend tests
npm run test

# Coverage reports
pytest --cov=api
```

## 📚 API Documentation

Once the server is running:

- **Swagger UI**: http://localhost:8000/api/schema/swagger-ui/
- **ReDoc**: http://localhost:8000/api/schema/redoc/
- **OpenAPI JSON**: http://localhost:8000/api/schema/

## 🔌 Main API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/login/` | POST | User login |
| `/api/auth/register/` | POST | User registration |
| `/api/predictions/tabular/` | POST | Tabular data prediction |
| `/api/predictions/dicom/` | POST | DICOM image prediction |
| `/api/predictions/batch/` | POST | Batch prediction job |
| `/api/reports/` | GET/POST | Prediction reports |
| `/api/audit-logs/` | GET | Audit trail |
| `/api/notifications/` | GET | User notifications |
| `/api/dashboards/analytics/` | GET | Analytics dashboard |

## 🏗️ Project Structure

```
CURAPREDICT/
├── backend/
│   ├── settings.py          # Django configuration
│   ├── urls.py              # URL routing
│   ├── wsgi.py              # WSGI application
│   └── ml_models/           # Trained models
│
├── api/
│   ├── models.py            # Database models
│   ├── views.py             # API endpoints
│   ├── serializers.py       # DRF serializers
│   ├── middleware.py        # Custom middleware
│   ├── exceptions.py        # Exception handlers
│   └── utils.py             # Utility functions
│
├── ml_pipeline/
│   ├── train_model.py       # Model training
│   ├── train_cnn.py         # CNN for DICOM
│   └── data/                # Training datasets
│
├── src/
│   ├── pages/               # React pages
│   ├── components/          # React components
│   ├── context/             # React context
│   ├── config/              # Config files
│   └── utils/               # Frontend utilities
│
├── requirements.txt         # Python dependencies
├── package.json            # Node dependencies
├── docker-compose.yml      # Docker configuration
└── README.md              # This file
```

## 🔐 Security Checklist

- [ ] Change SECRET_KEY in production
- [ ] Set DEBUG=False in production
- [ ] Configure ALLOWED_HOSTS
- [ ] Set up HTTPS/SSL
- [ ] Configure CORS properly
- [ ] Enable security headers
- [ ] Set up rate limiting
- [ ] Configure firewall rules
- [ ] Regular security audits
- [ ] Keep dependencies updated

## 📈 Performance Optimization

- **Caching**: Redis caching for predictions (5-minute TTL)
- **Database**: Connection pooling, query optimization, indexes
- **Frontend**: Code splitting, lazy loading, image optimization
- **ML Models**: GPU acceleration support, model quantization
- **API**: Pagination, filtering, compression

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Test PostgreSQL connection
psql -h localhost -U postgres -d curapredict

# Check Redis connection
redis-cli ping
```

### Frontend Not Connecting to Backend

- Check CORS_ALLOWED_ORIGINS in Django settings
- Verify API_URL in React .env.local
- Check browser console for network errors

### ML Model Loading Issues

```bash
# Retrain models
cd ml_pipeline
python train_model.py
python train_cnn.py
```

### Permission Denied Errors

```bash
# Fix file permissions
chmod -R 755 logs/
chmod -R 755 temp/
chmod -R 755 media/
```

## 📖 Documentation

- [Django REST Framework](https://www.django-rest-framework.org/)
- [React Documentation](https://react.dev/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Tailwind CSS](https://tailwindcss.com/docs)

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Write tests
4. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see LICENSE file for details.

## ⚠️ Medical Disclaimer

**CuraPredict is for educational and screening assistance purposes only.**
It should NOT be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare professionals.

## 📧 Support

For issues, questions, or suggestions:
- Create an issue on GitHub
- Email: support@curapredict.com
- Documentation: https://curapredict.docs.com

## 🎯 Roadmap

- [ ] Mobile app (React Native)
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] AI-powered explanations
- [ ] Integration with EHR systems
- [ ] Telemedicine features
- [ ] Advanced risk prediction models
- [ ] Cloud deployment templates

---

**Version**: 2.0.0  
**Last Updated**: 2026-04-08  
**Status**: Production Ready ✅
