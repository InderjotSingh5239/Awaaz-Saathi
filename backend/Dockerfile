FROM python:3.10-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir fastapi uvicorn[standard] pydantic pytest httpx && \
    pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

COPY . .

# Train the lightweight GRU model during image build so inference is ready out-of-the-box
RUN python training/train_intent_model.py

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
