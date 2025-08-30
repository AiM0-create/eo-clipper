FROM osgeo/gdal:alpine-small-latest

# FastAPI app server
RUN pip3 install --no-cache-dir fastapi uvicorn

ENV PYTHONUNBUFFERED=1     UVICORN_HOST=0.0.0.0     UVICORN_PORT=8080     GDAL_HTTP_MULTIRANGE=YES     VSI_CACHE=TRUE     VSI_CACHE_SIZE=268435456

WORKDIR /srv
COPY app.py /srv/app.py

EXPOSE 8080
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
