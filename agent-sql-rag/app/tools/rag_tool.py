from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.schema import Document
from config import get_settings

settings = get_settings()

class KBRetriever:
    def __init__(self):
        self.emb = OpenAIEmbeddings(model=settings.embed_model)
        try:
            self.vs = FAISS.load_local(
                settings.vector_dir,
                self.emb,
                allow_dangerous_deserialization=True
            )
            self.ready = True
        except Exception as e:
            # No hay índice aún
            print(f"[WARN] No se pudo cargar el índice FAISS: {e}")
            print("       Ejecuta primero: python scripts/build_kb.py")
            self.vs = None
            self.ready = False

    def search(self, query: str, k: int = 5) -> list[Document]:
        if not self.ready or self.vs is None:
            return []
        return self.vs.similarity_search(query, k=k)
