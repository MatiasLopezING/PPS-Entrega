# Práctica Profesional Supervisada

**Predicción de irradiancia global horizontal (GHI) a corto plazo mediante Gradient Boosting (XGBoost) sobre datos NSRDB**

López, Matías — Legajo 02670/0
Facultad de Informática · Facultad de Ingeniería · LEICI — Universidad Nacional de La Plata

---

## Contenido

| Archivo | Descripción |
|---|---|
| `1 - Informe PPS - Lopez Matias.pdf` | Documento principal (22 págs). Problema, dataset y auditoría, preprocesamiento, marco teórico de XGBoost, implementación y resultados. |
| `2 - Documento de continuidad - Lopez Matias.pdf` | Documento de traspaso (31 págs). Incluye lo anterior más el alcance del trabajo, la guía de reproducción, el mapa del código, las decisiones de diseño, las limitaciones y los cabos sueltos. |
| `Anexo A - Derivacion matematica de XGBoost.ipynb` | Desarrollo completo de las fórmulas: función de pérdida, aproximación de Taylor de segundo orden, valor de salida, Similarity Score, ganancia y poda. |
| `Anexo A2 - XGBoost paso a paso (ejemplo numerico).ipynb` | Recorrido del algoritmo sobre un ejemplo resuelto a mano. |
| `Anexo B - Pipeline completo (ejecutado).ipynb` | Notebook con todas las salidas guardadas: carga, preprocesamiento, selección de ventana, optimización bayesiana, evaluación e interpretabilidad. |
| `Presentacion PPS.pdf` | Diapositivas de la defensa. |

---

## Resumen del trabajo

Pronóstico de GHI en seis horizontes simultáneos, de 10 a 60 minutos, sobre la serie
histórica del NSRDB para La Plata (2018-2024, resolución de 10 minutos).

**Modelo:** XGBoost multi-salida con estrategia directa, seis regresores independientes.
**Conjunto de prueba:** 2023-2024, no utilizado en ninguna etapa de ajuste.

### Resultados

| Horizonte | RMSE (W/m²) | RMSE persistencia | Mejora |
|---|---|---|---|
| t+1 (10 min) | 77,42 | 85,19 | 9,1 % |
| t+2 (20 min) | 91,39 | 106,03 | 13,8 % |
| t+3 (30 min) | 100,43 | 124,43 | 19,3 % |
| t+4 (40 min) | 108,15 | 142,31 | 24,0 % |
| t+5 (50 min) | 113,23 | 159,04 | 28,8 % |
| t+6 (60 min) | 117,54 | 176,27 | 33,3 % |

**Promedio de los seis horizontes:** R² = 0,8845 · MAE = 62,75 W/m² · RMSE = 102,28 W/m²

El modelo supera al baseline de persistencia en todos los horizontes y se degrada a
aproximadamente la mitad del ritmo que este (51,8 % contra 106,9 % entre t+1 y t+6).

---

## Reproducción

El pipeline (`Anexo B`) se desarrolló sobre Google Colab. Requiere:

1. Instalar `scikit-optimize` (única dependencia no preinstalada).
2. Cargar los archivos CSV anuales del NSRDB en el directorio de trabajo.
3. Ejecutar las celdas en orden.

Las dos etapas costosas son la selección de ventana (120 entrenamientos) y la
optimización bayesiana (540). El modelo final se instancia con hiperparámetros
congelados, de modo que puede reentrenarse sin repetir la búsqueda.

La Sección 11 del documento de continuidad detalla el procedimiento completo.
