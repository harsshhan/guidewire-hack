# GigShield 🛡️

> AI-powered parametric income insurance for gig delivery partners in India.

## Architecture

```
gigshield/
├── flutter_app/       # Flutter mobile app (Android-first)
├── backend/           # FastAPI main service (port 8000)
├── ml_service/        # FastAPI ML microservice (port 8001)
├── docker-compose.yml # PostgreSQL, Redis, Backend, ML
└── .env               # Environment variables
```

## Quick Start

### 1. Start Infrastructure (Docker)
```bash
docker-compose up -d postgres redis
```

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
# Run migrations
alembic upgrade head
# Seed demo data
python seed.py
# Start server
uvicorn app.main:app --reload --port 8000
```

### 3. ML Service
```bash
cd ml_service
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### 4. Flutter App
```bash
cd flutter_app
flutter pub get
flutter run
```

## API Documentation
- Backend: http://localhost:8000/docs
- ML Service: http://localhost:8001/docs

## Demo Credentials
Use any seeded phone number:
- `+919876543210` (Raju, Delhi)
- `+919876543211` (Priya, Mumbai)  
- `+919876543212` (Karthik, Chennai)

## Tech Stack
| Layer | Technology |
|-------|-----------|
| Mobile | Flutter 3.x + Riverpod + GoRouter |
| Backend | FastAPI + SQLAlchemy + APScheduler |
| ML | XGBoost + scikit-learn + FastAPI |
| Database | PostgreSQL 15 |
| Cache | Redis 7 |
| Payments | Razorpay (test mode) |
