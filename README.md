# AI-Based Early Warning and Landslide Risk Monitoring System

A comprehensive full-stack system for monitoring landslide risks using IoT sensors, machine learning, and real-time alerts.

## 🎯 Features

- **Real-time Sensor Data Collection**: Accept data from multiple ESP32 nodes with various sensors
- **Machine Learning Risk Prediction**: Random Forest model for landslide risk classification
- **Interactive Web Dashboard**: Real-time map, charts, and risk assessment
- **Alert System**: Email and SMS notifications when risk is high
- **Data Persistence**: MongoDB for reliable time-series storage
- **Scalable Architecture**: FastAPI backend, React frontend, decoupled services

## 🏗️ Project Structure

```
landslide-monitoring/
├── backend/              # FastAPI backend
├── ml/                   # ML training and models
├── frontend/             # React dashboard
├── scripts/              # Data simulator
├── docker-compose.yml    # Local MongoDB setup
└── README.md
```

## 🚀 Quick Start (3 Steps)

### 1. Start MongoDB
```bash
docker-compose up -d
```

### 2. Setup & Run Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

### 3. Setup & Run Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

**Dashboard opens at:** http://localhost:5173

## 📡 API Documentation

Once backend is running, visit: http://localhost:8000/docs

## 🤖 Train ML Model

```bash
cd ml
python train_baseline.py
```

## 🧪 Run Simulator

```bash
cd scripts
python simulate_nodes.py
```

## 💻 Tech Stack

- **Backend**: FastAPI, Motor (async MongoDB), Python 3.11+
- **ML**: scikit-learn, XGBoost, joblib
- **Frontend**: React 18, Vite, Leaflet, Chart.js
- **Database**: MongoDB
- **Alerts**: SMTP (email), Twilio (SMS)

## 🔧 Configuration

Edit `.env` files in `backend/` and `frontend/` to customize:
- MongoDB URL
- API keys
- Email/SMS settings
- Risk thresholds

## 📚 Full Documentation

See detailed docs in each subdirectory.

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check MongoDB is running
docker ps

# Try MongoDB connection
mongosh
```

### Frontend shows "Cannot GET /"
```bash
# Make sure you're in frontend directory
cd frontend
npm run dev
```

### API calls failing
```bash
# Check backend is running
curl http://localhost:8000/health

# Verify VITE_API_URL in frontend/.env
```

## 📝 License

MIT License - Open source and free to use
