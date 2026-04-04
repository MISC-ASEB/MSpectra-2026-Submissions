FROM python:3.10-slim

RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Download weights at build time so first request is not slow
RUN python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]