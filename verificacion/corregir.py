# -*- coding: utf-8 -*-
"""Aplica sobre el informe de la PPS las correcciones que corresponden a las
marcas del PDF revisado, mas cuatro numeros o afirmaciones que no resistian
verificacion. Criterio: decir el hecho y el dato una sola vez."""
import copy, shutil, zipfile, os
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table

SRC, DST = 'informe.docx', '1 - Informe PPS - Lopez Matias.docx'
shutil.copy(SRC, DST)
doc = Document(DST)
P = list(doc.paragraphs)
cambios = []

def set_text(i, texto, etiqueta):
    p = P[i]; assert len(p.runs) == 1, f'par {i}: {len(p.runs)} runs'
    p.runs[0].text = texto; cambios.append(etiqueta)

def replace_in(i, old, new, etiqueta):
    ok = False
    for r in P[i].runs:
        if old in r.text:
            r.text = r.text.replace(old, new); ok = True
    assert ok, f'no encontre {old!r} en par {i}'
    cambios.append(etiqueta)

def nuevo_parrafo(despues_de, texto, modelo):
    el = copy.deepcopy(modelo._p); despues_de.addnext(el)
    np_ = Paragraph(el, modelo._parent)
    for r in np_.runs[1:]:
        r._r.getparent().remove(r._r)
    np_.runs[0].text = texto
    return el

def nuevo_epigrafe(despues_de, bold, resto, modelo):
    el = copy.deepcopy(modelo._p); despues_de.addnext(el)
    np_ = Paragraph(el, modelo._parent)
    for r in np_.runs[2:]:
        r._r.getparent().remove(r._r)
    np_.runs[0].text = bold; np_.runs[1].text = resto
    return el

def separador(despues_de, modelo):
    el = copy.deepcopy(modelo._p); despues_de.addnext(el); return el

def nueva_tabla(despues_de, encabezado, filas, modelo_tbl):
    tbl = copy.deepcopy(modelo_tbl); despues_de.addnext(tbl)
    t = Table(tbl, modelo_tbl.getparent())
    objetivo = len(filas) + 1
    while len(t.rows) > objetivo: tbl.remove(t.rows[-1]._tr)
    while len(t.rows) < objetivo: tbl.append(copy.deepcopy(t.rows[-1]._tr))
    for fila, valores in zip(t.rows, [encabezado] + filas):
        for celda, valor in zip(fila.cells, valores):
            par = celda.paragraphs[0]
            for extra in celda.paragraphs[1:]: extra._p.getparent().remove(extra._p)
            if not par.runs: par.add_run('')
            for r in par.runs[1:]: r._r.getparent().remove(r._r)
            par.runs[0].text = valor
    return tbl

# ── pag. 2 — tachado de "precisión", nota "exactitud" ──────────────────
replace_in(11, 'con precisión', 'con exactitud', 'p2  precisión -> exactitud')

# ── pag. 3 — resaltado + "ojo!!!": la convencion del NSRDB va primero ──
set_text(28,
 'Durante la auditoría del dataset se verificó el rango de la variable Solar Zenith Angle, cuyos '
 'valores extremos observados fueron 11,48° como mínimo y 168,49° como máximo. Los valores '
 'superiores a 90° no constituyen una anomalía: el NSRDB reporta el ángulo cenital geométrico de '
 'manera continua a lo largo de las veinticuatro horas y no lo trunca en el horizonte, de modo '
 'que las horas nocturnas quedan registradas con el sol por debajo de él. La verificación '
 'consistió, en consecuencia, en contrastar ambos extremos contra los que corresponden a la '
 'latitud del sitio.',
 'p3  reordenado: la convencion antes que la aparente anomalia')
set_text(29,
 'El ángulo cenital solar se mide desde la vertical del lugar de observación: 0° indica que el '
 'sol está en el cenit y 90° que está sobre el horizonte. Los valores comprendidos entre 90° y '
 '180° corresponden, por lo tanto, al período nocturno.',
 'p3  parrafo siguiente ajustado para no repetir')

# ── pag. 5 — caret "de datos" y la coma sobre la "Y" ───────────────────
replace_in(44, 'el volumen del conjunto a menos', 'el volumen del conjunto de datos a menos',
           'p5  "del conjunto" -> "del conjunto de datos"')
