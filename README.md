<div align="center">

<h1>Pronóstico de irradiancia solar a corto plazo ☀️📈</h1>

<p><b>Predicción de irradiancia global horizontal (GHI) a 10–60 minutos mediante Gradient Boosting multi-salida sobre siete años de datos NSRDB de La Plata.</b></p>

<p><i>Práctica Profesional Supervisada — LEICI (UNLP-CONICET)<br/>Ingeniería en Computación · Facultad de Ingeniería y Facultad de Informática, UNLP</i></p>

<p>
<a href="https://www.python.org/"><img alt="Python 3" src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white"></a>
<a href="https://xgboost.readthedocs.io/"><img alt="XGBoost" src="https://img.shields.io/badge/XGBoost-multi--salida-137CBD"></a>
<a href="https://scikit-learn.org/"><img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-%E2%89%A51.0-F7931E?logo=scikitlearn&logoColor=white"></a>
<a href="https://scikit-optimize.github.io/"><img alt="scikit-optimize" src="https://img.shields.io/badge/scikit--optimize-optimizaci%C3%B3n%20bayesiana-6A2CDB"></a>
<a href="https://shap.readthedocs.io/"><img alt="SHAP" src="https://img.shields.io/badge/SHAP-interpretabilidad-FF4B4B"></a>
<a href="https://nsrdb.nrel.gov/"><img alt="Datos NSRDB" src="https://img.shields.io/badge/datos-NSRDB%20(NREL)-2E7D32"></a>
<a href="https://colab.research.google.com/"><img alt="Google Colab" src="https://img.shields.io/badge/Google%20Colab-ejecutado-F9AB00?logo=googlecolab&logoColor=white"></a>
<a href="1 - Informe PPS - Lopez Matias.pdf"><img alt="Informe 24 páginas" src="https://img.shields.io/badge/informe-24%20p%C3%A1ginas-111111"></a>
<a href="2 - Documento de continuidad - Lopez Matias.pdf"><img alt="Traspaso 32 páginas" src="https://img.shields.io/badge/traspaso-32%20p%C3%A1ginas-111111"></a>
</p>

<p><b>R² = 0,8845</b> · <b>MAE = 62,75 W/m²</b> · <b>RMSE = 102,28 W/m²</b><br/>
Supera al baseline de persistencia en los seis horizontes: de <b>9,1 %</b> a 10 minutos a <b>33,3 %</b> a 60.</p>

</div>

---

## 📋 Tabla de contenidos

