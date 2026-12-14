FROM python:3.12-slim-bookworm
WORKDIR /app
COPY requirements.txt ./
COPY deploy/free.txt deploy/free.txt
RUN pip install --no-cache-dir -r deploy/free.txt && useradd --create-home advisor
COPY accounts.py app.py config.py ./
COPY data data
COPY services services
COPY templates templates
COPY static static
ENV SESSION_COOKIE_SECURE=true FLASK_DEBUG=false
USER advisor
CMD ["sh","-c","exec gunicorn -b 0.0.0.0:${PORT:-8000} --workers 1 --threads 3 --timeout 120 app:app"]
