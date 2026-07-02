FROM python:3.11-slim
WORKDIR /app
COPY parser/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY db.py /app/db.py
COPY parser/ .
RUN mkdir -p /data /logs
CMD ["python", "parser.py"]
