FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
COPY local_deps/ /app/local_deps/

RUN pip install --no-cache-dir --no-index --find-links=/app/local_deps -r requirements.txt

COPY main.py .
COPY utils.py .
COPY local_model/ /app/local_model/

ENTRYPOINT ["python", "main.py"]