replace_in(44, 'produce la nubosidad. Y evita', 'produce la nubosidad, y evita',
           'p5  ". Y evita" -> ", y evita"')

# ── epigrafe de la Tabla 3: el total no coincide con los CSV ───────────
replace_in(53, '196.940', '196.944', 'Tabla 3  196.940 -> 196.944')

# ── pag. 7 y 8 — circulos sobre -492,50 y los ceros, punto rojo sobre
#    "medición real" en la Figura 3, y "por qué sería un outlier?" ──────
set_text(59,
 'El análisis exploratorio con límites de Tukey permite dimensionar la dispersión de cada '
 'variable antes de decidir su tratamiento. Se observa que la DHI concentra la mayor cantidad de '
 'valores fuera de rango, comportamiento esperable en la componente difusa, que responde de modo '
 'directo y abrupto al paso de nubosidad. El criterio, sin embargo, es puramente distribucional: '
 'no distingue entre error de medición y evento físico, y tampoco incorpora los límites físicos '
 'de cada magnitud.',
 'p7  parrafo de Tukey reescrito')

for etiqueta, texto in [
 ('p7  parrafo nuevo: los controles fisicos y por que dan cero',
  'Corresponde entonces juzgarla con criterios físicos. Se aplicaron tres: el máximo de '
  'irradiancia alcanzable en cada instante según la posición del sol, la consistencia entre las '
  'tres componentes establecida por la Ecuación 1, y el índice de claridad kt = GHI / Clearsky '
  'GHI. Ninguno registra una sola violación: el cociente entre la GHI y la suma de sus '
  'componentes tiene mediana 1,00000 y se aparta más de un 2 % en 7 de 148.792 registros, y no '
  'hay ningún kt mayor que la unidad. El resultado no acredita calidad sino construcción, porque '
  'el NSRDB no mide: las tres componentes son salidas del mismo modelo y están ligadas por la '
  'relación que el segundo control verifica. En los 84.362 registros clasificados como cielo '
  'despejado la GHI coincide exactamente con la de cielo despejado, coincidencia que alcanza al '
  '57,69 % del conjunto diurno.'),
 ('p7  parrafo nuevo: por que el limite de la GHI cae en -492,50',
  'El caso de la GHI lo expone con nitidez. Su límite inferior cae en −492,50 W/m², imposible '
  'para una magnitud no negativa cuyo mínimo observado es de 3 W/m². Es una consecuencia '
  'aritmética de la regla: el bigote se ubica en Q₁ − 1,5·IQR, equivalente a 2,7 desvíos estándar '
  'por debajo del primer cuartil, y la GHI diurna tiene un desvío de 294,7 W/m² frente a una '
  'media de 465,1 W/m². Un umbral situado fuera del dominio de la variable no puede señalar nada, '
  'de modo que los ceros de la Tabla 4 no indican ausencia de anomalías sino que el criterio no '
  'llegó a evaluarla. Por exceso ocurre lo mismo: el límite es la constante 1391,50 W/m², '
  'mientras que el máximo físicamente alcanzable depende del ángulo cenital y varía entre 343 y '
  '2167 W/m² a lo largo del conjunto. La forma de la distribución lo confirma: con una curtosis '
  'de −0,90 la GHI diurna carece de colas, porque ocupa casi todo el rango que la geometría solar '
  'le permite.')]:
    nuevo_parrafo(P[59]._p, texto, P[59]); cambios.append(etiqueta)

set_text(60,
 'Siguiendo la clasificación introducida por Fox (1972), los valores que un detector señala en '
 'una serie temporal se dividen en dos categorías con tratamientos opuestos. Los outliers '
 'aditivos (AO) son perturbaciones exógenas que afectan una única observación en el instante t, '
 'actuando como ruido impulsivo que no altera la dinámica subyacente del sistema; su origen '
 'típico, en series de origen instrumental, son fallos transitorios de hardware o errores de '
 'transmisión, y corresponde filtrarlos. Los outliers innovacionales (IO) son perturbaciones cuyo '
 'efecto se propaga a las observaciones futuras a través de la memoria del proceso. La '
 'denominación proviene de Fox y describe lo que el detector marca, no una anomalía del dato: en '
 'irradiancia solar estas marcas corresponden a cambios reales del estado del sistema —la '
 'atenuación sostenida que produce el paso de un frente de nubosidad— es decir, a la señal física '
 'que el modelo debe aprender a predecir, y por eso no se los corrige.',
 'p7  definicion de outlier innovacional reescrita')

