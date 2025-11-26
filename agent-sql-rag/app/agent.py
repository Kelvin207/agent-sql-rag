from config import get_settings
from tools.db_tool import run_safe_query
from tools.rag_tool import KBRetriever

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate


# ============================================================
# CONFIGURACIÓN DEL AGENTE
# ============================================================
settings = get_settings()

llm = ChatOpenAI(
    model=settings.llm_model,
    temperature=0.0,  # más determinista para SQL
)

# Recuperador RAG (FAISS)
kb = KBRetriever()


# ============================================================
# PROMPT PARA GENERAR SQL
# ============================================================
SQL_GEN_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """Eres un analista de datos experto en Microsoft SQL Server.

Tu tarea es generar UNA sola sentencia SQL válida basada en una pregunta
y en un contexto (diccionario de datos, reglas de negocio, ejemplos).

REGLAS ESTRICTAS:
- SOLO se permiten sentencias SELECT (o WITH ... SELECT).
- No uses INSERT, UPDATE, DELETE, MERGE, ALTER, DROP, EXEC, TRUNCATE ni comentarios (--, /* */).
- No llames a procedimientos almacenados.
- La salida DEBE comenzar con SELECT o WITH.
- Usa TOP 1000 por defecto cuando tenga sentido (salvo agregaciones puras).
- No añadas texto explicativo, ni comentarios, ni bloques markdown; solo la sentencia SQL.
""",  # system
        ),
        (
            "human",
            """
PREGUNTA DEL USUARIO:
{question}

CONTEXTO DE REFERENCIA (modelo de datos, reglas, ejemplos):
{context}

Genera SOLO una sentencia SQL, sin texto adicional.
""",  # human
        ),
    ]
)


# ============================================================
# PROMPT PARA EXPLICAR RESULTADOS
# ============================================================
ANSWER_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
Eres un analista de datos experto. Tu trabajo es explicar resultados de una
consulta SQL en lenguaje natural, profesional y claro. No inventes datos ni conclusiones
que no se desprendan de la tabla.
""",  # system
        ),
        (
            "human",
            """
Pregunta original del usuario:
{question}

SQL ejecutado:
```sql
{sql}
```

Primeras filas devueltas:
{table}

Genera una explicación clara y breve para el usuario, indicando qué muestra la tabla,
cómo está agrupada (si aplica) y cualquier alerta relevante (por ejemplo: pocos registros,
valores nulos, etc.).
""",  # human
        ),
    ]
)


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================
def _limpiar_sql(sql_raw: str) -> str:
    """
    Limpia el SQL generado por el LLM:
    - Quita bloques ```sql ... ``` o ``` ... ```.
    - Elimina líneas basura tipo 'sql' o una sola letra.
    - Se queda SOLO con la primera sentencia (antes del primer ';').
    - Verifica que comience con SELECT o WITH.
    """
    sql = (sql_raw or "").strip()
    if not sql:
        return ""

    # Quitar fences de markdown
    lower_start = sql.lower()
    if lower_start.startswith("```sql"):
        sql = sql[5:].strip()  # quita ```sql
    elif sql.startswith("```"):
        sql = sql[3:].strip()  # quita ```

    if sql.endswith("```"):
        sql = sql[:-3].strip()

    # Nos quedamos solo con la primera sentencia, por seguridad
    if ";" in sql:
        sql = sql.split(";", 1)[0].strip()

    # Limpiar líneas
    lines = [line.strip() for line in sql.splitlines()]
    clean_lines = []
    for line in lines:
        if not line:
            continue
        if line.lower() in ("sql", "sql:", "query:", "consulta:"):
            continue
        if len(line) == 1:  # ej. 'l'
            continue
        clean_lines.append(line)

    if not clean_lines:
        return ""

    sql = "\n".join(clean_lines).strip()

    # Validar que sea SELECT/WITH
    lower = sql.lower()
    if not (lower.startswith("select") or lower.startswith("with")):
        # Si no arranca con SELECT/WITH, lo consideramos inválido
        return ""

    return sql


# ============================================================
# FUNCIÓN PRINCIPAL DEL AGENTE
# ============================================================
def run_agent(question: str) -> str:
    """
    Flujo principal del agente:
    1. Recupera contexto desde FAISS (RAG).
    2. Genera SQL con el LLM usando el contexto.
    3. Limpia y valida la sentencia SQL.
    4. Ejecuta SQL en SQL Server mediante run_safe_query.
    5. Explica los resultados al usuario en lenguaje natural.
    """

    # 1) RAG: contexto desde KB
    docs = kb.search(question, k=5)
    context = "\n\n".join(d.page_content for d in docs) if docs else "SIN CONTEXTO"

    # 2) Generar SQL
    sql_prompt = SQL_GEN_PROMPT.format_prompt(
        question=question,
        context=context,
    )
    sql_response = llm.invoke(sql_prompt.to_messages())
    sql_raw = sql_response.content if hasattr(sql_response, "content") else str(sql_response)
    sql = _limpiar_sql(sql_raw)

    if not sql:
        return (
            "⚠ No se pudo generar una sentencia SQL válida a partir de tu pregunta.\n\n"
            "Intenta reformularla o ser más específico sobre tablas o periodos."
        )

    # 3) Ejecutar SQL en SQL Server
    try:
        df = run_safe_query(sql)
    except Exception as e:
        return (
            "💥 Ocurrió un error al ejecutar la consulta en SQL Server:\n\n"
            f"`{e}`\n\n"
            f"SQL generado:\n```sql\n{sql}\n```"
        )

    # 4) Evaluar resultado de la consulta
    if df is None or df.empty:
        return (
            "✔ La consulta se ejecutó correctamente, pero no se encontraron registros "
            "que cumplan las condiciones indicadas.\n\n"
            f"SQL ejecutado:\n```sql\n{sql}\n```"
        )

    # 5) Preparar tabla en formato markdown (máx. 30 filas)
    try:
        table_md = df.head(30).to_markdown(index=False)
    except Exception:
        # fallback por si falta tabulate
        table_md = "```\n" + df.head(30).to_string(index=False) + "\n```"

    # 6) Explicación al LLM
    ans_prompt = ANSWER_PROMPT.format_prompt(
        question=question,
        sql=sql,
        table=table_md,
    )
    explanation_resp = llm.invoke(ans_prompt.to_messages())
    explanation = (
        explanation_resp.content.strip()
        if hasattr(explanation_resp, "content")
        else str(explanation_resp).strip()
    )

    # 7) Respuesta final combinando todo
    final = (
        "### 🧠 Explicación en lenguaje natural\n\n"
        f"{explanation}\n\n"
        "---\n\n"
        "### 🧾 SQL ejecutado\n"
        f"```sql\n{sql}\n```\n\n"
        "### 📊 Primeras filas del resultado\n\n"
        f"{table_md}\n"
    )

    return final