# Sensor Dashboard (Flask + React)

This project implements the course assignment: a role-based dashboard for sensor data with CRUD, charts, and an optional measurements ingestion endpoint.

## Stack
- Backend: Flask, SQLAlchemy, PostgreSQL (Docker)
- Frontend: React (Create React App), Bootstrap, Chart.js

## Prerequisites
- Python 3.10+
- Node.js 18+
- Docker Desktop

## Setup
1. Start PostgreSQL:
   ```
   cd sensor-dashboard
   docker compose up -d
   ```

2. Backend:
   ```
   cd backend
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   flask --app run.py seed
   flask --app run.py run
   ```

3. Frontend:
   ```
   cd frontend
   npm install
   npm start
   ```

App URL: http://localhost:3000

## Default Users
- Admin: `admin` / `admin123`
- User: `user` / `user123`

## Ingest Endpoint (Bonus)
- URL: `POST /api/ingest`
- Header: `X-API-Key: dev-ingest-key`
- Body:
  ```json
  {
    "sensor_id": 1,
    "category": "temperature",
    "value": 23.5,
    "recorded_at": "2026-05-01T12:00:00"
  }
  ```
