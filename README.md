# Práctica Profesional Supervisada

**Predicción de irradiancia global horizontal (GHI) a corto plazo mediante Gradient Boosting (XGBoost) sobre datos NSRDB**

López, Matías — Legajo 02670/0
Facultad de Informática · Facultad de Ingeniería · LEICI — Universidad Nacional de La Plata

`Python` · `XGBoost` · `scikit-learn` · `scikit-optimize` · `SHAP` · `pandas` · `NumPy` · `Matplotlib`

---

## El problema

La generación fotovoltaica depende directamente de la irradiancia solar, y anticipar sus
fluctuaciones es necesario para gestionar la estabilidad de la red. El pronóstico enfrenta
dos dinámicas simultáneas: la trayectoria del sol, puramente astronómica y determinista, y
el paso de nubosidad, estocástico y responsable de las caídas repentinas de radiación.

Este trabajo predice la GHI de la próxima hora en pasos de diez minutos —seis horizontes
simultáneos— sobre siete años de datos del NSRDB para La Plata, con resolución de diez
minutos.

---

## Resultados

El modelo se evaluó sobre el período 2023-2024, no utilizado en ninguna etapa de ajuste, y
se contrastó contra un **baseline de persistencia**, la referencia estándar en pronóstico
solar.

![Degradación del error frente al modelo de persistencia](img/degradacion-vs-persistencia.png)

| Horizonte | RMSE (W/m²) | RMSE persistencia | Mejora |
|---|---|---|---|
| t+1 (10 min) | 77,42 | 85,19 | 9,1 % |
| t+2 (20 min) | 91,39 | 106,03 | 13,8 % |
| t+3 (30 min) | 100,43 | 124,43 | 19,3 % |
| t+4 (40 min) | 108,15 | 142,31 | 24,0 % |
| t+5 (50 min) | 113,23 | 159,04 | 28,8 % |
| t+6 (60 min) | 117,54 | 176,27 | 33,3 % |

**Promedio de los seis horizontes:** R² = 0,8845 · MAE = 62,75 W/m² · RMSE = 102,28 W/m²

El modelo supera al baseline en todos los horizontes y la ventaja crece con la distancia
temporal. Entre t+1 y t+6 su error aumenta un 51,8 %, mientras que el de la persistencia
lo hace un 106,9 %: **se degrada a aproximadamente la mitad del ritmo.**

El análisis del error muestra además una distribución fuertemente asimétrica. A diez
minutos la mediana del error absoluto es de 15,13 W/m², menos de un tercio del MAE
agregado, y el 10 % de las observaciones más desfavorables concentra el 41 % del error
total. La descomposición en sesgo y varianza confirma que el modelo no sobreestima ni
subestima de manera sistemática.

---

## Interpretabilidad

![Contribución de las variables según SHAP](img/shap-importancia-variables.png)

El ordenamiento resultante es coherente con la física del problema: domina la irradiancia
medida en el instante de emitir el pronóstico, seguida por la posición del sol en el
instante a predecir, que determina la envolvente máxima alcanzable. El modelo aprendió a
combinar la geometría solar determinista con el estado atmosférico reciente.

---

## Decisiones metodológicas

**Prevención de fuga temporal.** Sólo se admiten como información futura las magnitudes
**astronómicas y de calendario**, computables con anticipación arbitraria a partir de
fecha y coordenadas. Toda variable de origen observacional entra únicamente como pasado o
presente. Esto excluyó deliberadamente a `Clearsky GHI`, que el NSRDB calcula con datos de
reanálisis no disponibles en tiempo real.

**Estrategia directa multi-salida.** Seis regresores independientes, uno por horizonte, en
lugar de reinyectar predicciones de forma recursiva. Evita la acumulación de error a lo
largo de la cadena.

**Selección de ventana por parsimonia.** Se evaluaron cinco ventanas de memoria mediante
validación cruzada temporal, todas sobre el mismo subconjunto de filas para que la
comparación fuera justa.

![Error de validación cruzada según la cantidad de rezagos](img/seleccion-ventana-memoria.png)

Las diferencias resultaron inferiores al 1 % y la curva no es monótona, de modo que las
configuraciones son estadísticamente equivalentes. Se adoptó la de seis rezagos: **78
variables de entrada frente a 414**, con el mismo error.

**Tratamiento de atípicos según su naturaleza.** Siguiendo la clasificación de Fox (1972),
los picos aislados se interpolan y los eventos sostenidos —el paso de un frente de
nubosidad— se conservan, porque son la señal física que el modelo debe aprender.

---

## Contenido del repositorio

| Archivo | Descripción |
|---|---|
| `1 - Informe PPS - Lopez Matias.pdf` | Documento principal (22 págs). Problema, dataset y auditoría, preprocesamiento, marco teórico de XGBoost, implementación y resultados. |
| `2 - Documento de continuidad - Lopez Matias.pdf` | Documento de traspaso (31 págs). Incluye lo anterior más el alcance del trabajo, la guía de reproducción, el mapa del código, las decisiones de diseño, las limitaciones y los cabos sueltos. |
| `Anexo A - Derivacion matematica de XGBoost.ipynb` | Desarrollo completo de las fórmulas: función de pérdida, aproximación de Taylor de segundo orden, valor de salida, Similarity Score, ganancia y poda. |
| `Anexo A2 - XGBoost paso a paso (ejemplo numerico).ipynb` | Recorrido del algoritmo sobre un ejemplo resuelto a mano. |
| `Anexo B - Pipeline completo (ejecutado).ipynb` | Notebook con todas las salidas guardadas: carga, preprocesamiento, selección de ventana, optimización bayesiana, evaluación e interpretabilidad. |
| `Presentacion PPS.pdf` | Diapositivas de la defensa. |

---

## Reproducción

El pipeline (`Anexo B`) se desarrolló sobre Google Colab. Requiere:

1. Instalar `scikit-optimize`, única dependencia no preinstalada.
2. Cargar los archivos CSV anuales del NSRDB en el directorio de trabajo.
3. Ejecutar las celdas en orden.

Las dos etapas costosas son la selección de ventana (120 entrenamientos) y la optimización
bayesiana (540). El modelo final se instancia con hiperparámetros congelados, de modo que
puede reentrenarse sin repetir la búsqueda.

La Sección 11 del documento de continuidad detalla el procedimiento completo.
