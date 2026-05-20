# Project Specification: Private Celebration Web App (Día del Psicólogo)

## Objective
Create a simple, secure, single-instance web application to celebrate the "Día del Psicólogo". The app will feature a login screen, and once authenticated, a dashboard displaying a photo gallery and private letters/messages.

## Tech Stack
- **Language/Framework:** Python 3.10+ with FastAPI
- **Database:** SQLite (via SQLAlchemy)
- **Frontend:** Jinja2 templates styled with Tailwind CSS (CDN)
- **Authentication:** Simple Cookie-based or JWT session authentication (1 hardcoded user/password is acceptable for simplicity, or a single row in the DB).

## Color Palette (Tailwind Configuration)
- Background: `#FDFBF7` (Warm cream)
- Primary/Buttons: `#A3B19B` (Sage/Mint green)
- Accent/Highlights: `#E09F8D` (Terracotta/Dusty pink)
- Text: `#2C302E` (Charcoal)

## Required Project Structure
Generate the following files with complete, functional code:

1. `main.py` - FastAPI application, routing, and dependency injection for auth.
2. `database.py` - SQLAlchemy setup and models (`User`, `Message`, `Photo`).
3. `templates/login.html` - Clean login card centered on the screen.
4. `templates/dashboard.html` - The main content grid showing a romantic/professional layout, messages, and a responsive photo gallery.
5. `requirements.txt` - Minimal dependencies (`fastapi`, `uvicorn`, `sqlalchemy`, `jinja2`, `python-multipart`, `pyjwt`, `passlib`).

## Specific Technical Rules
- **No Complex Assets:** Use Tailwind CSS via CDN link in the base template.
- **Image Handling:** Photos can be served from a local `/static/uploads` folder. Provide a simple way to seed or read files from this directory.
- **Security:** Protect the `/dashboard` route. If an unauthenticated user visits it, redirect them to `/login`.
- **Responsive Design:** The dashboard grid must look beautiful on both mobile devices and desktop monitors.


## Deployment Configuration
6. `Dockerfile` - Generate a multi-stage or minimal Dockerfile using `python:3.11-slim`.
   - Expose port 8000. (or any configurable free port)
   - Define a volume at `/app/data` to keep the SQLite `database.db` persistent.
   - Ensure it runs safely under a non-root user if possible, or standard clean execution with Uvicorn.
7. `docker-compose.yml` - A simple compose file mapping port 8000 and mounting the persistent volume for the SQLite database and the `/static/uploads` folder.