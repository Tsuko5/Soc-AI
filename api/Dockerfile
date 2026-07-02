FROM python:3.11-slim
WORKDIR /app
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY db.py /app/db.py
COPY scripts/seed_demo.py /app/seed_demo.py
COPY api/ .
RUN mkdir -p /data
CMD ["uvicorn", "main_api:app", "--host", "0.0.0.0", "--port", "8000"]
