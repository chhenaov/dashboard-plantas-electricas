# ⚡ ¿Cómo se produce la electricidad en el mundo? — Dashboard interactivo

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://plantas-electricas-chhenaov.streamlit.app)

**Dashboard publicado:** https://plantas-electricas-chhenaov.streamlit.app

## Descripción del proyecto

Este proyecto convierte en un dashboard interactivo el análisis exploratorio de datos (EDA) realizado en la Tarea 3 del curso *Programación para el análisis de datos* de la UNAD. No es un análisis nuevo: usa los mismos datos y llega a las mismas conclusiones, pero las presenta para un tomador de decisiones o profesional no especializado en datos.

El dataset es la **Global Power Plant Database v1.3.0** del World Resources Institute (WRI): 34.936 centrales eléctricas de 167 países, con su tecnología (solar, hidráulica, eólica, gas, carbón, nuclear, etc.), potencia instalada en MW, ubicación, año de puesta en operación y generación anual. Se eligió porque es la base abierta más completa del parque eléctrico mundial, tiene georreferencia y variación temporal, y se relaciona con mi formación en ingeniería electrónica y mi interés en los sistemas de generación.

El dashboard permite filtrar por tecnología, país, tamaño de la planta y año de operación. Tiene cuatro secciones: **Exploración de datos** (métricas y tabla filtrable), **Visualizaciones** (cinco gráficos de la Tarea 3 que se actualizan con los filtros), **Validación estadística** (prueba t de Welch carbón contra gas, explicada en lenguaje sencillo) y **Hallazgos** (narrativa para audiencia no técnica).

## Captura de pantalla

![Exploración de datos](capturas/1_exploracion.png)

![Visualizaciones](capturas/2_visualizaciones.png)

![Hallazgos](capturas/4_hallazgos.png)

## Hallazgos principales

1. **Pocas plantas gigantes concentran la potencia.** Las plantas de 1.000 MW o más son el 4,6 % del total y reúnen el 53,8 % de la potencia; las menores de 20 MW son el 52,3 % y apenas aportan el 2 %.
2. **La tecnología define el tamaño.** Una planta de carbón promedio (844 MW) es 2,3 veces más grande que una de gas (373 MW); la diferencia es estadísticamente significativa (t de Welch = 23,0; p < 0,001).
3. **Más potencia no implica la misma producción.** El factor de planta mediano va de 85 % en nuclear a 19 % en solar: con el mismo tamaño, una nuclear produce unas cuatro veces más.
4. **El carbón domina la potencia acumulada** (≈ 1.717 GW, impulsado por China), aunque la entrada de carbón nuevo cae desde 2016 y en 2019 la eólica fue la tecnología que más potencia nueva sumó.
5. **Los datos tienen vacíos:** el 50 % de las plantas no tiene año de operación, el 72–82 % no reporta generación real y EE. UU. aporta el 28 % de los registros.

## Estructura del repositorio

```
├── app.py                              # Código del dashboard (Streamlit)
├── global_power_plant_database.csv     # Dataset (WRI, v1.3.0, ~12 MB)
├── requirements.txt                    # Librerías necesarias
├── capturas/                           # Capturas de pantalla del dashboard
└── README.md
```

## Instalación y ejecución local

1. Instalar Python 3.10 o superior.
2. Clonar el repositorio:
   ```bash
   git clone https://github.com/chhenaov/dashboard-plantas-electricas.git
   cd dashboard-plantas-electricas
   ```
3. (Opcional) Crear y activar un entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```
4. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
5. Ejecutar el dashboard:
   ```bash
   streamlit run app.py
   ```
6. Abrir en el navegador `http://localhost:8501`.

El dataset está incluido en el repositorio. Si se quiere descargar de nuevo desde la fuente original: <https://github.com/wri/global-power-plant-database> (archivo `output_database/global_power_plant_database.csv`).

## Fuente de datos

Global Energy Observatory, Google, KTH Royal Institute of Technology in Stockholm, Enipedia y World Resources Institute. (2021). *Global Power Plant Database* (versión 1.3.0) [Conjunto de datos]. https://github.com/wri/global-power-plant-database

## Autor

**Carlos Hernando Henao Vargas** — Grupo 13
Curso: Programación para el análisis de datos (203008069)
Especialización en Ciencia de Datos — Universidad Nacional Abierta y a Distancia (UNAD)
Diciembre de 2026
