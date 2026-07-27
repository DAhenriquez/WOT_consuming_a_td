FROM python:3.11

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY sensor_core.py exposed_thing.py ./

# 8080: Servidor HTTP para los datos (Properties, Actions, Events)
# 9090: Servidor del Catálogo (Thing Description)
EXPOSE 8080 9090

CMD ["python", "exposed_thing.py"]