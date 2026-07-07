FROM python:3.11-slim
WORKDIR /worker
COPY worker/requirements.txt /worker/requirements.txt
RUN pip install --no-cache-dir -r /worker/requirements.txt
COPY . /worker
CMD ["python", "-c", "print('worker container ready')"]
