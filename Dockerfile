FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY wyoming_saver/ ./wyoming_saver/

RUN pip install --no-cache-dir .

ENV PYTHONUNBUFFERED=1

EXPOSE 10601

VOLUME /data/recordings

CMD ["python", "-m", "wyoming_saver", "--uri", "tcp://0.0.0.0:10601", "--output-dir", "/data/recordings"]
