FROM python:3.10

# Installer dépendances système pour Chromium + Selenium
RUN apt-get update && apt-get install -y \
    wget \
    unzip \
    curl \
    libnss3 \
    libxi6 \
    libxss1 \
    libasound2 \
    fonts-liberation \
    libatk-bridge2.0-0 \
    libgtk-3-0 \
    libgbm1 \
    libglib2.0-0 \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# Dossier travail
WORKDIR /app

# Copier le projet
COPY . .

# Installer dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# Lancer le scraper
CMD ["python", "extract/scraper.py"]