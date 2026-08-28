FROM python:3.11-slim
WORKDIR /app
COPY . /app
CMD ["python3", "modules/a18_adapters/a18_enterprise_node.py"]
