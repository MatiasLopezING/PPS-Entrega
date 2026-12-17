# -*- coding: utf-8 -*-
"""Alinea el documento de continuidad con el informe corregido: mismas marcas,
misma redaccion. Sin tablas nuevas: los resultados agregados van en prosa."""
import copy, shutil, zipfile, os
from docx import Document
from docx.text.paragraph import Paragraph

SRC, DST = 'continuidad.docx', '2 - Documento de continuidad - Lopez Matias.docx'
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
        if old in r.text: r.text = r.text.replace(old, new); ok = True
    assert ok, f'no encontre {old!r} en par {i}'
    cambios.append(etiqueta)

def nuevo_parrafo(despues_de, texto, modelo):
    el = copy.deepcopy(modelo._p); despues_de.addnext(el)
    np_ = Paragraph(el, modelo._parent)
    for r in np_.runs[1:]: r._r.getparent().remove(r._r)
    np_.runs[0].text = texto
    return el

# 3. Descripción del Problema
replace_in(24, 'con precisión', 'con exactitud', 'precisión -> exactitud (Sec. 3)')

# 4.5 Auditoría del SZA
set_text(45,
 'Durante la auditoría del dataset se verificó el rango de la variable Solar Zenith Angle, cuyos '
 'valores extremos observados fueron 11,48° como mínimo y 168,49° como máximo. Los valores '
 'superiores a 90° no constituyen una anomalía: el NSRDB reporta el ángulo cenital geométrico de '
 'manera continua a lo largo de las veinticuatro horas y no lo trunca en el horizonte, de modo '
 'que las horas nocturnas quedan registradas con el sol por debajo de él. La verificación '
 'consistió, en consecuencia, en contrastar ambos extremos contra los que corresponden a la '
 'latitud del sitio.', 'SZA reordenado (Sec. 4.5)')
set_text(46,
 'El ángulo cenital solar se mide desde la vertical del lugar de observación: 0° indica que el '
 'sol está en el cenit y 90° que está sobre el horizonte. Los valores comprendidos entre 90° y '
 '180° corresponden, por lo tanto, al período nocturno.', 'SZA parrafo siguiente (Sec. 4.5)')

# 5.1 enfoque diurno
replace_in(61, 'el volumen del conjunto a menos', 'el volumen del conjunto de datos a menos',
           '"del conjunto de datos" (Sec. 5.1)')
replace_in(61, 'produce la nubosidad. Y evita', 'produce la nubosidad, y evita',
           '", y evita" (Sec. 5.1)')

# Tabla 5
replace_in(70, '196.940', '196.944', 'Tabla 5  196.940 -> 196.944')

# 5.3 atípicos
set_text(76,
 'El análisis exploratorio con límites de Tukey permite dimensionar la dispersión de cada '
 'variable antes de decidir su tratamiento. Se observa que la DHI concentra la mayor cantidad de '
 'valores fuera de rango, comportamiento esperable en la componente difusa, que responde de modo '
 'directo y abrupto al paso de nubosidad. El criterio, sin embargo, es puramente distribucional: '
 'no distingue entre error de medición y evento físico, y tampoco incorpora los límites físicos '
 'de cada magnitud.', 'Tukey reescrito (Sec. 5.3)')

