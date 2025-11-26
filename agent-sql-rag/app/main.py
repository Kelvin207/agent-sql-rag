import streamlit as st
from agent import run_agent

st.set_page_config(page_title='Agente Analista SQL - RAG', layout='wide')
st.title('🤖 Agente Analista SQL (RAG + LangChain + SQL Server)')

q = st.text_input('Escribe tu pregunta:', '¿Beneficiarios activos por departamento?')

if st.button('Analizar') and q:
    with st.spinner('Pensando...'):
        try:
            out = run_agent(q)
            print(out)
            st.markdown(out)
        except Exception as e:
            st.error(f"Ocurrió un error al ejecutar el agente: {e}")
            # Mostrar traza completa para depurar
            import traceback
            st.code(traceback.format_exc())

