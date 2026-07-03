# Points at the Flask reference app by default.
# For Django, change the COPY/CMD lines to your project instead, keeping
# the same port (8000) and log volume mount (/var/log/app).

FROM python:3.12-slim

WORKDIR /srv

COPY flask_app/ /srv/

RUN pip install --no-cache-dir flask gunicorn

RUN mkdir -p /var/log/app

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:app"]