replace_in(62, 'dimensionar la dispersión y la presencia de valores atípicos previamente al tratamiento.',
 'dimensionar la dispersión de cada una previamente al tratamiento. Todas las series provienen '
 'del modelo PSM del NSRDB; ninguna constituye una medición en tierra.',
 'Figura 3  epigrafe ajustado')

set_text(70,
 'El tratamiento se aplicó exclusivamente a las variables meteorológicas y de cielo despejado. '
 'Las radiométricas GHI, DNI y DHI se conservaron íntegras: sin instrumento no hay fallos de '
 'sensor que filtrar, y sus transitorios de alta frecuencia son nubosidad, es decir, la señal que '
 'el modelo debe aprender. Los artefactos que el producto sí introduce —errores de clasificación '
 'de nubosidad o transiciones entre satélites— se manifiestan en las series derivadas del modelo '
 'de cielo despejado, que son las que el procedimiento corrige.',
 '3.3  cierre: por que las radiometricas quedan intactas')

# ── 3.4 — Cloud Type: justificacion tecnica, verificada ────────────────
set_text(72,
 'Se descartó la variable Cloud Type del conjunto de entrada. Su aporte al pronóstico resulta '
 'marginal: incorporarla al modelo final mejora el RMSE sobre el conjunto de prueba en un 1,1 %, '
 'de 102,28 a 101,12 W/m², una diferencia del mismo orden que las que la Sección 6.1 clasifica '
 'dentro del ruido estadístico. La información que aporta ya está contenida, en buena medida, en '
 'los rezagos de GHI, DNI y DHI. Se identifica su incorporación como línea de trabajo futuro.',
 '3.4  Cloud Type: aporte marginal, en lenguaje llano')

set_text(73,
 'También se verificaron los límites físicos de las variables meteorológicas y radiométricas: que '
 'la Humedad Relativa no superara el 100 % y que la irradiancia no excediera al modelo de cielo '
 'despejado correspondiente. Ninguno de los dos controles detectó violaciones en los 368.208 '
 'registros. Alimentar el modelo con variables que respetan estrictamente sus límites físicos '
 'evita que aprenda relaciones espurias derivadas de artefactos del proceso de generación de los '
 'datos.',
 '3.4  consistencia fisica: verificacion con su resultado')

# ── pag. 11 — resaltado de "incorpora la nueva medición" ───────────────
replace_in(90, 'se incorpora la nueva medición', 'se incorpora el dato más reciente de la serie',
           'p11  "la nueva medición" -> "el dato más reciente de la serie"')
replace_in(90, 'empleando siempre el dato medido', 'empleando siempre el valor disponible',
           'p11  "el dato medido" -> "el valor disponible"')

# ── pag. 11 — resaltado del aislamiento diario ─────────────────────────
set_text(91,
 'La serie se transformó a formato supervisado aislando cada jornada. Los rezagos se construyen '
 'exclusivamente dentro del mismo día, de modo que ninguna observación de la mañana toma como '
 'referencia valores del atardecer previo. Este aislamiento tiene como contrapartida el descarte '
 'de las filas iniciales y finales de cada jornada, que carecen de historia suficiente o de '
 'futuro a predecir: con la ventana de seis rezagos finalmente adoptada son once filas por '
 'jornada, 28.127 registros sobre las 2.557 jornadas del período, el 17,9 % del conjunto diurno. '
 'El costo crece de forma lineal con el tamaño de la ventana y condiciona el procedimiento de la '
 'Sección 6.1.',
 'p11  cuantificado el costo del aislamiento diario')

# ── pag. 12 — "un poco mucho" sobre las 78 variables ───────────────────
set_text(101,
 'Se destinó el 80 % inicial de la serie (2018 a 2023) al entrenamiento y el 20 % final '
 '(2023 a 2024) a la prueba. Tras la construcción de las matrices supervisadas, y una vez '
 'descartadas las filas de borde de cada jornada, el conjunto resultante comprende 102.906 '
 'muestras de entrenamiento y 25.930 de prueba, con 78 variables de entrada y 6 salidas. Esas 78 '
 'entradas son 48 rezagos —ocho variables observacionales en seis instantes consecutivos— y 30 '
 'términos de información futura —cinco magnitudes astronómicas y de calendario en los seis '
 'horizontes—, de modo que la dimensionalidad proviene de la replicación temporal y no de la '
 'cantidad de variables físicas, que son trece. La relación resultante es de unas 1.320 muestras '
 'de entrenamiento por variable de entrada.',
 'p12  descompuestas las 78 variables')

