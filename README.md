
# Backend - GuiaMaterna
1. Clonar proyecto
2. Clonar el archivo ```.env.template``` y renombrarlo a ```.env```
3. Cambiar las variables de entorno
4. Levantar la base de datos
```
docker-compose up -d
```
5. Crear un entorno virtual
```
python -m venv venv
.\venv\Scripts\activate
```
6. Instalar dependencias
```
pip install -r requirements.txt
```
7. Levantar el servidor
```
uvicorn app.main:app --reload
```
8. Revisar Documentación
```
localhost:8000/docs
```

# Comandos adicionales 

1. Ver estado
```
docker compose ps
```
2. Ver logs
```
docker compose logs
```
3. Parar y borrar datos
```
docker compose down -v
```
4. Para inicializar el esquema en una máquina nueva:
```
alembic upgrade head
```
