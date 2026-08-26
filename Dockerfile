FROM python:3.11-slim

WORKDIR /app

COPY wheelhouse ./wheelhouse
COPY analytics-sandbox-service/requirements.txt ./requirements.txt
RUN pip install --no-index --find-links=/app/wheelhouse --no-cache-dir -r requirements.txt

COPY analytics-sandbox-service/ ./
RUN useradd --system --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app

EXPOSE 8100

USER appuser
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8100"]