# ── pag. 16 — "relacionado con lo anteriormente marcado" ───────────────
nuevo_parrafo(P[153]._p,
 'Ese resguardo vuelve justa la comparación, pero tiene un costo. La ventana de 48 rezagos exige '
 '53 registros por jornada y las jornadas invernales reúnen apenas 46, de modo que el subconjunto '
 'común se reduce a 24.602 filas, el 15,7 % del conjunto diurno, y 768 de las 2.557 jornadas '
 'desaparecen por completo. El 89,4 % de los registros restantes cae entre octubre y marzo, sin '
 'ninguno de mayo, junio ni julio. Los valores de la Tabla 9 corresponden entonces a una muestra '
 'sesgada hacia el verano y no son comparables con los de la Sección 7.',
 P[153])
cambios.append('p16  parrafo nuevo: costo y sesgo estacional del subconjunto comun')

# ── pag. 17 — resaltado de "6 rezagos requiere 78" ─────────────────────
set_text(158,
 'Las diferencias entre configuraciones resultan inferiores al 1 % y la curva no presenta un '
 'comportamiento monótono, lo que indica que se encuentran dentro del margen de ruido '
 'estadístico: entre la ventana de 6 rezagos y la de 12 la diferencia es de apenas 0,01 W/m². '
 'Todas las ventanas iguales o superiores a 6 rezagos son estadísticamente equivalentes.',
 'p17  "supera a la de 12" -> "la diferencia es de 0,01 W/m2"')
set_text(159,
 'El criterio de desempate adoptado fue la parsimonia. La ventana de 6 rezagos requiere 78 '
 'variables de entrada frente a las 126 de la ventana de 12 y las 414 de la de 48 —una reducción '
 'de la dimensionalidad en un factor superior a cinco respecto de esta última— sin pérdida '
 'apreciable de exactitud. Eso se traduce en menor consumo de memoria, menor tiempo de '
 'entrenamiento, menor riesgo de sobreajuste y mayor interpretabilidad. El resultado admite '
 'además una lectura física: el pronóstico de la GHI en la próxima hora depende del estado de la '
 'nubosidad en los minutos inmediatamente anteriores, y no de la evolución registrada varias '
 'horas atrás. La Sección 7.3 verifica, mediante una ablación guiada por los valores SHAP, '
 'cuántas de esas 78 variables resultan efectivamente necesarias.',
 'p17  parsimonia: exactitud, las 126 de k=12 y remision a la ablacion')

ancla = nuevo_parrafo(P[158]._p,
 'Para comprobar que esa equivalencia no es un artefacto del sesgo señalado, el procedimiento se '
 'repitió tomando como ancla la ventana de 12 rezagos, que no elimina ninguna de las 2.557 '
 'jornadas. El subconjunto común asciende a 113.494 filas, con los doce meses representados y un '
 'reparto de 59,9 % entre octubre y marzo contra 40,1 % entre abril y septiembre.',
 P[158])
ancla = nuevo_epigrafe(ancla, 'Tabla 10. ',
 'Selección de la ventana de memoria sobre el subconjunto común que no elimina jornadas '
 '(ancla k = 12). El RMSE de validación cruzada corresponde al promedio de los seis horizontes '
 'sobre los cuatro pliegues temporales.', P[156])
ancla = nueva_tabla(ancla,
 ['Rezagos (k)', 'Variables de entrada', 'RMSE CV (W/m²)', 'Diferencia vs. k = 12'],
 [['3', '54', '99,63', '+0,78 %'],
  ['6 (adoptado)', '78', '99,17', '+0,31 %'],
  ['12', '126', '98,86', '—']], doc.tables[8]._tbl)
