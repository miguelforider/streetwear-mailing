# Streetwear & Moto Mailing Swipe File

Sistema automatizado para recopilar, archivar y analizar newsletters de marcas de **Directos moto**, **Streetwear** y **Técnica** usando la API de **Mail.tm** y GitHub Actions.

---

## Estructura limpia del proyecto

* [`index.html`](index.html) — Visor único (funciona tanto en GitHub Pages como en local) con búsqueda *full-text*, filtro por tipo de campaña y panel de **📊 Analítica**.
* [`fetch_newsletters.py`](fetch_newsletters.py) — Descarga correos desde Mail.tm (con paginación y auto-confirmación de opt-in), clasifica marca/categoría/tipo de campaña y extrae el texto limpio para búsquedas.
* [`server.py`](server.py) — Servidor local ligero (`http://localhost:8000`) con botón **↻ Sync**.
* [`archive/`](archive/) — Repositorio único de newsletters (`email.html` + `meta.json`) e índice [`archive/index.json`](archive/index.json).

---

## Uso rápido

### 1. Descargar o reindexar newsletters
```bash
python3 fetch_newsletters.py
# Solo re-clasificar y reindexar los correos ya archivados:
python3 fetch_newsletters.py --reindex
```

### 2. Abrir el Visor Local
```bash
python3 server.py
```
Abre **[http://localhost:8000](http://localhost:8000)** en tu navegador.
