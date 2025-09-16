# Use official Python slim image
FROM python:3.11-slim

# Set workdir
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    netcat-openbsd ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements (cache friendly)
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . /app

# Make entrypoint executable
RUN chmod +x /app/app/entrypoint.sh

ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1

EXPOSE 5000

CMD ["/app/app/entrypoint.sh"]