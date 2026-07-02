FROM python:3.11-slim
WORKDIR /app
COPY llm_agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY db.py /app/db.py
COPY llm_agent/ .
RUN mkdir -p /data
CMD ["python", "agent.py"]
