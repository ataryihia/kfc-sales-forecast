#!/bin/sh
set -eu

create_database() {
  database_name="$1"
  exists="$(psql -U "$POSTGRES_USER" -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = '$database_name'")"
  if [ "$exists" != "1" ]; then
    psql -U "$POSTGRES_USER" -d postgres -c "CREATE DATABASE $database_name"
  fi
}

create_database "kfc_forecast"
create_database "catalog_db"
create_database "sales_db"
create_database "forecast_db"
