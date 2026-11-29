FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=America/Fortaleza

WORKDIR /app

# Instala ffmpeg (processamento de videos de Stories) e tzdata
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg tzdata \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime \
    && echo $TZ > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/data/avatars /app/uploads

EXPOSE 8000

# 1 worker obrigatorio para o APScheduler nao duplicar agendamentos
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
