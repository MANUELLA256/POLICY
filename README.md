# ConfirmBank Policy and Procedures Tracking System

A comprehensive Django-based compliance monitoring system for managing policies, attestations, and obligations.

## 🏦 Overview

This application automates compliance monitoring across three main modules:
- **Policy Management**: Automated scheduling, tracking, and notifications
- **Attestation Module**: Staff reminders, confirmations, and certificate generation
- **Obligation Module**: Compliance obligation tracking and reporting

## 🛠️ Technology Stack

### Backend
- **Language**: Python 3.12
- **Framework**: Django 5.0.7
- **Database**: SQLite3 (db.sqlite3)
- **Additional Libraries**:
  - asgiref (ASGI support)
  - sqlparse (SQL parsing)
  - Celery (task scheduling)
  - python-dateutil (date utilities)

### Frontend
- **Languages**: HTML5, CSS3, Vanilla JavaScript
- **CSS Framework**: Bootstrap 5.3.2
- **Icons**: Font Awesome 6.4.0 + Bootstrap Icons
- **Template Engine**: Django Template Language (DTL)
- **Architecture**: Server-side rendered (traditional Django app)

## 📁 Project Structure

```
confirmbank/
├── manage.py                   # Django management script
├── requirements.txt            # Python dependencies
├── db.sqlite3                  # SQLite database
├── confirmbank/                # Main project settings
│   ├── settings.py            # Django configuration
│   ├── urls.py                # URL routing
│   └── wsgi.py                # WSGI configuration
├── policies/                   # Policy Management app
│   ├── models.py              # Policy data models
│   ├── views.py               # Policy views
│   ├── urls.py                # Policy URLs
│   └── admin.py               # Admin interface
├── attestations/               # Attestation Module app
│   ├── models.py              # Attestation models
│   ├── views.py               # Attestation views
│   ├── urls.py                # Attestation URLs
│   └── admin.py               # Admin interface
├── obligations/                # Obligation Module app
│   ├── models.py              # Obligation models
│   ├── views.py               # Obligation views
│   ├── urls.py                # Obligation URLs
│   └── admin.py               # Admin interface
└── templates/                  # HTML templates
    ├── base.html              # Base template
    ├── dashboard.html         # Dashboard
    ├── policies.html          # Policy management
    ├── attestations.html      # Attestations
    ├── obligations.html       # Obligations
    └── settings.html          # Settings
```

## 🚀 Installation & Setup

### Prerequisites
- Python 3.12 or higher
- pip (Python package manager)

### Step 1: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Database Setup

```bash
# Create database migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

### Step 4: Create Admin User

```bash
python manage.py createsuperuser
```

Follow the prompts to create your admin account.

### Step 5: Run Development Server

```bash
python manage.py runserver
```

The application will be available at: **http://127.0.0.1:8000/**

## 📊 Admin Panel

Access the Django admin panel at: **http://127.0.0.1:8000/admin/**

Use your superuser credentials to:
- Add policies with division, policy number, dates, and expiry tracking
- Manage staff members and attestations
- Track compliance obligations
- View audit logs

## ✨ Key Features

### Policy Management
- **Divisions**: 14 divisions (Centralized Bank Office, Commercial Banking, Credit, HR, etc.)
- **Policy Tracking**: Unique policy numbers, creation/approval/expiry dates
- **Auto-Calculations**:
  - Time to expiry (months and days)
  - Expiry status (Normal, Warning, Critical, Expired)
  - Color-coded alerts
- **Acknowledgment Tracking**: Track staff acknowledgments

### Attestation Module
- Staff management
- Attestation reminders
- Confirmation tracking
- Certificate generation

### Obligation Module
- Compliance obligation tracking
- Deadline monitoring
- Report generation

### Dashboard
- Overview of all modules
- Statistics and metrics
- Recent activity
- Upcoming deadlines

## 🎨 Design Features

- **Blue Sidebar Navigation**: ConfirmBank branding with gradient blue sidebar
- **Bootstrap 5.3.2**: Responsive, modern design
- **Font Awesome Icons**: Professional icon set
- **Server-Side Rendering**: Traditional Django templates (no SPA)

## 🔧 Configuration

### Database
SQLite3 is configured by default in `confirmbank/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### Static Files
Static files are served from the `static/` directory.

### Time Zone
Default: UTC. Change in `settings.py` if needed.

## 📝 Development

### Adding New Features

1. Create models in respective app's `models.py`
2. Create/update views in `views.py`
3. Add URL patterns in `urls.py`
4. Create/update templates in `templates/`
5. Run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

### Running Celery (for scheduled tasks)

```bash
# Start Celery worker
celery -A confirmbank worker --loglevel=info

# Start Celery beat (scheduler)
celery -A confirmbank beat --loglevel=info
```

## 🔒 Security Notes

- Change `SECRET_KEY` in production
- Set `DEBUG = False` in production
- Configure `ALLOWED_HOSTS` for production
- Use environment variables for sensitive data
- Not intended for collecting PII or highly sensitive data

## 📄 License

Internal ConfirmBank application.

## 👥 Support

For questions or issues, contact the development team.

---

**ConfirmBank** - Policy and Procedure Tracking System
