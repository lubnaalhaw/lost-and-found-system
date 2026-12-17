# Base image: small official Python image
FROM python:3.12-slim

# Working folder inside the container
WORKDIR /app

# Copy the backend code into the image
COPY . .

# Database file location (a volume is mounted on /data in compose.yaml)
ENV DB_PATH=/data/lostfound.db
RUN mkdir -p /data

# The API listens on this port
EXPOSE 8000

# Command executed when the container starts
CMD ["python", "server.py"]