- [Por dónde empezar](#-por-dónde-empezar)
- [El problema](#-el-problema)
- [El pipeline](#-el-pipeline)
- [Resultados](#-resultados)
- [Interpretabilidad](#-interpretabilidad)
- [Decisiones metodológicas](#-decisiones-metodológicas)
- [Contenido del repositorio](#-contenido-del-repositorio)
- [Reproducción](#-reproducción)

---

## 🧭 Por dónde empezar

| Si te interesa... | Abrí esto | Tiempo |
|---|---|---|
| **Los resultados, nada más** | La sección [Resultados](#-resultados), acá abajo | 2 minutos |
| **Cómo se construyó** | `1 - Informe PPS` (24 págs.) | 20 minutos |
| **La matemática de XGBoost** | `Anexo A` — derivación completa: pérdida, Taylor de segundo orden, Similarity Score, ganancia y poda | 30 minutos |
| **Ver el algoritmo a mano** | `Anexo A2` — un ejemplo numérico resuelto paso a paso | 15 minutos |
| **Correr el pipeline** | `Anexo B` — notebook con todas las salidas guardadas | — |
| **Retomar el trabajo** | `2 - Documento de continuidad` (32 págs.): guía de reproducción, mapa del código, limitaciones y cabos sueltos | 40 minutos |

---

## 🌥️ El problema

La generación fotovoltaica depende directamente de la irradiancia solar, y anticipar sus
fluctuaciones es necesario para gestionar la estabilidad de la red. El pronóstico enfrenta
dos dinámicas simultáneas: la trayectoria del sol, puramente astronómica y determinista, y
el paso de nubosidad, estocástico y responsable de las caídas repentinas de radiación.

Este trabajo predice la GHI de la próxima hora en pasos de diez minutos —seis horizontes
simultáneos— sobre siete años de datos del NSRDB para La Plata, con resolución de diez
minutos.

---

## 🏗️ El pipeline

```mermaid
flowchart LR
    A["**NSRDB**<br/>7 años · 10 min<br/>La Plata"] --> B["**Auditoría y preprocesamiento**<br/>atípicos según Fox (1972)"]
    B --> C["**Ingeniería de atributos**<br/>sin fuga temporal<br/>414 → 78 variables"]
    C --> D["**Optimización bayesiana**<br/>540 entrenamientos"]
    D --> E["**6 regresores XGBoost**<br/>t+1 … t+6<br/>estrategia directa"]
    E --> F["**Evaluación**<br/>2023-2024 retenido<br/>vs persistencia"]
    E --> G["**SHAP**<br/>contraste con la física"]
```

Las dos etapas costosas son la selección de ventana (120 entrenamientos) y la optimización
bayesiana (540). El modelo final queda con hiperparámetros congelados, así que se reentrena
sin repetir la búsqueda.

---

## 📊 Resultados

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

**Sobre el conjunto de prueba:** R² promedio = 0,8845 · MAE promedio = 62,75 W/m² · RMSE agregado = 102,28 W/m² (raíz de la media de los errores cuadráticos de los seis horizontes; el promedio de los seis RMSE individuales es 101,36)

El modelo supera al baseline en todos los horizontes y la ventaja crece con la distancia
temporal. Entre t+1 y t+6 su error aumenta un 51,8 %, mientras que el de la persistencia
lo hace un 106,9 %: **se degrada a aproximadamente la mitad del ritmo.**

El análisis del error muestra además una distribución fuertemente asimétrica. A diez
minutos la mediana del error absoluto es de 15,13 W/m², menos de un tercio del MAE
agregado, y el 10 % de las observaciones más desfavorables concentra el 41 % del error
total. La descomposición en sesgo y varianza confirma que el modelo no sobreestima ni
subestima de manera sistemática.

---

## 🔍 Interpretabilidad

![Contribución de las variables según SHAP](img/shap-importancia-variables.png)

El ordenamiento resultante es coherente con la física del problema: domina la irradiancia
medida en el instante de emitir el pronóstico, seguida por la posición del sol en el
instante a predecir, que determina la envolvente máxima alcanzable. El modelo aprendió a
combinar la geometría solar determinista con el estado atmosférico reciente.

---

## 🧪 Decisiones metodológicas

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

Ese subconjunto común, sin embargo, es el que sobrevive a la ventana de 48 rezagos: 24.602
filas, el 15,7 % del conjunto diurno, con 768 jornadas invernales eliminadas por completo.
Repetida la comparación con ancla en 12 rezagos —113.494 filas, los doce meses
representados— las tres configuraciones siguen separadas por menos del 1 %, de modo que la
elección se sostiene.

**Dimensionalidad.** Una ablación guiada por SHAP muestra que diez de las 78 variables
igualan el desempeño del modelo completo dentro de un 0,1 %.

**Tratamiento de atípicos según su naturaleza.** Las variables radiométricas se conservan
íntegras: el NSRDB no mide en tierra, de modo que no hay fallos de sensor que filtrar, y sus
transitorios de alta frecuencia son nubosidad, es decir, la señal que el modelo debe
aprender. Sobre las meteorológicas y las de cielo despejado se aplica la clasificación de
Fox (1972): los picos aislados se interpolan y los eventos sostenidos se conservan.

---

## 📁 Contenido del repositorio

| Archivo | Descripción |
|---|---|
| `1 - Informe PPS - Lopez Matias.pdf` | Documento principal (24 págs). Problema, dataset y auditoría, preprocesamiento, marco teórico de XGBoost, implementación y resultados. |
| `2 - Documento de continuidad - Lopez Matias.pdf` | Documento de traspaso (32 págs). Incluye lo anterior más el alcance del trabajo, la guía de reproducción, el mapa del código, las decisiones de diseño, las limitaciones y los cabos sueltos. |
| `Anexo A - Derivacion matematica de XGBoost.ipynb` | Desarrollo completo de las fórmulas: función de pérdida, aproximación de Taylor de segundo orden, valor de salida, Similarity Score, ganancia y poda. |
| `Anexo A2 - XGBoost paso a paso (ejemplo numerico).ipynb` | Recorrido del algoritmo sobre un ejemplo resuelto a mano. |
| `Anexo B - Pipeline completo (ejecutado).ipynb` | Notebook con todas las salidas guardadas: carga, preprocesamiento, selección de ventana, optimización bayesiana, evaluación e interpretabilidad. |
| `Presentacion PPS.pdf` | Diapositivas de la defensa. |

---

## ▶️ Reproducción

El pipeline (`Anexo B`) se desarrolló sobre Google Colab. Requiere:

1. Instalar `scikit-optimize`, única dependencia no preinstalada.
2. Cargar los archivos CSV anuales del NSRDB en el directorio de trabajo.
3. Ejecutar las celdas en orden.

Los datos son públicos y se descargan desde el [visor del NSRDB](https://nsrdb.nrel.gov/)
seleccionando el punto de grilla correspondiente a La Plata y la resolución de diez
minutos.

La Sección 11 del documento de continuidad detalla el procedimiento completo.
