from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from pathlib import Path
import os, shutil
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
KB_DIR = BASE_DIR / "data" / "kb"
FAISS_DIR = BASE_DIR / "data" / "faiss"

def main():
    print("=== BUILD KB – PROG CONTIGO ===")
    load_dotenv()

    # ---- Loader para .md con encoding forzado ----
    md_loader = DirectoryLoader(
        str(KB_DIR),
        glob="*.md",
        loader_cls=lambda p: TextLoader(p, encoding="utf-8", autodetect_encoding=True),
        show_progress=True,
        use_multithreading=True,
    )
    docs_md = md_loader.load()
    print(f"  -> {len(docs_md)} documentos .md cargados")

    # ---- Loader para .sql con encoding forzado ----
    sql_loader = DirectoryLoader(
        str(KB_DIR),
        glob="*.sql",
        loader_cls=lambda p: TextLoader(p, encoding="utf-8", autodetect_encoding=True),
        show_progress=True,
        use_multithreading=True,
    )
    docs_sql = sql_loader.load()
    print(f"  -> {len(docs_sql)} documentos .sql cargados")

    docs = docs_md + docs_sql
    if not docs:
        raise RuntimeError("No se encontraron documentos en data/kb.")

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    vectordb = FAISS.from_documents(docs, embeddings)

    if FAISS_DIR.exists():
        shutil.rmtree(FAISS_DIR)
    FAISS_DIR.mkdir(parents=True, exist_ok=True)

    vectordb.save_local(str(FAISS_DIR))
    print("=== Índice FAISS generado correctamente ===")

if __name__ == "__main__":
    main()
