FROM python:3.9-alpine

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir Flask PyJWT

COPY main.py .

EXPOSE 8082

CMD ["python", "main.py"]
