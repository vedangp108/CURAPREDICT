# 🚀 Quick Start Guide - CuraPredict v2.0

## ⚡ 5-Minute Quick Start (Development)

### **1. Backend Setup**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Redis (in separate terminal/window)
redis-server

# Run migrations (first time)
python manage.py migrate

# Create superuser (first time)
python manage.py createsuperuser

# Train ML models (first time)
cd ml_pipeline && python train_model.py && cd ..

# Start backend
python manage.py runserver
```

**Backend runs at:** http://localhost:8000

### **2. Frontend Setup** (in separate terminal)
```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

**Frontend runs at:** http://localhost:5173

---

## 📊 What's New

### **Backend Enhancements**
- ✅ PostgreSQL with connection pooling
- ✅ Redis caching layer
- ✅ Advanced logging (JSON format)
- ✅ Audit trail system
- ✅ Report generation (PDF, CSV)
- ✅ Batch prediction processing
- ✅ ML model versioning
- ✅ In-app notifications
- ✅ Celery async tasks

### **Frontend Improvements**
- ✅ Toast notification system
- ✅ Modern UI components
- ✅ Loading states & skeletons
- ✅ Form validation
- ✅ Alert system
- ✅ Better error handling
- ✅ Responsive design

### **New Models**
- User (extended)
- Patient (enhanced)
- PredictionLog (advanced)
- PredictionReport
- AuditLog
- Notification
- MLModel
- BatchPredictionJob

---

## 🔗 Key URLs

| Purpose | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000/api |
| Admin Panel | http://localhost:8000/admin |
| API Documentation | http://localhost:8000/api/schema/swagger-ui/ |
| ReDoc | http://localhost:8000/api/schema/redoc/ |

---

## 📁 Important Files

| File | Purpose |
|------|---------|
| `backend/settings.py` | Django configuration (updated) |
| `requirements.txt` | Python dependencies (updated) |
| `package.json` | JS dependencies (updated) |
| `docker-compose.yml` | Docker services |
| `UPGRADE_GUIDE.md` | Complete upgrade documentation |
| `UPGRADE_SUMMARY.md` | Detailed summary of changes |
| `api/models.py` | Database models (expanded) |
| `api/serializers.py` | DRF serializers (new) |
| `api/middleware.py` | Custom middleware (new) |
| `api/utils.py` | Utility functions (new) |
| `src/components/ui/` | New UI components |
| `src/context/ToastContext.jsx` | Toast system (new) |

---

## 🐳 Docker Deployment

```bash
# Build services
docker-compose build

# Start all services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Stop services
docker-compose down
```

**Access via Docker:**
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Database: localhost:5432
- Redis: localhost:6379

---

## 🔐 Security Notes

- Change `SECRET_KEY` in `.env` for production
- Set `DEBUG=False` in production
- Configure `ALLOWED_HOSTS` properly
- Set up HTTPS/SSL
- Use strong database passwords
- Keep dependencies updated

---

## 📖 Documentation

1. **UPGRADE_GUIDE.md** - Complete setup & deployment
2. **UPGRADE_SUMMARY.md** - Detailed changes summary
3. **README.md** - Original project overview
4. **Docstrings** - In all Python files

---

## 🆘 Common Issues

### **PostgreSQL Connection Error**
```bash
# Test connection
psql -h localhost -U postgres -d curapredict
```

### **Redis Connection Error**
```bash
# Test Redis
redis-cli ping
```

### **Django Migration Error**
```bash
# Reset migrations (development only!)
python manage.py migrate api zero
python manage.py migrate
```

### **Port Already in Use**
- Backend: `python manage.py runserver 8001`
- Frontend: `npm run dev -- --port 5174`

---

## 📞 Next Steps

1. ✅ **Read** `UPGRADE_GUIDE.md` for complete documentation
2. ✅ **Configure** `.env` files with your settings
3. ✅ **Setup** PostgreSQL & Redis
4. ✅ **Run** migrations and create superuser
5. ✅ **Start** development servers
6. ✅ **Test** the application
7. ✅ **Deploy** to production (see UPGRADE_GUIDE.md)

---

## 🎯 What You Can Do Now

- 📊 Use toast notifications in your app
- 📄 Generate PDF/CSV reports
- 🔍 Track all system activities with audit logs
- 🚀 Scale with Redis caching
- 🔄 Process predictions asynchronously
- 📈 Manage multiple ML models
- 🌐 Deploy with Docker
- ♿ Build accessible UIs
- 🔐 Enterprise-grade security

---

**Everything is ready for production! Check UPGRADE_GUIDE.md for detailed instructions.**

Version: 2.0.0 | Status: Production Ready ✅
