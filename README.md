# 벡터 데이터베이스 학습 프로젝트

**도서**: *벡터 데이터베이스: SQLite, PostgreSQL로 직접 만드는 시맨틱 검색과 RAG* (Nitin Borwankar 저 / 한빛미디어, 2026)

## 1. 분권된 도서 (`books/`)

원본 PDF(`벡터 데이터베이스.pdf`, 총 368p)는 그대로 유지하고, 주제별 3권으로 무손실 분권했습니다.

| 권 | 파일명 | 포함 장 | 페이지 수 |
|---|---|---|---|
| 1권 | `books/01_벡터데이터베이스_기초_임베딩_FAISS_ch01-03.pdf` | 표지·목차 + 1~3장 (기초, 임베딩, FAISS) | 137p |
| 2권 | `books/02_벡터데이터베이스_시맨틱검색_SQLite_pgvector_ch04-05.pdf` | 4~5장 (SQLite3, PostgreSQL pgvector arXiv 검색) | 100p |
| 3권 | `books/03_벡터데이터베이스_RAG_대화검색_VQL_ch06-09.pdf` | 6~9장 + 찾아보기 (RAG, 과학논문 RAG, 대화검색, VQL) | 131p |

## 2. 디렉터리 구조

```text
vector_db/
├── books/                         # 분권된 PDF 3권 (.gitignore 대상)
├── chapters/                      # 챕터별 개인 학습/실습 코드
│   ├── ch01_intro/
│   ├── ch02_embeddings/
│   ├── ch03_faiss/
│   ├── ch04_sqlite_search/
│   ├── ch05_pgvector_arxiv/
│   ├── ch06_sqlite_rag/
│   ├── ch07_pgvector_science_rag/
│   ├── ch08_chat_rag_fastapi/
│   └── ch09_vql/
├── docker/
│   └── postgres/init/
│       └── 01_init_databases.sh   # 챕터별 DB 및 확장 자동 초기화
├── reference/                     # 공식 예제 코드 클론 (.gitignore 대상)
│   ├── VectorDatabaseBook-KO/     # 한국어판 공식 저장소
│   └── VectorDatabaseBook/        # 원서 공식 저장소
├── scripts/
│   └── verify_env.py              # 전체 환경 통합 검증 스크립트
├── docker-compose.yml             # PostgreSQL(pgvector PG16) + Ollama
├── pyproject.toml                 # uv 기반 Python 3.12 패키지 (PyTorch CPU)
├── Makefile                       # 주요 명령어 단축키
├── .env.example                   # 환경 변수 템플릿
└── .env                           # 로컬 환경 변수 (.gitignore 대상)
```

## 3. Docker 인프라 구성

- **PostgreSQL 16 + pgvector** (`vectordb_postgres`, 포트 `5432`)
  - 자동 생성 DB: `vector_study`(기본), `ch05_arxiv`, `ch07_science_rag`, `ch08_chat_rag`
  - 모든 DB에 `vector`, `pg_trgm`, `btree_gin` 확장 사전 활성화
- **Ollama** (`vectordb_ollama`, 포트 `11434`)
  - CPU 환경에 맞춘 사전 다운로드 모델:
    - 대화/RAG 생성 모델: `qwen2.5:3b`
    - 임베딩 모델: `nomic-embed-text`

## 4. 자주 쓰는 명령어 (`Makefile`)

```bash
# 컨테이너 시작 / 상태 확인 / 중지
make up
make ps
make down

# PostgreSQL psql 접속 (기본: vector_study, 다른 DB 지정 가능)
make psql
make psql DB=ch05_arxiv

# Python 의존성 동기화 및 환경 검증
make sync
make verify

# JupyterLab 실행
make lab

# Ollama 모델 추가 다운로드
docker compose exec ollama ollama pull llama3.2:3b
```

## 5. 실습 시 참고 사항

- **SQLite 벡터 확장 (4장, 6장)**: 책에서는 `sqlite-vss`를 사용하지만, 최신 Linux/Python 3.12 환경 호환성을 위해 공식 후속 라이브러리인 `sqlite-vec`을 기본 설치했습니다. (`import sqlite_vec; sqlite_vec.load(conn)`)
- **CPU 전용 PyTorch**: `pyproject.toml`에 PyTorch CPU 전용 인덱스를 지정해 불필요한 CUDA 바이너리 설치를 방지했습니다.
- **환경 변수**: 챕터별 DB 접속 문자열(`CH05_DATABASE_URL`, `CH07_DATABASE_URL`, `CH08_DATABASE_URL`)과 Ollama 모델명(`OLLAMA_CHAT_MODEL`, `OLLAMA_EMBED_MODEL`)은 `.env`에 정의되어 있습니다.
