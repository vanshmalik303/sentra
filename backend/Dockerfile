FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# Attach a volume here, or every new version of Sentra starts without the old reports.
RUN mkdir /data
ENV SENTRA_DATABASE=/data/sentra.db

# An empty host means IPv4 and IPv6. Railway's private network can use either one.
CMD ["uvicorn", "api:app", "--host", "", "--port", "8000"]
