# MCDI501 – Fase 2 | Riesgo crediticio UCI

Trabajo de análisis descriptivo e inferencial del archivo `UCI_Credit_Card.csv`. La ficha [UCI](https://doi.org/10.24432/C55S3H) se usa exclusivamente como diccionario y referencia de procedencia. No se incorporan datos externos.

## Contenido

- `Fase2_Riesgo_Crediticio_UCI.ipynb`: notebook ejecutado, con código, tablas, figuras y explicaciones.
- `UCI_Credit_Card.csv`: CSV original proporcionado por el equipo.
- `Informe_Fase2_Riesgo_Crediticio_UCI.pdf`: informe técnico de ocho páginas, con campos de portada pendientes.
- `resultados/`: tablas CSV y figuras PNG generadas por el notebook.
- `requirements.txt`: dependencias del entorno probado.
- `generar_informe.py`: fuente de la versión PDF, permite completar portada y URL. Los textos interpretativos corresponden al CSV original; si se modifica el dataset, revisar también la narrativa antes de regenerar.

## Ejecutar con VS Code o Jupyter

1. Descomprimir este ZIP en una carpeta propia. Abrir esa carpeta en VS Code. Instalar las extensiones Python y Jupyter si aún no están instaladas.
2. En la terminal de la carpeta, crear un entorno con Python 3.13 (versión probada): `python -m venv .venv`.
3. Activar el entorno en Windows PowerShell: `.\.venv\Scripts\Activate.ps1` (o elegir el intérprete `.venv` en VS Code). Instalar: `python -m pip install -r requirements.txt`.
4. Abrir `Fase2_Riesgo_Crediticio_UCI.ipynb`, elegir el kernel del entorno y ejecutar **Run All / Ejecutar todo**. Mantener el CSV en la misma carpeta. Las salidas se guardan en `resultados/`.
5. Crear el repositorio del grupo en GitHub y subir los archivos. Verificar que el evaluador pueda acceder. Si se publica el CSV, mantener la atribución original de UCI y verificar sus condiciones de reutilización.
6. Completar la portada con el comando siguiente, reemplazando los textos y la URL por los reales (ejemplo de sintaxis, no un repositorio existente):

```powershell
python generar_informe.py --integrantes "Nombre 1; Nombre 2; Nombre 3" --docente "Nombre docente" --fecha "DD/MM/AAAA" --github "https://github.com/USUARIO/REPOSITORIO"
```

El script utiliza las fuentes DejaVu Sans de la instalación de Matplotlib; genera el PDF en la misma carpeta. Revisar que el informe conserve ocho páginas y que el enlace sea correcto, y subir el PDF actualizado al repositorio si corresponde.

## Publicación con GitHub

Puede hacerse desde la interfaz web del repositorio (Add file > Upload files) o desde Source Control en VS Code. No se ha creado un repositorio en nombre del equipo. No usar la URL de ejemplo como enlace de entrega.

## Controles y alcance

- 30.000 registros; 25 columnas; 0 faltantes explícitos y 0 ID duplicados.
- 14 variables cuantitativas; 10 categóricas (incluido objetivo); identificador excluido de los análisis.
- Cuatro IC de medias y un IC de proporción; dos contrastes (Welch y chi-cuadrado) con tamaños de efecto y comprobación de supuestos.
- Inferencias condicionales al supuesto de independencia y representatividad; no implican causalidad ni generalización a otros países o períodos.
