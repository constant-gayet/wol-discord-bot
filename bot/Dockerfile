# Utilise une image Python légère compatible ARM
FROM python:3.11-slim

# Variables d’environnement
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Crée un dossier de travail
WORKDIR /app

# Copie les dépendances et installe
COPY requirements.txt .
RUN apt-get update && apt-get install -y \
    iputils-ping \
    openssh-client \
    && pip install --no-cache-dir -r requirements.txt \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Copie le code du bot
COPY . .

# Commande de démarrage
CMD ["python", "main.py"]
