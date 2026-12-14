FROM node:22-bookworm-slim AS node
FROM python:3.12-slim-bookworm
COPY --from=node /usr/local/ /usr/local/
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends curl libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt gunicorn edge-tts==7.4.2 \
    && python -m venv instance/translate \
    && instance/translate/bin/pip install --no-cache-dir ctranslate2==4.9.3 sentencepiece==0.2.3 \
    && npm install --prefix instance/advisor --ignore-scripts --no-audit --no-fund node-llama-cpp@3.22.4
COPY deploy/models.py deploy/models.py
RUN python deploy/models.py && useradd --create-home advisor && mkdir /data && chown advisor /data
COPY accounts.py app.py config.py ./
COPY data data
COPY services services
COPY templates templates
COPY static static
ENV ACCOUNTS_DATABASE=/data/accounts.sqlite3 SESSION_COOKIE_SECURE=true FLASK_DEBUG=false
USER advisor
CMD ["sh","-c","exec gunicorn -b 0.0.0.0:${PORT:-8000} --workers 1 --threads 4 --timeout 180 app:app"]
