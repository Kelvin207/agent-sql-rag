# Agente Analista SQL (RAG + LangChain + OpenAI + SQL Server)

## Instalación
pip install -r requirements.txt
cp .env.example .env

## Construir RAG
python scripts/build_kb.py

## Ejecutar UI
streamlit run app/main.py
