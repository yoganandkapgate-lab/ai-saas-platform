FROM python:3.11-slim

WORKDIR /app

COPY services/bot-factory/requirements.txt services/bot-factory/requirements.txt
RUN pip install --no-cache-dir -r services/bot-factory/requirements.txt

COPY services/bot-factory/ services/bot-factory/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]