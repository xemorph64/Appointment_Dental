# Dental Clinic Appointment System

A full-stack appointment management system for dental clinics, replacing walk-in queues with organized online scheduling while giving receptionists complete control.

## Architecture

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + React Router + TanStack Query |
| Backend | Django 6 + Django REST Framework |
| Auth | JWT (SimpleJWT) |
| Database | PostgreSQL (SQLite for dev) |
| Task Queue | Celery + Redis |
| Notifications | Email (console in dev) |

## Key Features

- **Guest Booking** — Patients can book without registering (phone-based identity)
- **Receptionist Dashboard** — Full appointment control: add, check-in, cancel, no-show, complete
- **Smart Scheduling** — Computed availability slots with buffer time, holidays, and overrides
- **Race Condition Safe** — Redis soft-hold + database constraints prevent double-booking
- **Waitlist** — Automatic notification when cancelled slots become available
- **Role-Based Access** — Patient, Receptionist, Dentist, Admin roles
- **Admin Panel** — Manage dentists, appointment types, schedules, holidays, clinic settings

## Quick Start (Development)

### Prerequisites
- Python 3.11+
- Node.js 18+
- Redis (optional, for Celery tasks)

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Run migrations & seed data
python manage.py migrate
python manage.py seed_data

# Start server
python manage.py runserver
```

Backend runs at http://localhost:8000

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm start
```

Frontend runs at http://localhost:3000

### Docker (Full Stack)

```bash
docker-compose up --build
```

This starts PostgreSQL, Redis, Django, Celery, and React.

## Demo Accounts

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Receptionist | receptionist | recep123 |
| Dentist | dr.smith | dentist123 |
| Dentist | dr.patel | dentist123 |
| Dentist | dr.lee | dentist123 |

## API Endpoints

### Auth
- `POST /api/auth/register/` — Register patient account
- `POST /api/auth/token/` — Login (get JWT)
- `POST /api/auth/token/refresh/` — Refresh JWT
- `GET /api/auth/profile/` — Get user profile

### Patients
- `GET /api/patients/` — List patients (staff only)
- `POST /api/patients/` — Create patient
- `GET /api/patients/search/?q=` — Search patients
- `GET /api/patients/me/` — Get patient profile

### Scheduling
- `GET /api/scheduling/dentists/` — List dentists
- `GET /api/scheduling/availability/` — Get available time slots
- `GET /api/scheduling/available-dates/` — Get dates with availability

### Appointments
- `POST /api/appointments/book/guest/` — Guest booking (no auth required)
- `POST /api/appointments/book/receptionist/` — Receptionist booking
- `GET /api/appointments/` — List appointments
- `POST /api/appointments/{id}/cancel/` — Cancel appointment
- `POST /api/appointments/{id}/check-in/` — Check in patient
- `POST /api/appointments/{id}/complete/` — Complete appointment
- `POST /api/appointments/{id}/no-show/` — Mark no-show
- `GET /api/appointments/today/` — Today's appointments

### Clinic Config
- `GET /api/clinic/settings/` — Clinic settings
- `GET /api/clinic/appointment-types/` — Appointment types
- `GET /api/clinic/holidays/` — Holidays

## Project Structure

```
dental-clinic/
├── backend/
│   ├── config/          # Django settings, URLs, Celery
│   ├── accounts/        # User model, auth, permissions
│   ├── patients/        # Patient profiles (guest support)
│   ├── scheduling/      # Dentists, schedules, availability engine
│   ├── appointments/    # Bookings, cancellations, waitlist
│   ├── clinic_config/   # Settings, appointment types, holidays
│   └── notifications/   # Celery tasks, notification logs
├── frontend/
│   ├── src/
│   │   ├── api/         # Axios client + API functions
│   │   ├── components/  # Navbar, ProtectedRoute
│   │   ├── contexts/    # AuthContext
│   │   ├── pages/       # Landing, Login, Book, Dashboard, Admin
│   │   └── utils/       # Formatters
│   └── public/
└── docker-compose.yml
```

## Stress Test Scenarios Considered

1. **Double-booking prevention** — Atomic transactions + unique constraints
2. **Concurrent slot access** — Redis soft-hold during booking flow
3. **Holiday/override conflicts** — Override takes precedence over recurring schedule
4. **No-show tracking** — Automatic patient reliability scoring
5. **Waitlist fairness** — FIFO processing with time preference matching
6. **Cancellation cascading** — Triggers waitlist notification
7. **Timezone consistency** — Server-side time handling
8. **Buffer time enforcement** — Between consecutive appointments
