

# Flask-приложение. CSV подключается через Docker Compose.

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install \
    --no-cache-dir \
    --timeout 120 \
    --retries 5 \
    -r requirements.txt

COPY app.py config.py myplot.py check_setup.py ./
COPY templates/ ./templates/
COPY static/ ./static/

EXPOSE 5000

CMD ["python", "app.py"]
