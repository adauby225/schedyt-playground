# Utilise une image Python officielle légère
FROM python:3.11-slim

# Définit le répertoire de travail dans le conteneur
WORKDIR /app

# Installe les dépendances système nécessaires
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copie le fichier requirements.txt
COPY requirements.txt .

# Installe les dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# Copie le code source
COPY . .

# Variables d'environnement par défaut (optionnelles - seront surchargées par le .env)
ENV PYTHONPATH=/app

# Note: Les variables RabbitMQ seront chargées depuis le fichier .env
# Vous pouvez définir des valeurs par défaut si nécessaire :
# ENV RABBITMQ_HOST=localhost
# ENV RABBITMQ_PORT=5672

# Expose le port si nécessaire (optionnel pour un consumer)
# EXPOSE 8000

# Crée un utilisateur non-root pour la sécurité
RUN useradd --create-home --shell /bin/bash app
USER app

# Commande par défaut
#CMD ["python", "-m", "app.receiver_message"]
CMD ["gunicorn", "--bind", "0.0.0.0:3001", "--worker-class", "eventlet", "-w", "1", "app.main:app"]