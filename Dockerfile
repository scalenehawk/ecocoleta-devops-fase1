FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements-container.txt .
RUN pip install --no-cache-dir -r requirements-container.txt \
    && groupadd --system app \
    && useradd --system --gid app app

COPY --chown=app:app src ./src
COPY --chown=app:app scripts/init_local_table.py ./scripts/init_local_table.py
USER app
EXPOSE 8080
CMD ["python", "-m", "src.http_server"]
