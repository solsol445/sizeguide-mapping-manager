FROM python:3.13-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY code/requirements.txt /app/code/requirements.txt
RUN pip install --no-cache-dir -r /app/code/requirements.txt

COPY code /app/code
COPY 04_ck /app/04_ck
COPY deploy/entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh \
    && mkdir -p /app/xlsx/in /app/xlsx/out/html /app/log

WORKDIR /app/code

ENV PORT=2520
ENV PYTHONUNBUFFERED=1
ENV FLASK_ENV=production

EXPOSE 2520

CMD ["/app/entrypoint.sh"]
