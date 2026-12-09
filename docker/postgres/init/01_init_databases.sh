#!/bin/bash
set -euo pipefail

# 기본 DB(vector_study) 외 챕터별 전용 데이터베이스 생성
STUDY_DBS=(
  "vector_study"
  "ch05_arxiv"
  "ch07_science_rag"
  "ch08_chat_rag"
)

for db in "${STUDY_DBS[@]}"; do
  if [ "$db" != "${POSTGRES_DB}" ]; then
    echo "[init] Creating database: ${db}"
    psql -v ON_ERROR_STOP=1 --username "${POSTGRES_USER}" --dbname "${POSTGRES_DB}" <<-EOSQL
      SELECT 'CREATE DATABASE ${db}'
      WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${db}')\gexec
EOSQL
  fi

  echo "[init] Enabling extensions (vector, pg_trgm, btree_gin) in database: ${db}"
  psql -v ON_ERROR_STOP=1 --username "${POSTGRES_USER}" --dbname "${db}" <<-EOSQL
    CREATE EXTENSION IF NOT EXISTS vector;
    CREATE EXTENSION IF NOT EXISTS pg_trgm;
    CREATE EXTENSION IF NOT EXISTS btree_gin;
EOSQL
done

echo "[init] All study databases and extensions are ready."
