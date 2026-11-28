FROM python:3.13-slim
WORKDIR /usr/src/app
RUN pip install --no-cache-dir psycopg2-binary==2.9.10
COPY app.py .
CMD ["python3", "app.py"]
