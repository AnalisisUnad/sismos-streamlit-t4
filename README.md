# Sismos en perspectiva

Tablero del curso **Programación para el Análisis de Datos (203008069)**, UNAD, grupo 46.  
**Autor académico:** Wilson Javier Melo Higuera. **Fecha:** diciembre de 2026.

El tablero comunica el análisis exploratorio de la Tarea 3 del catálogo *Significant Earthquakes, 1965–2016*. La fuente, U.S. Geological Survey / National Earthquake Information Center y Kaggle, contiene 23.412 registros con tipo de evento, magnitud, profundidad y otros atributos instrumentales. Se conserva el catálogo completo, sin muestrear para las estadísticas ni para la prueba de Welch.

Los filtros de tipo y magnitud actualizan las métricas, la tabla y los gráficos. Las vistas comparan cuántos registros hay por tipo y año, la profundidad y los conteos de estaciones empleados para calcular magnitud y profundidad. La tarjeta de Welch conserva el contraste del catálogo completo, de modo que el contexto de esa prueba no cambia al mover un filtro.

**[Abrir el tablero en Streamlit Community Cloud](https://sismos-unad-t4.streamlit.app/)**

![Captura del tablero funcionando](captura_dashboard.png)

## Lectura de los resultados

- Los terremotos representan 23.232 de los 23.412 registros del catálogo.
- La mitad de las profundidades es de 33 km o menos, aunque el catálogo incluye eventos a profundidades mucho mayores.
- El contraste entre magnitud media de terremotos y explosiones nucleares obtiene p = 0,118677. No prueba igualdad entre grupos.
- Las dos mediciones tienden a emplear más estaciones al mismo tiempo en los registros con ambas variables. Esto no demuestra causalidad.
- El número de registros por año no mide por sí solo cambios en sismicidad o riesgo: también importa la cobertura de observación.

## Archivos

- `app.py`: aplicación principal y lógica de filtros.
- `database.csv`: catálogo original empleado en la Tarea 3.
- `requirements.txt`: dependencias verificadas.
- `captura_dashboard.png`: evidencia de ejecución en el navegador.

## Ejecución local

1. Descargar o clonar el repositorio y abrir una terminal en su carpeta. Usar Python 3.12.
2. Crear y activar un entorno virtual con `python -m venv .venv`.
3. Instalar las dependencias: `python -m pip install -r requirements.txt`.
4. Ejecutar `python -m streamlit run app.py` y abrir la dirección local que aparece en la terminal.

Fuente original: [Significant Earthquakes, 1965–2016 (USGS, Kaggle)](https://www.kaggle.com/datasets/usgs/earthquake-database). La aplicación resume un catálogo histórico; no genera pronósticos sísmicos.
