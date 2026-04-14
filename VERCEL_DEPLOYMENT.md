# CURAPREDICT - Vercel Deployment Guide

## ✅ What's Been Fixed

1. **Removed `django-db-connection-pool==1.3.0`** - This package doesn't exist on PyPI and was blocking your build
2. **Created `vercel.json`** - Configuration file for Vercel builds
3. **Updated `.env.example`** - Complete environment variables template

---

## 🚀 Step-by-Step Deployment to Vercel

### Step 1: Prerequisites
- Push your fixed code to GitHub:
```bash
git add requirements.txt .env.example vercel.json
git commit -m "fix: remove invalid django-db-connection-pool package and add vercel config"
git push origin main
```

### Step 2: Set Up Environment Variables in Vercel

Go to **Vercel Dashboard** → Your Project → **Settings** → **Environment Variables**

Add these variables:

| Variable | Value | Notes |
|----------|-------|-------|
| `DEBUG` | `False` | Must be False in production |
| `ENVIRONMENT` | `production` | Set environment type |
| `SECRET_KEY` | Generate a strong key | Use `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` |
| `ALLOWED_HOSTS` | `yourapp.vercel.app,yourdomain.com` | Add your Vercel domain |
| `CORS_ALLOWED_ORIGINS` | `https://yourapp.vercel.app` | Frontend URL |
| `VITE_API_URL` | `https://yourbackend-api.com/api` | Backend API URL |
| `DATABASE_URL` | Your PostgreSQL URL | See Step 3 |
| `REDIS_URL` | Your Redis URL | See Step 4 |

### Step 3: Set Up PostgreSQL Database

**Recommended: Use Vercel Postgres**
1. In Vercel Dashboard → **Storage** → **Create** → **Postgres**
2. Copy the `POSTGRES_PRISMA_URL` to your `DATABASE_URL` env var

**Alternative: External PostgreSQL**
- Use Heroku Postgres, AWS RDS, or Railway
- Format: `postgresql://user:password@host:5432/dbname`

### Step 4: Set Up Redis Cache

**Recommended: Use Upstash Redis (Free tier available)**
1. Go to [Upstash.com](https://upstash.com) and create account
2. Create a Redis database
3. Copy the connection URL to `REDIS_URL`

### Step 5: Deploy

1. Connect your GitHub repo to Vercel
2. Select branch `main`
3. Vercel will automatically detect and deploy
4. Check build logs for any issues

---

## ⚠️ Important Considerations

### For Your ML Models & Dependencies

**Vercel has limitations:**
- 50MB max for uncompressed dependencies
- Your current setup has heavy packages: `torch`, `tensorflow`, `scikit-learn`, etc.

**Solutions:**

**Option A: Frontend-only on Vercel (Recommended)**
```
Vercel (Frontend only) → Separate Backend Server (with ML models)
```

**Option B: Use Vercel Functions with Serverless Backend**
- Deploy Python backend as Vercel Functions (limited to 50MB)
- Move large ML models to separate storage (AWS S3, etc.)

**Option C: Deploy Backend Elsewhere**
- Keep frontend on Vercel
- Deploy Django backend to: Railway, Render, Heroku, or AWS

---

## 🔧 Common Issues & Fixes

### Issue: Build fails with "No solution found when resolving dependencies"
**Fix:** Remove/replace problematic packages. We already removed `django-db-connection-pool`.

### Issue: Build timeout after 60 seconds
**Fix:** This might happen with large dependencies. Consider:
- Splitting frontend/backend deployments
- Using lightweight alternatives for heavy packages
- Pre-compiling dependencies

### Issue: Database connection fails
**Fix:** Ensure `DATABASE_URL` is correctly set in env vars and accessible from Vercel

---

## 📋 Minimal Environment Variables (Bare Minimum)

```
DEBUG=False
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=yourapp.vercel.app
CORS_ALLOWED_ORIGINS=https://yourapp.vercel.app
VITE_API_URL=https://yourapp.vercel.app/api
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
```

---

## 📚 Next Steps

1. **Generate a strong SECRET_KEY:**
   ```bash
   python manage.py shell
   >>> from django.core.management.utils import get_random_secret_key
   >>> print(get_random_secret_key())
   ```

2. **Test locally with production settings:**
   ```bash
   DEBUG=False python manage.py runserver
   ```

3. **Set up error tracking** (optional but recommended):
   - Create account at [sentry.io](https://sentry.io)
   - Add `SENTRY_DSN` to env vars

4. **Monitor** your Vercel deployment in dashboard

---

## 🎯 Architecture Recommendation

For your ML-heavy application, consider this architecture:

```
Frontend (React + Vite) → Vercel
                ↓
        API Gateway
                ↓
Backend (Django) → Railway/Render
        ↓         ↓
    ML Models   Database
    (PyTorch)   (PostgreSQL)
```

This separates concerns and avoids Vercel's limitations.

---

**Need help?** Check your Vercel deployment logs at: `Vercel Dashboard → Your Project → Deployments`
