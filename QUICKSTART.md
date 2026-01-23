# Quick Start Guide

Get the Library Management System up and running in minutes!

## Prerequisites

- Python 3.11+ installed
- Node.js 18+ installed
- PostgreSQL installed (or use SQLite for quick testing)

## Quick Setup

### Step 1: Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
# Copy this content to backend/.env:
# SECRET_KEY=django-insecure-dev-key-change-in-production
# DEBUG=True
# ALLOWED_HOSTS=localhost,127.0.0.1
# DB_NAME=library_db
# DB_USER=postgres
# DB_PASSWORD=postgres
# DB_HOST=localhost
# DB_PORT=5432
# CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Run migrations
python manage.py migrate

# Create superuser (follow prompts)
python manage.py createsuperuser

# Start backend server
python manage.py runserver
```

Backend will run on: **http://localhost:8000**

### Step 2: Frontend Setup

Open a **new terminal** window:

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Create .env file
# Create frontend/.env with:
# VITE_API_URL=http://localhost:8000/api

# Start development server
npm run dev
```

Frontend will run on: **http://localhost:3000** (or port shown in terminal)

## First Steps

1. **Access the Application**
   - Open browser: http://localhost:3000
   - You'll see the beautiful login page

2. **Create an Account**
   - Click "Sign up" link
   - Fill in the registration form
   - You'll be automatically logged in

3. **Add Books (Admin/Librarian)**
   - Login with admin account
   - Go to "Admin" dashboard
   - Click "Manage Books" tab
   - Fill the form and click "Create Book"

4. **Issue a Book (Member)**
   - Login as member
   - Browse books in the catalog
   - Click "Issue Book" on any available book
   - Check "My Books" to see your issued books

5. **Return a Book**
   - Go to "My Books"
   - Click "Return" button on any issued book

## Using SQLite (Quick Testing)

If you don't have PostgreSQL, you can use SQLite for quick testing:

1. Edit `backend/library_project/settings.py`
2. Replace the DATABASES section with:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

3. Remove DB_* environment variables from .env
4. Run migrations: `python manage.py migrate`

## Common Issues

**Backend won't start:**
- Check if port 8000 is available
- Ensure virtual environment is activated
- Verify all dependencies are installed

**Frontend can't connect to backend:**
- Ensure backend is running on port 8000
- Check `VITE_API_URL` in `frontend/.env`
- Verify CORS settings in backend

**Database errors:**
- Ensure PostgreSQL is running
- Check database credentials in `.env`
- Try running migrations again: `python manage.py migrate`

**Module not found:**
- Activate virtual environment: `source venv/bin/activate` (Mac/Linux) or `venv\Scripts\activate` (Windows)
- Reinstall: `pip install -r requirements.txt` or `npm install`

## Next Steps

- Read [README.md](README.md) for detailed documentation
- Check [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment
- Explore the API at http://localhost:8000/api/
- Customize the UI in `frontend/src/components/`
- Access admin panel at http://localhost:8000/admin/

## Tips

- Keep both terminals open (backend and frontend)
- Backend must be running before frontend can work
- Use browser DevTools to see API calls
- Check terminal for error messages