ancla = separador(ancla, P[157])
nuevo_parrafo(ancla,
 'El nivel de error se desplaza de los 79 W/m² de la Tabla 9 a los 99 W/m² de la Tabla 10, lo que '
 'confirma que la cifra anterior estaba determinada por la composición estival del subconjunto. '
 'La conclusión sobre la ventana se mantiene —las tres configuraciones siguen separadas por menos '
 'del 1 %— aunque el ordenamiento se invierte y la de 12 rezagos pasa a ser la de menor error, '
 'por 0,31 W/m² sobre la de 6.',
 P[158])
cambios.append('p17  parrafos nuevos + Tabla 10: seleccion de ventana sin sesgo estacional')

# ── 7.1 — el 102,28 es el RMSE agregado, no el promedio ────────────────
set_text(183,
 'Considerando los seis horizontes en conjunto, el modelo alcanza un R² promedio de 0,8845, un '
 'MAE promedio de 62,75 W/m² y un RMSE agregado de 102,28 W/m² sobre el conjunto de prueba, '
 'calculado como raíz de la media de los errores cuadráticos de los seis horizontes; el promedio '
 'aritmético de los valores individuales de la Tabla 12 es de 101,36 W/m².',
 '7.1  distinguido el RMSE agregado del promedio de los seis')

# ── 7.3 — ablacion por SHAP ────────────────────────────────────────────
ancla = nuevo_parrafo(P[198]._p,
 'El mismo ordenamiento permite responder de manera cuantitativa a la cuestión de la '
 'dimensionalidad. Se reentrenó el modelo final, con los hiperparámetros de la Tabla 11, '
 'conservando únicamente las N variables de mayor contribución SHAP.',
 P[198])
ancla = nuevo_epigrafe(ancla, 'Tabla 15. ',
 'Ablación por contribución SHAP. RMSE calculado sobre los seis horizontes del conjunto de prueba '
 'y MAE promediado sobre ellos.', P[156])
ancla = nueva_tabla(ancla,
 ['Variables retenidas', 'RMSE (W/m²)', 'MAE (W/m²)', 'Diferencia de RMSE'],
 [['10', '102,35', '61,21', '+0,1 %'],
  ['15', '102,01', '60,96', '−0,3 %'],
  ['20', '101,89', '61,67', '−0,4 %'],
  ['78 (modelo final)', '102,28', '62,75', '—']], doc.tables[8]._tbl)
ancla = separador(ancla, P[157])
nuevo_parrafo(ancla,
 'Diez variables alcanzan para igualar el desempeño del modelo completo dentro de un 0,1 % y '
 'veinte lo superan levemente. El conjunto de 78 resulta holgado respecto de lo que el problema '
 'exige: el submuestreo de columnas y el mínimo de residuos por hoja hacen que el ensamble tolere '
 'entradas de aporte marginal sin degradarse, pero una implementación operativa podría reducirlo '
 'de forma sustancial sin costo en exactitud. La selección de variables previa al ajuste de '
 'hiperparámetros queda identificada como línea de mejora.',
 P[198])
cambios.append('7.3  parrafos nuevos + Tabla 15: ablacion por SHAP')

# ── renumeracion de los epigrafes posteriores a la Tabla 10 nueva ──────
for idx, viejo, nvo in [(162,'Tabla 10. ','Tabla 11. '), (178,'Tabla 11. ','Tabla 12. '),
                        (186,'Tabla 12. ','Tabla 13. '), (190,'Tabla 13. ','Tabla 14. ')]:
    replace_in(idx, viejo, nvo, f'renumerado {viejo.strip()} -> {nvo.strip()}')

doc.save(DST)

# ── Figura 3: imagen regenerada sin el rotulo "medición real" ──────────
MEDIA = 'word/media/3c165d621c862db1090659e97abd27341aec81bc.png'
NUEVA = '/home/claude/exp/figura3_corregida.png'
if os.path.exists(NUEVA):
    tmp = DST + '.tmp'
    with zipfile.ZipFile(DST) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        assert MEDIA in zin.namelist()
        for item in zin.infolist():
            zout.writestr(item, open(NUEVA,'rb').read() if item.filename == MEDIA else zin.read(item.filename))
    os.replace(tmp, DST)
    cambios.append('Figura 3: imagen reemplazada por la version con rotulos corregidos')

print('Guardado:', DST); print(f'\n{len(cambios)} cambios aplicados:')
for c in cambios: print('  -', c)
