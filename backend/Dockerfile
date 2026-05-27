FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
  PYTHONUNBUFFERED=1

WORKDIR /app

# System deps for pyodbc + Microsoft ODBC driver
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
    gcc g++ build-essential \
    curl gnupg2 ca-certificates \
    unixodbc unixodbc-dev \
  && curl https://packages.microsoft.com/config/debian/12/prod.list > /etc/apt/sources.list.d/mssql-release.list \
  && apt-get update \
  && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql17 \
  && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

EXPOSE 8000

# Note: project does not include Django migrations.
# SQL schema should be prepared in the target MSSQL database.
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