for etiqueta, texto in [
 ('parrafo nuevo: criterios fisicos y por que dan cero (Sec. 5.3)',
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
 ('parrafo nuevo: por que el limite de la GHI cae en -492,50 (Sec. 5.3)',
  'El caso de la GHI lo expone con nitidez. Su límite inferior cae en −492,50 W/m², imposible '
  'para una magnitud no negativa cuyo mínimo observado es de 3 W/m². Es una consecuencia '
  'aritmética de la regla: el bigote se ubica en Q₁ − 1,5·IQR, equivalente a 2,7 desvíos estándar '
  'por debajo del primer cuartil, y la GHI diurna tiene un desvío de 294,7 W/m² frente a una '
  'media de 465,1 W/m². Un umbral situado fuera del dominio de la variable no puede señalar nada, '
  'de modo que los ceros de la Tabla 6 no indican ausencia de anomalías sino que el criterio no '
  'llegó a evaluarla. Por exceso ocurre lo mismo: el límite es la constante 1391,50 W/m², '
  'mientras que el máximo físicamente alcanzable depende del ángulo cenital y varía entre 343 y '
  '2167 W/m² a lo largo del conjunto. La forma de la distribución lo confirma: con una curtosis '
  'de −0,90 la GHI diurna carece de colas, porque ocupa casi todo el rango que la geometría solar '
  'le permite.')]:
    nuevo_parrafo(P[76]._p, texto, P[76]); cambios.append(etiqueta)

set_text(77,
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
 'outlier innovacional reescrito (Sec. 5.3)')

replace_in(79, 'dimensionar la dispersión y la presencia de valores atípicos previamente al tratamiento.',
 'dimensionar la dispersión de cada una previamente al tratamiento. Todas las series provienen '
 'del modelo PSM del NSRDB; ninguna constituye una medición en tierra.', 'Figura 3  epigrafe')

set_text(87,
 'El tratamiento se aplicó exclusivamente a las variables meteorológicas y de cielo despejado. '
 'Las radiométricas GHI, DNI y DHI se conservaron íntegras: sin instrumento no hay fallos de '
 'sensor que filtrar, y sus transitorios de alta frecuencia son nubosidad, es decir, la señal que '
 'el modelo debe aprender. Los artefactos que el producto sí introduce —errores de clasificación '
 'de nubosidad o transiciones entre satélites— se manifiestan en las series derivadas del modelo '
 'de cielo despejado, que son las que el procedimiento corrige.',
 'cierre del tratamiento (Sec. 5.3)')

# 5.4 depuración
set_text(89,
 'Se descartó la variable Cloud Type del conjunto de entrada. Su aporte al pronóstico resulta '
 'marginal: incorporarla al modelo final mejora el RMSE sobre el conjunto de prueba en un 1,1 %, '
 'de 102,28 a 101,12 W/m², una diferencia del mismo orden que las que la Sección 8.1 clasifica '
 'dentro del ruido estadístico. La información que aporta ya está contenida, en buena medida, en '
 'los rezagos de GHI, DNI y DHI. Se identifica su incorporación como línea de trabajo futuro.',
 'Cloud Type: aporte marginal (Sec. 5.4)')
set_text(90,
 'También se verificaron los límites físicos de las variables meteorológicas y radiométricas: que '
 'la Humedad Relativa no superara el 100 % y que la irradiancia no excediera al modelo de cielo '
 'despejado correspondiente. Ninguno de los dos controles detectó violaciones en los 368.208 '
 'registros. Alimentar el modelo con variables que respetan estrictamente sus límites físicos '
 'evita que aprenda relaciones espurias derivadas de artefactos del proceso de generación de los '
 'datos.', 'consistencia fisica (Sec. 5.4)')

# 6.1 estrategia directa
replace_in(107, 'se incorpora la nueva medición', 'se incorpora el dato más reciente de la serie',
           '"la nueva medición" -> "el dato más reciente de la serie" (Sec. 6.1)')
replace_in(107, 'empleando siempre el dato medido', 'empleando siempre el valor disponible',
           '"el dato medido" -> "el valor disponible" (Sec. 6.1)')
replace_in(108, 'que carecen de historia suficiente o de futuro a predecir.',
 'que carecen de historia suficiente o de futuro a predecir; la Sección 6.4 cuantifica ese costo.',
 'remision a 6.4 (Sec. 6.2)')

# 6.4 aislamiento diario y su costo
replace_in(122, 'es decir, un 18 % menos', 'es decir, un 17,9 % menos', '6.4  18 % -> 17,9 %')
set_text(123,
 'Este costo crece rápidamente con el tamaño de la ventana y condiciona el análisis de la Sección '
 '8.1. Con cuarenta y ocho rezagos se descartan cincuenta y tres filas por jornada sobre un '
 'promedio de unas sesenta y una filas diurnas diarias: la matriz supervisada retiene 24.602 '
 'filas, el 15,7 % del conjunto, y 768 de las 2.557 jornadas —las invernales, que no llegan a '
 'reunir cincuenta y tres filas— desaparecen por completo. Quien modifique la ventana de memoria '
 'debe tener presente esta relación: ampliarla no sólo incrementa la dimensionalidad sino que '
 'reduce y sesga el conjunto disponible.', '6.4  cuantificado el caso de 48 rezagos')

# 6.5 partición
set_text(128,
 'Se destinó el 80 % inicial de la serie (2018 a 2023) al entrenamiento y el 20 % final '
 '(2023 a 2024) a la prueba. Tras la construcción de las matrices supervisadas, y una vez '
 'descartadas las filas de borde de cada jornada, el conjunto resultante comprende 102.906 '
 'muestras de entrenamiento y 25.930 de prueba, con 78 variables de entrada y 6 salidas. Esas 78 '
 'entradas son 48 rezagos —ocho variables observacionales en seis instantes consecutivos— y 30 '
 'términos de información futura —cinco magnitudes astronómicas y de calendario en los seis '
 'horizontes—, de modo que la dimensionalidad proviene de la replicación temporal y no de la '
 'cantidad de variables físicas, que son trece. La relación resultante es de unas 1.320 muestras '
 'de entrenamiento por variable de entrada.', 'descompuestas las 78 variables (Sec. 6.5)')

# 8.1 selección de ventana
nuevo_parrafo(P[180]._p,
 'Ese resguardo vuelve justa la comparación, pero tiene un costo. La ventana de 48 rezagos exige '
 '53 registros por jornada y las jornadas invernales reúnen apenas 46, de modo que el subconjunto '
 'común se reduce a 24.602 filas, el 15,7 % del conjunto diurno, y 768 de las 2.557 jornadas '
 'desaparecen por completo. El 89,4 % de los registros restantes cae entre octubre y marzo, sin '
 'ninguno de mayo, junio ni julio. Los valores de la Tabla 12 corresponden entonces a una muestra '
 'sesgada hacia el verano y no son comparables con los de la Sección 9.', P[180])
cambios.append('parrafo nuevo: sesgo del subconjunto comun (Sec. 8.1)')

set_text(185,
 'Las diferencias entre configuraciones resultan inferiores al 1 % y la curva no presenta un '
 'comportamiento monótono, lo que indica que se encuentran dentro del margen de ruido '
 'estadístico: entre la ventana de 6 rezagos y la de 12 la diferencia es de apenas 0,01 W/m². '
 'Todas las ventanas iguales o superiores a 6 rezagos son estadísticamente equivalentes. '
 'Repetido el procedimiento sobre el subconjunto que sobrevive a la ventana de 12 rezagos '
 '—113.494 filas, con los doce meses representados y sin pérdida de jornadas— el RMSE de '
 'validación cruzada resulta de 99,63, 99,17 y 98,86 W/m² para 3, 6 y 12 rezagos respectivamente: '
 'las diferencias siguen por debajo del 1 %, aunque el ordenamiento se invierte y la ventana de '
 '12 pasa a ser la de menor error por 0,31 W/m².',
 '8.1  corregido "supera a la de 12" + experimento sin sesgo')
set_text(186,
 'El criterio de desempate adoptado fue la parsimonia. La ventana de 6 rezagos requiere 78 '
 'variables de entrada frente a las 126 de la ventana de 12 y las 414 de la de 48 —una reducción '
 'de la dimensionalidad en un factor superior a cinco respecto de esta última— sin pérdida '
 'apreciable de exactitud. Eso se traduce en menor consumo de memoria, menor tiempo de '
 'entrenamiento, menor riesgo de sobreajuste y mayor interpretabilidad del modelo resultante. El '
 'resultado admite además una lectura física: el pronóstico de la GHI en la próxima hora depende '
 'del estado de la nubosidad en los minutos inmediatamente anteriores, y no de la evolución '
 'registrada varias horas atrás. La Sección 9.3 verifica, mediante una ablación guiada por los '
 'valores SHAP, cuántas de esas 78 variables resultan efectivamente necesarias.',
 '8.1  parsimonia: exactitud y remision a la ablacion')

# 9.1 métricas globales
set_text(210,
 'Considerando los seis horizontes en conjunto, el modelo alcanza un R² promedio de 0,8845, un '
 'MAE promedio de 62,75 W/m² y un RMSE agregado de 102,28 W/m² sobre el conjunto de prueba, '
 'calculado como raíz de la media de los errores cuadráticos de los seis horizontes; el promedio '
 'aritmético de los valores individuales de la Tabla 14 es de 101,36 W/m².',
 '9.1  RMSE agregado vs promedio')

# 9.3 ablación
nuevo_parrafo(P[225]._p,
 'El mismo ordenamiento permite dimensionar cuántas de las 78 variables resultan necesarias. '
 'Reentrenado el modelo final con las de mayor contribución SHAP, diez alcanzan para igualar su '
 'desempeño dentro de un 0,1 % —RMSE de 102,35 frente a 102,28 W/m²— y veinte lo mejoran '
 'levemente, hasta 101,89 W/m². El conjunto completo resulta por lo tanto holgado respecto de lo '
 'que el problema exige, sin que su tamaño perjudique al ensamble. La selección de variables '
 'previa al ajuste de hiperparámetros queda identificada como línea de mejora.', P[225])
cambios.append('parrafo nuevo: ablacion por SHAP (Sec. 9.3)')

# 13.1 limitación conocida
set_text(248,
 'La comparación de ventanas de memoria exige evaluar todas las configuraciones sobre las mismas '
 'filas, condición que se satisfizo restringiendo el conjunto al que sobrevive a la ventana más '
 'extensa. Esa ventana descarta cincuenta y tres filas por jornada, de modo que el subconjunto '
 'común se reduce a 24.602 filas, el 15,7 % del conjunto diurno, y 768 de las 2.557 jornadas '
 'desaparecen por completo por no alcanzar ese mínimo. El 89,4 % de los registros restantes cae '
 'entre octubre y marzo, sin ninguno de mayo, junio ni julio.',
 '13.1  cuantificado el sesgo')
set_text(249,
 'La comparación entre ventanas conserva validez interna, puesto que todas se midieron sobre '
 'idénticas filas. Lo que no puede afirmarse es que la conclusión se extienda a la jornada '
 'completa ni al año completo. Esta restricción explica además la diferencia entre el error de '
 'validación cruzada, del orden de 79 W/m², y el del conjunto de prueba, de 102 W/m²: ambos se '
 'midieron sobre poblaciones distintas. Acotada la grilla a ventanas de hasta 12 rezagos, el '
 'subconjunto común asciende a 113.494 filas sin perder jornadas y el error de validación cruzada '
 'se sitúa en torno a los 99 W/m², como detalla la Sección 8.1.',
 '13.1  resuelto con el experimento de 8.1')

doc.save(DST)

MEDIA = 'word/media/3c165d621c862db1090659e97abd27341aec81bc.png'
NUEVA = '/home/claude/exp/figura3_corregida.png'
tmp = DST + '.tmp'
with zipfile.ZipFile(DST) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
    assert MEDIA in zin.namelist()
    for item in zin.infolist():
        zout.writestr(item, open(NUEVA,'rb').read() if item.filename == MEDIA else zin.read(item.filename))
os.replace(tmp, DST)
cambios.append('Figura 3: imagen reemplazada')

print('Guardado:', DST); print(f'\n{len(cambios)} cambios aplicados:')
for c in cambios: print('  -', c)
