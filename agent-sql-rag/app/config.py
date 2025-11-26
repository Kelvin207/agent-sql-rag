from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    llm_model: str = Field(default="gpt-4o-mini", alias="LLM_MODEL")
    embed_model: str = Field(default="text-embedding-3-small", alias="EMBED_MODEL")

    sqlserver_host: str = Field(default="localhost", alias="SQLSERVER_HOST")
    sqlserver_db: str = Field(default="BD_Prog_Contigo", alias="SQLSERVER_DB")
    sqlserver_user: str = Field(default="sa", alias="SQLSERVER_USER")
    sqlserver_password: str = Field(default="", alias="SQLSERVER_PASSWORD")

    vector_dir: str = Field(default="./data/faiss", alias="VECTOR_DIR")
    kb_dir: str = Field(default="./data/kb", alias="KB_DIR")

    class Config:
        env_file = ".env"
        extra = "ignore"

@lru_cache
def get_settings() -> Settings:
    return Settings()
