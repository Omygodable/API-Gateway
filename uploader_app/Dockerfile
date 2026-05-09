FROM python:3.9-alpine

WORKDIR /app

RUN apk add --no-cache --virtual .build-deps gcc musl-dev python3-dev jpeg-dev zlib-dev libjpeg \
    && apk add --no-cache jpeg zlib libjpeg

COPY requirements.txt .
RUN pip install --no-cache-dir Flask minio Pillow

COPY main.py .

CMD ["python", "main.py"]
