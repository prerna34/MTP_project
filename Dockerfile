FROM python:3.11-slim

WORKDIR /app

# Install only the minimal system packages needed by pillow & reportlab
RUN apt-get update && apt-get install -y \
    build-essential \
    libfreetype6-dev \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
COPY . .

# Force pip to use binary wheels (no source builds)
ENV PIP_ONLY_BINARY=:all:

RUN pip install --upgrade pip setuptools wheel
RUN pip install --only-binary=:all: -r requirements.txt

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
