FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# XGBoost requires the GNU OpenMP runtime.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install the existing pinned Python dependencies.
COPY backend/requirements.txt ./requirements.txt

RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir -r requirements.txt

# Copy the Flask application.
COPY backend/app.py ./app.py

# Copy the existing trained model bundle.
COPY backend/models/model_bundle.joblib ./models/model_bundle.joblib

EXPOSE 5000

# Flask must listen on all interfaces inside the container.
CMD ["flask", "--app", "app", "run", "--host=0.0.0.0", "--port=5000"]
