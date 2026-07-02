FROM python:3.11-slim
WORKDIR /app
COPY engine/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY db.py /app/db.py
COPY engine/ .
RUN mkdir -p /data
CMD ["python", "engine.py"]
