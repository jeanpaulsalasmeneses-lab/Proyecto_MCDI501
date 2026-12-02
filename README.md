# MCDI501 · Grupo 7 · Riesgo de incumplimiento en tarjetas de crédito

Análisis exploratorio e inferencial del dataset *Default of Credit Card Clients* (Taiwán, 2005; 30.000 clientes; montos en NT$) para el curso MCDI501 Estadística Computacional para la Toma de Decisiones (UNAB).

**Equipo:** Jairo Barraza, Javier Huamani, Jean Paul Salas y Pavel Chávez.
**Docente:** Dr. Jean Paul Maidana González.

## Entregable de la Sumativa 1

| Archivo | Contenido |
| --- | --- |
| `Fase2_Riesgo_Crediticio_UCI_02.ipynb` | Notebook consolidado: calidad de datos, EDA univariado y bivariado (ID1.2), intervalos de confianza (ID1.3) y pruebas de hipótesis (ID1.4). |
| `resultados_consolidado/` | Tablas CSV y figuras PNG que genera el notebook. |
| Informe PDF (máximo 8 páginas) | En preparación. Se agregará a la raíz del repositorio. |

## Estructura

```
Proyecto_MCDI501/
├── Fase2_Riesgo_Crediticio_UCI_02.ipynb   ← entregable
├── resultados_consolidado/                ← salidas del entregable
├── UCI_Credit_Card.csv                    ← única fuente de datos
├── requirements.txt
├── docs/diccionario_datos.md              ← diccionario de datos del equipo
└── anexos/                                ← versiones de trabajo integradas en el consolidado
```

En `anexos/README.md` se explica el origen de cada notebook de trabajo.

## Datos

`UCI_Credit_Card.csv` contiene 30.000 registros y 25 columnas, sin faltantes explícitos ni ID duplicados. Su SHA-256 es `a0f0ab49d6326671d6cd83be5c88dcf18007025fe9a53ecd699119c871176ca1`, y el notebook lo imprime al cargarlo. La ficha de UCI (Yeh, 2016, https://doi.org/10.24432/C55S3H) se usa como referencia de procedencia; no se incorporan datos externos. El significado de cada variable, sus códigos y el tratamiento de los valores especiales están en [`docs/diccionario_datos.md`](docs/diccionario_datos.md).

## Cómo ejecutar

Requiere Python 3.13.

```bash
python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# Linux o macOS:        source .venv/bin/activate
python -m pip install -r requirements.txt
```

1. Abrir la carpeta del repositorio en VS Code, con las extensiones Python y Jupyter.
2. Abrir `Fase2_Riesgo_Crediticio_UCI_02.ipynb` y elegir el kernel de `.venv`.
3. Ejecutar todo (**Run All**). Las salidas se regeneran en `resultados_consolidado/`.

## Alcance

- 14 variables cuantitativas y 10 categóricas (incluida la objetivo); el ID se excluye de los análisis.
- Cuatro IC de medias y un IC de proporción. Dos contrastes (Welch y chi-cuadrado), con tamaños de efecto, supuestos y sensibilidad.
- Las inferencias suponen independencia y representatividad. No implican causalidad ni se generalizan a otros países o períodos.

## Uso de inteligencia artificial

En cumplimiento de las normas de integridad académica de la UNAB, el equipo declara que usó herramientas de IA generativa como apoyo, entre ellas Claude (Anthropic): escritura y depuración de código, revisión de la reproducibilidad, organización del repositorio y redacción. Las herramientas no aportaron datos. El equipo revisó y validó todos los resultados y asume la responsabilidad por el contenido. La declaración completa está en la sección 6.2 del notebook y se incluirá en el informe.

## Flujo de trabajo

Cada cambio se hace en una rama propia y entra a `main` mediante un pull request revisado por el equipo. Los pendientes se registran como issues.
