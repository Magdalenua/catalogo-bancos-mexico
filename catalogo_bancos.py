"""
Acceso de solo lectura al catálogo histórico de bancos/entidades financieras.
Requiere Python 3.9+ y usa únicamente la biblioteca estándar.
"""
from pathlib import Path
import sqlite3
import unicodedata
import re

DEFAULT_DB = Path(__file__).with_name("catalogo_bancos.sqlite")

def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", value).strip().casefold()

class CatalogoBancos:
    def __init__(self, db_path=DEFAULT_DB, cache_size_kib=8192):
        self.db_path = str(db_path)
        self.conn = sqlite3.connect(
            Path(self.db_path).resolve().as_uri() + "?mode=ro",
            uri=True,
            check_same_thread=False
        )
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA query_only = ON")
        self.conn.execute(f"PRAGMA cache_size = -{int(cache_size_kib)}")
        self.conn.execute("PRAGMA temp_store = MEMORY")

    def por_clave(self, clave):
        """Búsqueda exacta por clave; conserva ceros iniciales (ej. '002')."""
        clave = str(clave).zfill(3)
        row = self.conn.execute(
            "SELECT clave, nombre_corto, razon_social FROM bancos WHERE clave = ?",
            (clave,)
        ).fetchone()
        return dict(row) if row else None

    def por_nombre_exacto(self, nombre):
        n = _normalize(nombre)
        if not n:
            return []
        rows = self.conn.execute("""
            SELECT clave, nombre_corto, razon_social
            FROM bancos
            WHERE nombre_corto_norm = ? OR razon_social_norm = ?
            ORDER BY clave
        """, (n, n)).fetchall()
        return [dict(r) for r in rows]

    def buscar(self, texto, limite=20):
        """
        Búsqueda por palabras/token usando FTS5.
        Ejemplo: buscar('banco del norte') o buscar('santander').
        """
        tokens = re.findall(r"[^\W_]+", _normalize(texto), flags=re.UNICODE)
        if not tokens:
            return []
        # Cada término se convierte en prefijo: admite coincidencias parciales.
        query = " AND ".join('"' + t.replace('"', '""') + '"*' for t in tokens)
        limite = max(1, min(int(limite), 1000))
        rows = self.conn.execute("""
            SELECT b.clave, b.nombre_corto, b.razon_social
            FROM bancos_fts f
            JOIN bancos b ON b.clave = f.clave
            WHERE bancos_fts MATCH ?
            ORDER BY bm25(bancos_fts), b.clave
            LIMIT ?
        """, (query, limite)).fetchall()
        return [dict(r) for r in rows]

    def todos(self):
        rows = self.conn.execute("""
            SELECT clave, nombre_corto, razon_social
            FROM bancos ORDER BY clave
        """).fetchall()
        return [dict(r) for r in rows]

    def __len__(self):
        return self.conn.execute("SELECT COUNT(*) FROM bancos").fetchone()[0]

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
