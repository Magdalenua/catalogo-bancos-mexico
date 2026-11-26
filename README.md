# Catálogo de bancos y entidades financieras de México (SQLite)

Base de datos SQLite con 93 registros (clave, nombre corto y nombre o razón social) y un módulo de Python para consultarla.

> Proyecto no oficial. No está afiliado al SAT ni al Gobierno de México.

## Fuente

Parte de la documentación oficial del Servicio de Administración Tributaria (SAT):

- Página: [Catálogos Bancos. Contabilidad](https://www.gob.mx/sat/documentos/catalogos-contabilidad?idiom=es), fechada el 7 de octubre de 2016.
- Documento: [catalogo_bancos.pdf](https://www.gob.mx/cms/uploads/attachment/file/151413/catalogo_bancos.pdf), enlazado en esa página.

El 26 de noviembre de 2026 se compararon las 93 filas de la base con ese PDF: coinciden las claves, los nombres cortos y las razones sociales, sin contar espacios ni saltos de línea.

**Es un catálogo histórico.** Verifica la información vigente antes de usarlo para cumplimiento fiscal, pagos o validaciones bancarias en producción.

## Archivos

| Archivo | Contenido |
|---|---|
| `catalogo_bancos.sqlite` | Base de datos |
| `catalogo_bancos.py` | Módulo de consulta en modo de solo lectura |
| `README.md` | Este documento |

## Requisitos

- Python 3.9 o posterior.
- Solo la biblioteca estándar: no hay que instalar paquetes.

## Instalación

Descarga o clona el repositorio y deja `catalogo_bancos.py` y `catalogo_bancos.sqlite` en la misma carpeta:

```bash
git clone https://github.com/Magdalenua/catalogo_oficial_bancos_mx.git
cd catalogo_oficial_bancos_mx
```

## Uso

```python
from catalogo_bancos import CatalogoBancos

with CatalogoBancos() as catalogo:
    print(len(catalogo))                      # 93
    print(catalogo.por_clave("002"))          # registro de BANAMEX
    print(catalogo.por_nombre_exacto("banamex"))
    print(catalogo.buscar("santander"))
    print(catalogo.buscar("banco del norte", limite=10))

    for banco in catalogo.todos()[:5]:
        print(banco["clave"], banco["nombre_corto"])
```

### Métodos

| Método | Qué hace | Devuelve |
|---|---|---|
| `por_clave(clave)` | Busca por clave. Completa con ceros: `2` equivale a `"002"` | Un diccionario, o `None` si no existe |
| `por_nombre_exacto(nombre)` | Compara con el nombre corto o la razón social completos, sin distinguir mayúsculas ni acentos | Lista de diccionarios |
| `todos()` | Todos los registros, ordenados por clave | Lista de diccionarios |
| `len(catalogo)` | Cuenta los registros | Entero |
| `buscar(texto, limite=20)` | Busca por palabras o inicios de palabra en el nombre corto y la razón social. Deben aparecer todas; no distingue mayúsculas ni acentos. `limite` va de 1 a 1000 | Lista de diccionarios, ordenada por relevancia |

Cada diccionario tiene las claves `clave`, `nombre_corto` y `razon_social`.

### Usar otra ubicación para la base

```python
from catalogo_bancos import CatalogoBancos

with CatalogoBancos("ruta/a/catalogo_bancos.sqlite") as catalogo:
    print(catalogo.por_clave("014"))
```

### Consultar con SQL

```python
import sqlite3

conn = sqlite3.connect("file:catalogo_bancos.sqlite?mode=ro", uri=True)
filas = conn.execute(
    "SELECT clave, nombre_corto FROM bancos WHERE nombre_corto LIKE ? ORDER BY clave",
    ("%BAN%",),
).fetchall()
conn.close()
print(filas)
```

`LIKE` distingue los acentos. Pasa siempre los valores como parámetros (`?`), sin concatenarlos en la consulta.

## Estructura de la base

Tabla `bancos`:

| Columna | Descripción |
|---|---|
| `clave` | Texto de 3 caracteres, clave primaria. Conserva los ceros iniciales |
| `nombre_corto` | Nombre corto según el PDF |
| `razon_social` | Nombre o razón social según el PDF |
| `nombre_corto_norm` | Nombre corto sin acentos y en minúsculas |
| `razon_social_norm` | Razón social sin acentos y en minúsculas |

La tabla virtual `bancos_fts` (FTS5) se usa para la búsqueda por palabras. Guarda una copia de los textos, así que si modificas `bancos` también debes actualizarla. Se requiere un SQLite con FTS5, incluido en las instalaciones habituales de Python.

## Limitaciones

- `buscar()` no corrige errores de escritura ni encuentra texto en medio de una palabra.
- La clave `999` tiene nombre corto `N/A` y no tiene razón social.
- Las claves `623` y `649` comparten el nombre corto `SKANDIA`.
- En la clave `659`, el nombre corto dice `NOROESTE` y la razón social `NORESTE`. Así aparece en el PDF.
- La conexión se puede compartir entre hilos, pero se recomienda abrir una por hilo o proceso.
