# Deployment Guide

This guide provides step-by-step instructions for deploying the Library Management System to production.

## Backend Deployment on Render

### Prerequisites
- GitHub account
- Render account (sign up at https://render.com)

### Steps

1. **Push code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Create PostgreSQL Database on Render**
   - Go to Render Dashboard
   - Click "New +" → "PostgreSQL"
   - Name: `library-db`
   - Database: `library_db`
   - User: `library_user`
   - Plan: Free
   - Click "Create Database"
   - Note down the connection details

3. **Create Web Service on Render**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name**: `library-backend`
     - **Environment**: `Python 3`
     - **Region**: Choose closest to you
     - **Branch**: `main`
     - **Root Directory**: `backend`
     - **Build Command**: 
       ```bash
       pip install -r requirements-prod.txt && python manage.py collectstatic --noinput
       ```
     - **Start Command**:
       ```bash
       gunicorn library_project.wsgi:application
       ```
     - **Instance Type**: Free

4. **Add Environment Variables**
   - In the Render dashboard, go to your service → Environment
   - Add the following variables:
     ```
     SECRET_KEY=<generate-a-secure-secret-key>
     DEBUG=False
     ALLOWED_HOSTS=library-backend.onrender.com
     DB_NAME=library_db
     DB_USER=<from-database-connection>
     DB_PASSWORD=<from-database-connection>
     DB_HOST=<from-database-connection>
     DB_PORT=5432
     CORS_ALLOWED_ORIGINS=https://your-library-app.netlify.app
     ```
   - Generate SECRET_KEY:
     ```python
     python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
     ```

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment to complete
   - Note your backend URL (e.g., `https://library-backend.onrender.com`)

6. **Run Migrations**
   - In Render dashboard, go to your service → Shell
   - Run:
     ```bash
     python manage.py migrate
     python manage.py createsuperuser
     ```

## Frontend Deployment on Netlify

### Prerequisites
- GitHub account
- Netlify account (sign up at https://netlify.com)

### Steps

1. **Build Configuration**
   - The `netlify.toml` file is already configured
   - Base directory: `frontend`
   - Build command: `npm run build`
   - Publish directory: `frontend/dist`

2. **Deploy via Netlify Dashboard**
   - Go to Netlify Dashboard
   - Click "Add new site" → "Import an existing project"
   - Connect to GitHub and select your repository
   - Configure build settings:
     - **Base directory**: `frontend`
     - **Build command**: `npm run build`
     - **Publish directory**: `frontend/dist`
   - Click "Deploy site"

3. **Add Environment Variables**
   - Go to Site settings → Environment variables
   - Add:
     ```
     VITE_API_URL=https://library-backend.onrender.com/api
     ```
   - Replace with your actual backend URL

4. **Redeploy**
   - After adding environment variables, trigger a new deployment
   - Go to Deploys → Trigger deploy → Deploy site

5. **Update CORS Settings**
   - Go back to Render dashboard
   - Update `CORS_ALLOWED_ORIGINS` with your Netlify URL:
     ```
     CORS_ALLOWED_ORIGINS=https://your-app-name.netlify.app
     ```
   - Redeploy the backend service

## Alternative Deployment Platforms

### Railway
1. Connect GitHub repository
2. Add PostgreSQL service
3. Set environment variables
4. Deploy

### Fly.io
1. Install flyctl: `curl -L https://fly.io/install.sh | sh`
2. Login: `fly auth login`
3. Launch: `fly launch`
4. Deploy: `fly deploy`

### Heroku
1. Create Heroku app
2. Add PostgreSQL addon
3. Set environment variables
4. Deploy: `git push heroku main`

## Post-Deployment Checklist

- [ ] Backend is accessible
- [ ] Database migrations are run
- [ ] Superuser is created
- [ ] Frontend is accessible
- [ ] CORS is configured correctly
- [ ] Environment variables are set
- [ ] Static files are served correctly
- [ ] API endpoints are working
- [ ] Authentication is working
- [ ] Test issue/return functionality

## Troubleshooting

### Backend Issues

**Database Connection Error**
- Check database credentials in environment variables
- Ensure database is running
- Check network connectivity

**Static Files Not Loading**
- Run `python manage.py collectstatic`
- Check STATIC_ROOT and STATIC_URL settings
- Verify WhiteNoise is configured

**CORS Errors**
- Verify CORS_ALLOWED_ORIGINS includes frontend URL
- Check middleware order (CorsMiddleware should be early)

### Frontend Issues

**API Connection Error**
- Verify VITE_API_URL is set correctly
- Check CORS configuration on backend
- Verify backend URL is accessible

**Build Failures**
- Check Node.js version (should be 18+)
- Clear node_modules and reinstall
- Check for TypeScript/ESLint errors

## Monitoring

### Render
- View logs in Render dashboard
- Set up alerts for service failures
- Monitor database usage

### Netlify
- View build logs
- Monitor site analytics
- Set up form notifications (if using Netlify Forms)

## Security Considerations

1. **Never commit `.env` files**
2. **Use strong SECRET_KEY in production**
3. **Set DEBUG=False in production**
4. **Use HTTPS only**
5. **Regularly update dependencies**
6. **Implement rate limiting**
7. **Use environment-specific CORS settings**
8. **Enable database backups**

## Scaling

### Backend
- Upgrade Render plan for more resources
- Use Redis for caching
- Implement database connection pooling
- Add load balancing for multiple instances

### Frontend
- Use CDN for static assets
- Implement caching strategies
- Optimize bundle size
- Use lazy loading for routes
