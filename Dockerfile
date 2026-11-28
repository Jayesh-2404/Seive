FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SIEVE_CACHE_DIR=/data

COPY pyproject.toml README.md ./
COPY sieve ./sieve
RUN pip install --no-cache-dir .

RUN mkdir -p /data
EXPOSE 43117
# The daemon binds 0.0.0.0 inside the container. Publish it only on loopback:
#   docker run -p 127.0.0.1:43117:43117 sieve
CMD ["sieve", "serve", "--host", "0.0.0.0", "--port", "43117"]
