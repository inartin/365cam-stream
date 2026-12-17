FROM python:3.12-slim

WORKDIR /app

COPY *.py requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

CMD ["python", "stream.py"]
