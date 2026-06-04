# Sensor Dashboard

Πίνακας ελέγχου για παρακολούθηση και διαχείριση δεδομένων αισθητήρων. Υλοποιήθηκε στα πλαίσια της εργασίας του μαθήματος **Ανάπτυξη Εφαρμογών Ιστού & Βάσεων Δεδομένων** (Εαρινό Εξάμηνο 2026, Πανεπιστήμιο Ιωαννίνων).

## Χαρακτηριστικά

- **Έλεγχος πρόσβασης βάσει ρόλων** — διαχειριστές (admin) και απλοί χρήστες (user)
- **Dashboard** με στατιστικές κάρτες, γραφήματα κατανομής και 7ήμερης τάσης
- **Διαχείριση αισθητήρων** — πλήρες CRUD, σύνδεση με κατηγορίες μέτρησης
- **Διαχείριση χρηστών** — δημιουργία, επεξεργασία, διαγραφή λογαριασμών
- **Σελίδα αισθητήρα** — χρονοσειρά μετρήσεων με επιλογή ανάλυσης (ώρα / ημέρα / μήνα)
- **API ingest endpoint** — αυτόματη εισαγωγή μετρήσεων από εξωτερικές πηγές (bonus)

## Στοίβα Τεχνολογιών

| Επίπεδο | Τεχνολογία |
|---|---|
| Frontend | React 19, React Router 7, Bootstrap 5, Chart.js 4 |
| Backend | Python 3.10+, Flask 3, Flask-SQLAlchemy, Flask-Login |
| Database | PostgreSQL 16 |
| Υποδομή | Docker Compose |

## Προαπαιτούμενα

- [Python 3.10+](https://www.python.org/)
- [Node.js 18+](https://nodejs.org/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)

## Εγκατάσταση και Εκτέλεση

### 1 — Βάση Δεδομένων

```bash
cd sensor-dashboard
docker compose up -d
```

Εκκινεί PostgreSQL 16 στο port `5432` (database: `sensordb`, user: `app`, password: `app`).

### 2 — Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env      # Windows
cp .env.example .env        # Linux / macOS

flask --app run.py seed     # αρχικοποίηση ΒΔ με seed data
flask --app run.py run      # εκκίνηση server → http://localhost:5000
```

### 3 — Frontend

```bash
cd frontend
npm install
npm start                   # http://localhost:3000
```

## Προεπιλεγμένοι Λογαριασμοί

| Ρόλος | Username | Κωδικός |
|---|---|---|
| Διαχειριστής | `admin` | `admin123` |
| Απλός Χρήστης | `user` | `user123` |

## Μεταβλητές Περιβάλλοντος (backend/.env)

| Μεταβλητή | Προεπιλογή | Περιγραφή |
|---|---|---|
| `SECRET_KEY` | `dev-secret` | Flask session key |
| `DATABASE_URL` | `postgresql+psycopg://app:app@localhost:5432/sensordb` | Σύνδεση ΒΔ |
| `CORS_ORIGINS` | `http://localhost:3000` | Επιτρεπόμενα origins |
| `INGEST_API_KEY` | `dev-ingest-key` | Κλειδί για το ingest endpoint |

## API Endpoints

### Αυθεντικοποίηση
| Μέθοδος | URL | Περιγραφή |
|---|---|---|
| POST | `/api/auth/login` | Σύνδεση |
| POST | `/api/auth/logout` | Αποσύνδεση |
| GET | `/api/auth/me` | Τρέχων χρήστης |

### Αισθητήρες
| Μέθοδος | URL | Πρόσβαση |
|---|---|---|
| GET | `/api/sensors` | Όλοι |
| POST | `/api/sensors` | Admin |
| PUT | `/api/sensors/:id` | Admin |
| DELETE | `/api/sensors/:id` | Admin |
| GET | `/api/sensors/:id/measurements?granularity=day&category=temperature` | Όλοι |

### Dashboard
| Μέθοδος | URL | Πρόσβαση |
|---|---|---|
| GET | `/api/dashboard/summary` | Όλοι |
| GET | `/api/dashboard/charts` | Όλοι |
| GET | `/api/dashboard/active-users` | Admin |

### Χρήστες
| Μέθοδος | URL | Πρόσβαση |
|---|---|---|
| GET | `/api/users` | Admin |
| POST | `/api/users` | Admin |
| PUT | `/api/users/:id` | Admin |
| DELETE | `/api/users/:id` | Admin |

### Ingest (Bonus)
| Μέθοδος | URL | Αυθεντικοποίηση |
|---|---|---|
| POST | `/api/ingest` | `X-API-Key` header |

**Παράδειγμα ingest:**
```bash
curl -X POST http://localhost:5000/api/ingest \
  -H "X-API-Key: dev-ingest-key" \
  -H "Content-Type: application/json" \
  -d '{"sensor_id": 1, "category": "temperature", "value": 23.5, "recorded_at": "2026-05-01T12:00:00"}'
```

## Δομή Project

```
sensor-dashboard/
├── docker-compose.yml
├── backend/
│   ├── run.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── __init__.py        # Flask factory, before_request hooks
│       ├── models.py          # User, Sensor, MeasurementCategory, Measurement
│       ├── utils.py           # admin_required decorator
│       └── routes/
│           ├── auth.py
│           ├── sensors.py
│           ├── users.py
│           ├── dashboard.py
│           ├── measurements.py
│           ├── categories.py
│           └── ingest.py
└── frontend/
    └── src/
        ├── App.js
        ├── context/AuthContext.js
        ├── components/
        │   ├── ProtectedRoute.js
        │   ├── AdminRoute.js
        │   └── ...
        └── pages/
            ├── LoginPage.js
            ├── Dashboard.js
            ├── SensorDetails.js
            ├── AdminSensors.js
            └── AdminUsers.js
```

## Schema Βάσης Δεδομένων

```
users                    measurement_categories
─────────────────        ──────────────────────
id (PK)                  id (PK)
username                 name  (temperature | humidity)
password_hash            unit
full_name
email                    sensor_categories (junction)
role                     ───────────────────────────
is_active                sensor_id (FK → sensors)
last_seen_at             category_id (FK → measurement_categories)

sensors                  measurements
───────────────          ────────────────────
id (PK)                  id (PK)
name                     sensor_id (FK → sensors)
description              category_id (FK → measurement_categories)
is_active                value
created_at               recorded_at
updated_at               created_at
```
