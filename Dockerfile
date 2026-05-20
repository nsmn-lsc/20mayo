FROM python:3.11-slim

# Evitar que Python escriba archivos .pyc en el disco
ENV PYTHONDONTWRITEBYTECODE=1
# Evitar que Python haga buffer de stdout y stderr
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Crear usuario no-root para mayor seguridad
RUN addgroup --system --gid 1001 fastapi \
    && adduser --system --uid 1001 --gid 1001 fastapi

# Copiar e instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copiar el código de la aplicación
COPY . /app/

# Crear las carpetas de datos y asegurar los permisos correctos
RUN mkdir -p /app/data /app/static/uploads \
    && chown -R fastapi:fastapi /app

USER fastapi

EXPOSE 8000

# Usar variable de entorno para la base de datos (se leerá en database.py o main.py)
ENV DATABASE_URL="sqlite:////app/data/app.db"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
