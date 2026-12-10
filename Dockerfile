FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY models ./models
COPY train_model.py .
COPY sensor_generator.py .
RUN mkdir -p /app/data
EXPOSE 5000
CMD ["python", "app/server.py"]
