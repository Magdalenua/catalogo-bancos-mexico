# Catálogo de bancos de México (SAT): claves en SQLite y Python

Catálogo de bancos y entidades financieras de México con **clave, nombre corto y razón social** de 93 instituciones, en una base de datos SQLite lista para usar desde Python. Sirve para consultar a qué banco corresponde una clave, buscar la clave de un banco por su nombre o integrar el catálogo en sistemas de contabilidad y facturación.

> Proyecto no oficial. No está afiliado al SAT ni al Gobierno de México. Los datos son los del catálogo publicado por el SAT en 2016.

- [Lista de claves de bancos](#lista-de-claves-de-bancos-de-méxico)
- [Instalación](#instalación) y [uso en Python](#uso)
- [Fuente oficial](#fuente)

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

## Lista de claves de bancos de México

Catálogo histórico: verifica la vigencia de cada clave antes de usarla.

| Clave | Nombre corto | Nombre o razón social |
|---|---|---|
| 002 | BANAMEX | Banco Nacional de México, S.A., Institución de Banca Múltiple, Grupo Financiero Banamex |
| 006 | BANCOMEXT | Banco Nacional de Comercio Exterior, Sociedad Nacional de Crédito, Institución de Banca de Desarrollo |
| 009 | BANOBRAS | Banco Nacional de Obras y Servicios Públicos, Sociedad Nacional de Crédito, Institución de Banca de Desarrollo |
| 012 | BBVA BANCOMER | BBVA Bancomer, S.A., Institución de Banca Múltiple, Grupo Financiero BBVA Bancomer |
| 014 | SANTANDER | Banco Santander (México), S.A., Institución de Banca Múltiple, Grupo Financiero Santander |
| 019 | BANJERCITO | Banco Nacional del Ejército, Fuerza Aérea y Armada, Sociedad Nacional de Crédito, Institución de Banca de Desarrollo |
| 021 | HSBC | HSBC México, S.A., institución De Banca Múltiple, Grupo Financiero HSBC |
| 030 | BAJIO | Banco del Bajío, S.A., Institución de Banca Múltiple |
| 032 | IXE | IXE Banco, S.A., Institución de Banca Múltiple, IXE Grupo Financiero |
| 036 | INBURSA | Banco Inbursa, S.A., Institución de Banca Múltiple, Grupo Financiero Inbursa |
| 037 | INTERACCIONES | Banco Interacciones, S.A., Institución de Banca Múltiple |
| 042 | MIFEL | Banca Mifel, S.A., Institución de Banca Múltiple, Grupo Financiero Mifel |
| 044 | SCOTIABANK | Scotiabank Inverlat, S.A. |
| 058 | BANREGIO | Banco Regional de Monterrey, S.A., Institución de Banca Múltiple, Banregio Grupo Financiero |
| 059 | INVEX | Banco Invex, S.A., Institución de Banca Múltiple, Invex Grupo Financiero |
| 060 | BANSI | Bansi, S.A., Institución de Banca Múltiple |
| 062 | AFIRME | Banca Afirme, S.A., Institución de Banca Múltiple |
| 072 | BANORTE | Banco Mercantil del Norte, S.A., Institución de Banca Múltiple, Grupo Financiero Banorte |
| 102 | THE ROYAL BANK | The Royal Bank of Scotland México, S.A., Institución de Banca Múltiple |
| 103 | AMERICAN EXPRESS | American Express Bank (México), S.A., Institución de Banca Múltiple |
| 106 | BAMSA | Bank of America México, S.A., Institución de Banca Múltiple, Grupo Financiero Bank of America |
| 108 | TOKYO | Bank of Tokyo-Mitsubishi UFJ (México), S.A. |
| 110 | JP MORGAN | Banco J.P. Morgan, S.A., Institución de Banca Múltiple, J.P. Morgan Grupo Financiero |
| 112 | BMONEX | Banco Monex, S.A., Institución de Banca Múltiple |
| 113 | VE POR MAS | Banco Ve Por Mas, S.A. Institución de Banca Múltiple |
| 116 | ING | ING Bank (México), S.A., Institución de Banca Múltiple, ING Grupo Financiero |
| 124 | DEUTSCHE | Deutsche Bank México, S.A., Institución de Banca Múltiple |
| 126 | CREDIT SUISSE | Banco Credit Suisse (México), S.A. Institución de Banca Múltiple, Grupo Financiero Credit Suisse (México) |
| 127 | AZTECA | Banco Azteca, S.A. Institución de Banca Múltiple. |
| 128 | AUTOFIN | Banco Autofin México, S.A. Institución de Banca Múltiple |
| 129 | BARCLAYS | Barclays Bank México, S.A., Institución de Banca Múltiple, Grupo Financiero Barclays México |
| 130 | COMPARTAMOS | Banco Compartamos, S.A., Institución de Banca Múltiple |
| 131 | BANCO FAMSA | Banco Ahorro Famsa, S.A., Institución de Banca Múltiple |
| 132 | BMULTIVA | Banco Multiva, S.A., Institución de Banca Múltiple, Multivalores Grupo Financiero |
| 133 | ACTINVER | Banco Actinver, S.A. Institución de Banca Múltiple, Grupo Financiero Actinver |
| 134 | WAL-MART | Banco Wal-Mart de México Adelante, S.A., Institución de Banca Múltiple |
| 135 | NAFIN | Nacional Financiera, Sociedad Nacional de Crédito, Institución de Banca de Desarrollo |
| 136 | INTERBANCO | Inter Banco, S.A. Institución de Banca Múltiple |
| 137 | BANCOPPEL | BanCoppel, S.A., Institución de Banca Múltiple |
| 138 | ABC CAPITAL | ABC Capital, S.A., Institución de Banca Múltiple |
| 139 | UBS BANK | UBS Bank México, S.A., Institución de Banca Múltiple, UBS Grupo Financiero |
| 140 | CONSUBANCO | Consubanco, S.A. Institución de Banca Múltiple |
| 141 | VOLKSWAGEN | Volkswagen Bank, S.A., Institución de Banca Múltiple |
| 143 | CIBANCO | CIBanco, S.A. |
| 145 | BBASE | Banco Base, S.A., Institución de Banca Múltiple |
| 166 | BANSEFI | Banco del Ahorro Nacional y Servicios Financieros, Sociedad Nacional de Crédito, Institución de Banca de Desarrollo |
| 168 | HIPOTECARIA FEDERAL | Sociedad Hipotecaria Federal, Sociedad Nacional de Crédito, Institución de Banca de Desarrollo |
| 600 | MONEXCB | Monex Casa de Bolsa, S.A. de C.V. Monex Grupo Financiero |
| 601 | GBM | GBM Grupo Bursátil Mexicano, S.A. de C.V. Casa de Bolsa |
| 602 | MASARI | Masari Casa de Bolsa, S.A. |
| 605 | VALUE | Value, S.A. de C.V. Casa de Bolsa |
| 606 | ESTRUCTURADORES | Estructuradores del Mercado de Valores Casa de Bolsa, S.A. de C.V. |
| 607 | TIBER | Casa de Cambio Tiber, S.A. de C.V. |
| 608 | VECTOR | Vector Casa de Bolsa, S.A. de C.V. |
| 610 | B&B | B y B, Casa de Cambio, S.A. de C.V. |
| 614 | ACCIVAL | Acciones y Valores Banamex, S.A. de C.V., Casa de Bolsa |
| 615 | MERRILL LYNCH | Merrill Lynch México, S.A. de C.V. Casa de Bolsa |
| 616 | FINAMEX | Casa de Bolsa Finamex, S.A. de C.V. |
| 617 | VALMEX | Valores Mexicanos Casa de Bolsa, S.A. de C.V. |
| 618 | UNICA | Unica Casa de Cambio, S.A. de C.V. |
| 619 | MAPFRE | MAPFRE Tepeyac, S.A. |
| 620 | PROFUTURO | Profuturo G.N.P., S.A. de C.V., Afore |
| 621 | CB ACTINVER | Actinver Casa de Bolsa, S.A. de C.V. |
| 622 | OACTIN | OPERADORA ACTINVER, S.A. DE C.V. |
| 623 | SKANDIA | Skandia Vida, S.A. de C.V. |
| 626 | CBDEUTSCHE | Deutsche Securities, S.A. de C.V. CASA DE BOLSA |
| 627 | ZURICH | Zurich Compañía de Seguros, S.A. |
| 628 | ZURICHVI | Zurich Vida, Compañía de Seguros, S.A. |
| 629 | SU CASITA | Hipotecaria Su Casita, S.A. de C.V. SOFOM ENR |
| 630 | CB INTERCAM | Intercam Casa de Bolsa, S.A. de C.V. |
| 631 | CI BOLSA | CI Casa de Bolsa, S.A. de C.V. |
| 632 | BULLTICK CB | Bulltick Casa de Bolsa, S.A., de C.V. |
| 633 | STERLING | Sterling Casa de Cambio, S.A. de C.V. |
| 634 | FINCOMUN | Fincomún, Servicios Financieros Comunitarios, S.A. de C.V. |
| 636 | HDI SEGUROS | HDI Seguros, S.A. de C.V. |
| 637 | ORDER | Order Express Casa de Cambio, S.A. de C.V |
| 638 | AKALA | Akala, S.A. de C.V., Sociedad Financiera Popular |
| 640 | CB JPMORGAN | J.P. Morgan Casa de Bolsa, S.A. de C.V. J.P. Morgan Grupo Financiero |
| 642 | REFORMA | Operadora de Recursos Reforma, S.A. de C.V., S.F.P. |
| 646 | STP | Sistema de Transferencias y Pagos STP, S.A. de C.V.SOFOM ENR |
| 647 | TELECOMM | Telecomunicaciones de México |
| 648 | EVERCORE | Evercore Casa de Bolsa, S.A. de C.V. |
| 649 | SKANDIA | Skandia Operadora de Fondos, S.A. de C.V. |
| 651 | SEGMTY | Seguros Monterrey New York Life, S.A de C.V |
| 652 | ASEA | Solución Asea, S.A. de C.V., Sociedad Financiera Popular |
| 653 | KUSPIT | Kuspit Casa de Bolsa, S.A. de C.V. |
| 655 | SOFIEXPRESS | J.P. SOFIEXPRESS, S.A. de C.V., S.F.P. |
| 656 | UNAGRA | UNAGRA, S.A. de C.V., S.F.P. |
| 659 | OPCIONES EMPRESARIALES DEL NOROESTE | OPCIONES EMPRESARIALES DEL NORESTE, S.A. DE C.V., S.F.P. |
| 670 | LIBERTAD | Libertad Servicios Financieros, S.A. De C.V. |
| 901 | CLS | Cls Bank International |
| 902 | INDEVAL | SD. Indeval, S.A. de C.V. |
| 999 | N/A |  |
