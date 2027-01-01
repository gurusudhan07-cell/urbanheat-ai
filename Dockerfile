FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
ENV HTTPS=1
CMD python -m uvicorn main:app --app-dir backend --host 0.0.0.0 --port ${PORT:-8000}
