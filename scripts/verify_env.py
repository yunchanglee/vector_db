"""벡터 데이터베이스 학습 환경 통합 검증 스크립트."""

from __future__ import annotations

import os
import sqlite3
import sys

from dotenv import load_dotenv

load_dotenv()

STUDY_DBS = [
    "vector_study",
    "ch05_arxiv",
    "ch07_science_rag",
    "ch08_chat_rag",
]


def check_python_packages() -> bool:
    print("\n[1/4] Python 핵심 패키지 확인")
    packages = [
        ("numpy", "numpy"),
        ("faiss", "faiss-cpu"),
        ("sentence_transformers", "sentence-transformers"),
        ("gensim", "gensim"),
        ("sqlite_vec", "sqlite-vec"),
        ("psycopg", "psycopg"),
        ("pgvector", "pgvector"),
        ("pypdf", "pypdf"),
        ("pymupdf", "pymupdf"),
        ("arxiv", "arxiv"),
        ("ollama", "ollama"),
        ("fastapi", "fastapi"),
    ]
    ok = True
    for mod, label in packages:
        try:
            __import__(mod)
            print(f"  OK  - {label}")
        except Exception as exc:
            print(f"  FAIL- {label}: {exc}")
            ok = False
    return ok


def check_sqlite_vec() -> bool:
    print("\n[2/4] SQLite 벡터 확장(sqlite-vec) 동작 확인")
    try:
        import sqlite_vec

        conn = sqlite3.connect(":memory:")
        conn.enable_load_extension(True)
        sqlite_vec.load(conn)
        conn.enable_load_extension(False)
        version = conn.execute("select vec_version()").fetchone()[0]
        conn.close()
        print(f"  OK  - sqlite-vec version: {version}")
        return True
    except Exception as exc:
        print(f"  FAIL- sqlite-vec: {exc}")
        return False


def check_postgres() -> bool:
    print("\n[3/4] PostgreSQL + pgvector 컨테이너 및 챕터별 DB 확인")
    import psycopg

    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "vector_study_pw")
    port = os.getenv("POSTGRES_PORT", "5432")
    ok = True

    for db in STUDY_DBS:
        dsn = f"postgresql://{user}:{password}@localhost:{port}/{db}"
        try:
            with psycopg.connect(dsn, connect_timeout=5) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT extname, extversion FROM pg_extension "
                        "WHERE extname IN ('vector', 'pg_trgm', 'btree_gin') "
                        "ORDER BY extname;"
                    )
                    exts = dict(cur.fetchall())
                    # 실제 벡터 거리 연산 검증
                    cur.execute("SELECT '[1,2,3]'::vector <-> '[4,5,6]'::vector;")
                    dist = cur.fetchone()[0]
                    required = {"vector", "pg_trgm", "btree_gin"}
                    if not required.issubset(exts.keys()):
                        print(f"  FAIL- {db}: missing extensions ({required - set(exts.keys())})")
                        ok = False
                    else:
                        ext_str = ", ".join(f"{k}={v}" for k, v in exts.items())
                        print(f"  OK  - {db} ({ext_str}, L2 test={dist:.4f})")
        except Exception as exc:
            print(f"  FAIL- {db}: {exc}")
            ok = False
    return ok


def check_ollama() -> bool:
    print("\n[4/4] Ollama 컨테이너 및 모델 확인")
    import httpx

    host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    chat_model = os.getenv("OLLAMA_CHAT_MODEL", "qwen2.5:3b")
    embed_model = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    ok = True

    try:
        resp = httpx.get(f"{host}/api/tags", timeout=10.0)
        resp.raise_for_status()
        models = [m["name"] for m in resp.json().get("models", [])]
        print(f"  설치된 모델: {models}")

        for target in (chat_model, embed_model):
            matched = any(m == target or m.startswith(f"{target}:") for m in models)
            if matched:
                print(f"  OK  - model ready: {target}")
            else:
                print(f"  FAIL- model missing: {target}")
                ok = False

        # 임베딩 API 실제 호출 테스트
        emb_resp = httpx.post(
            f"{host}/api/embeddings",
            json={"model": embed_model, "prompt": "vector database test"},
            timeout=30.0,
        )
        emb_resp.raise_for_status()
        dim = len(emb_resp.json().get("embedding", []))
        print(f"  OK  - embedding test ({embed_model}): dim={dim}")
    except Exception as exc:
        print(f"  FAIL- Ollama ({host}): {exc}")
        ok = False
    return ok


def main() -> int:
    results = [
        check_python_packages(),
        check_sqlite_vec(),
        check_postgres(),
        check_ollama(),
    ]
    print("\n" + "=" * 50)
    if all(results):
        print("모든 학습 환경 검증을 통과했습니다!")
        return 0
    print("일부 항목 검증에 실패했습니다. 위 로그를 확인하세요.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
