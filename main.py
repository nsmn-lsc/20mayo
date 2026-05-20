from fastapi import FastAPI, Depends, Request, Response, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
# Switching to plain bcrypt library directly to bypass the bug in passlib
import bcrypt
import os

from database import SessionLocal, User, Message, Photo, engine, Base

app = FastAPI()

# Make sure directories exist
os.makedirs("templates", exist_ok=True)
os.makedirs("static/uploads", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_password_hash(password: str) -> str:
    # Encode password to bytes
    password_bytes = password.encode('utf-8')
    # Generate salt and hash
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    try:
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except ValueError:
        return False

# Seed database with initial user if empty
def init_db():
    db = SessionLocal()
    if not db.query(User).first():
        hashed_pw = get_password_hash("admin123") # Default password
        default_user = User(username="admin", hashed_password=hashed_pw)
        db.add(default_user)
        
        # Add sample messages
        messages = [
            Message(
                title="Mi Psicóloga Favorita",
                content="Estoy muy orgulloso de la profesional en la que te has convertido. Todo tu esfuerzo y dedicación dan frutos todos los días. ¡Feliz día del psicólogo!"
            ),
            Message(
                title="Para esos días difíciles",
                content="Recuerda que siempre estaremos aquí para ti. Nunca olvides lo valiosa e increíble que eres."
            ),
            Message(
                title="Un pequeño recordatorio",
                content="Admiro tu capacidad y el valor que tienes para estar donde estas. Se que seras luz para mucha gente, asi como lo eres para mí. ¡Te amo, siempre!"
            ),
            Message(
                title="Amaaaaaaa",
                content="De parte de mi, osea Chalino y del jomi Rober, feliz dia del pisicologo ama, gana mas dinero por favor"
            )
        ]
        
        db.add_all(messages)
        db.commit()
    db.close()

# Run initialization
init_db()

def get_current_user_from_cookie(request: Request, db: Session = Depends(get_db)):
    session_token = request.cookies.get("session")
    if not session_token:
        return None
    
    # For simplicity in this single-instance app, we are just storing the username in the cookie
    # In a real app, use JWT or a proper session store
    user = db.query(User).filter(User.username == session_token).first()
    return user

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)

@app.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    # En FastAPI recientes, la firma de TemplateResponse es (request, name, context)
    return templates.TemplateResponse(request=request, name="login.html")

@app.post("/login", response_class=HTMLResponse)
async def login_post(
    request: Request,
    response: Response,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, str(user.hashed_password)):
        return templates.TemplateResponse(
            request=request,
            name="login.html", 
            context={"error": "Usuario o contraseña incorrectos"}
        )
    
    # Create session cookie
    redirect = RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)
    redirect.set_cookie(key="session", value=str(user.username), httponly=True)
    return redirect

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    response.delete_cookie("session")
    return response

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_from_cookie(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    
    messages = db.query(Message).all()
    
    # Sync photos from directory to DB (simple seeding mechanism)
    # This allows you to just drop images in static/uploads and they will appear
    upload_dir = "static/uploads"
    if os.path.exists(upload_dir):
        files = os.listdir(upload_dir)
        db_photos = [p.filename for p in db.query(Photo).all()]
        
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')) and file not in db_photos:
                new_photo = Photo(filename=file)
                db.add(new_photo)
        db.commit()
        
    photos = db.query(Photo).all()
    
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html", 
        context={"messages": messages, "photos": photos}
    )
