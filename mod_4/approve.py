# approve_mail.py
from pathlib import Path
import re
import html
import extract_msg
import os
import pandas as pd
from mod_2.report import get_files

# Patrones positivos
PATRONES_POSITIVOS = [
    r"\baprobad[oa]s?\b",
    r"\baprovad[oa]s?\b",
    r"\bautorizad[oa]s?\b",
    r"\baceptad[oa]s?\b",
    r"\bse\s+dejar[aá]\s+pasar\b",
    r"\bprocede\b",
    r"\bviable\b",
    r"\bcumple\b",
    r"\bfavorable\b",
    r"\bok\b",
    r"\bconforme\b",
    r"\baprobad[oa]\s+con\s+(?:detalles|observaciones|comentarios)\b"
    r"\baprovad[oa]s?\b",
    r"\baprovad[oa]\s+com\s+(?:detalhes|observações|comentários|comentarios)\b"
    r"\baceitos?\b",
    r"\bapproving?\b",
]

# Patrones negativos
PATRONES_NEGATIVOS = [
    r"\brechazad[oa]s?\b",
    r"\bdenegad[oa]s?\b",
    r"\bno\s+aprobad[oa]s?\b",
    r"\bno\s+cumple\b",
    r"\bno\s+procede\b",
    r"\binviable\b",
    r"\bdesfavorable\b",
    r"\bcancelad[oa]s?\b",
    r"\bno\s+autorizad[oa]s?\b"
]


def get_msg_body(file_path: str) -> str:
    """Regresa el cuerpo de un archivo .msg como str."""
    with extract_msg.openMsg(file_path) as msg:
        body = msg.body

        # Si no hay cuerpo en texto plano, usar el HTML
        if not body and msg.htmlBody:
            raw = msg.htmlBody
            if isinstance(raw, bytes):
                raw = raw.decode("utf-8", errors="ignore")
            raw = re.sub(r"(?is)<(script|style).*?</\1>",
                         "", raw)   # quitar scripts/estilos
            raw = re.sub(r"(?i)<br\s*/?>|</p>|</div>",
                         "\n", raw)    # saltos de línea
            # quitar etiquetas
            body = html.unescape(re.sub(r"<[^>]+>", "", raw))

        if isinstance(body, bytes):
            body = body.decode("utf-8", errors="ignore")

    return (body or "").strip()


def clasificar_texto(texto) -> bool:
    texto = texto.lower()
    positivos_encontrados = []
    negativos_encontrados = []

    for patron in PATRONES_POSITIVOS:
        coincidencias = re.findall(patron, texto, re.IGNORECASE)
        positivos_encontrados.extend(coincidencias)

    for patron in PATRONES_NEGATIVOS:
        coincidencias = re.findall(patron, texto, re.IGNORECASE)
        negativos_encontrados.extend(coincidencias)

    if len(positivos_encontrados) > 0:
        print(
            f"\nEmail de aprobacion encontrado. Coincidencias positivas: {positivos_encontrados}")
        return True
    else:
        # print(f"Coincidencias negativas: {negativos_encontrados}")
        return False


def approve_msg(folder_path: Path) -> bool:
    """Extrae y analiza el contenido del primer archivo .msg encontrado.
    Determina si es un mensaje de aprobado o rechazado"""
    msg_file = get_files(folder_path, "*.msg")
    if len(msg_file) > 0:
        msg_file = msg_file[0]
    else:
        print(f"No se encontró ningún archivo '.msg' en '{folder_path}'")
        return False

    file_path = folder_path / msg_file
    msg_body = get_msg_body(file_path)
    # print(msg_body)
    return clasificar_texto(msg_body)


def save_df(df, nombre_hoja, ruta):
    # Excel permite máx. 31 caracteres
    nombre_hoja = str(nombre_hoja)[:31]
    if os.path.exists(ruta):
        with pd.ExcelWriter(ruta, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
            df.to_excel(writer, sheet_name=nombre_hoja, index=False)
    else:
        with pd.ExcelWriter(ruta, engine="openpyxl", mode="w") as writer:
            df.to_excel(writer, sheet_name=nombre_hoja, index=False)


def compare_multiple_col_content_52(df: pd.DataFrame, cols: list[str], new_col: str,
                                    mails: list[str]) -> pd.DataFrame:
    """Compare content in columns "cols" with "mails" and create a new column
    (True if any column matches)"""
    df = df.copy()
    for col in cols:
        df[col] = df[col].str.lower()
    df[new_col] = df[cols].isin(mails).any(axis=1)
    return df
