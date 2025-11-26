import re
import pyodbc
import pandas as pd
from config import get_settings

settings = get_settings()

# Comandos peligrosos que NO se permiten
BLOCKED = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|TRUNCATE|ALTER|CREATE|EXEC|MERGE|GRANT|REVOKE|BACKUP|RESTORE|SHUTDOWN|XP_)\b",
    re.I,
)

# Esquemas permitidos en BD_Prog_Contigo
# Agregar nuevos esquemas de negocio.
ALLOWED_SCHEMAS = {"core", "padron", "seg", "ref", "dbo"}

MAX_ROWS = 1000
TIMEOUT = 30


def _has_only_allowed_schemas(sql: str) -> bool:
    """
    Valida que los esquemas utilizados en la consulta pertenezcan
    al conjunto ALLOWED_SCHEMAS.

    Busca tokens después de FROM / JOIN / UPDATE / INTO del tipo:
      - schema.tabla
      - [schema].[tabla]
      - bd.schema.tabla  (en cuyo caso se toma solo 'schema')
    """
    # Captura identificadores tipo a.b o a.b.c
    toks = re.findall(r"(?:from|join|update|into)\s+([\[\]\w\.]+)", sql, flags=re.I)

    for t in toks:
        # Quita corchetes y separa por puntos
        parts = [p.strip("[]") for p in t.split(".")]

        # bd.schema.tabla  -> schema
        # schema.tabla      -> schema
        # tabla             -> se asume esquema por defecto ('dbo')
        if len(parts) >= 2:
            schema = parts[-2].lower()  # penúltimo elemento
        else:
            schema = "dbo"  # sin esquema explítico, asumimos dbo

        if schema not in ALLOWED_SCHEMAS:
            return False

    return True


def _ensure_top_limit(sql: str) -> str:
    """
    Si la consulta empieza con SELECT y no tiene TOP, le inyecta TOP MAX_ROWS.
    No toca consultas que ya traen TOP.
    """
    # Ya tiene TOP N
    if re.search(r"^\s*SELECT\s+TOP\s+\d+", sql, re.I):
        return sql

    # SELECT sin TOP
    if re.search(r"^\s*SELECT\b", sql, re.I):
        return re.sub(r"^\s*SELECT\b", f"SELECT TOP {MAX_ROWS}", sql, flags=re.I)

    return sql


def build_conn_str() -> str:
    driver = "ODBC Driver 17 for SQL Server"
    return (
        f"DRIVER={{{driver}}};"
        f"SERVER={settings.sqlserver_host};"
        f"DATABASE={settings.sqlserver_db};"
        f"UID={settings.sqlserver_user};"
        f"PWD={settings.sqlserver_password};"
        "TrustServerCertificate=yes;Encrypt=no;"
    )


def run_safe_query(sql: str) -> pd.DataFrame:
    """
    Ejecuta una consulta SQL de forma controlada:
    - Bloquea comandos peligrosos (INSERT, UPDATE, ...).
    - Verifica que los esquemas usados estén permitidos.
    - Asegura un TOP MAX_ROWS si aplica.
    - Enmascara la columna Telefono si existe.
    """
    # 1) Bloqueo de comandos DDL/DML peligrosos
    if BLOCKED.search(sql):
        raise ValueError("Comando bloqueado por política de seguridad SQL.")

    # 2) Validación de esquemas
    if not _has_only_allowed_schemas(sql):
        raise ValueError("Consulta a esquemas no permitidos.")

    # 3) Forzar TOP N si aplica
    sql = _ensure_top_limit(sql)

    # 4) Ejecutar contra SQL Server
    conn_str = build_conn_str()
    with pyodbc.connect(conn_str, timeout=TIMEOUT) as con:
        df = pd.read_sql(sql, con)

    # 5) Enmascarar teléfono si existe la columna
    if "Telefono" in df.columns:
        df["Telefono"] = (
            df["Telefono"].astype(str).str.replace(r"\d{4}$", "****", regex=True)
        )

    return df

