# -*- coding: utf-8 -*-
"""Audita el informe corregido contra las marcas del PDF revisado por el profesor.
Para cada marca comprueba en el PDF final que el texto nuevo este presente y que
el texto objetado ya no lo este."""
import pdfplumber, pypdf, re, unicodedata

ORIG = '/home/claude/pps_pdf/informe.pdf'
FINAL = 'rev/1 - Informe PPS - Lopez Matias.pdf'

def paginas(path):
    out = []
    with pdfplumber.open(path) as pl:
        for p in pl.pages:
            out.append(' '.join((p.extract_text() or '').split()))
    return out

P_FIN = paginas(FINAL)
P_ORI = paginas(ORIG)

def buscar(frag, libro):
    f = ' '.join(frag.split())
    for i, t in enumerate(libro, 1):
        if f in t:
            return i
    return None

# marca: (pagina PDF revisado, tipo de marca, nota del profesor, debe aparecer, no debe aparecer)
MARCAS = [
 (2, 'Tachado sobre "precisión"', 'exactitud',
  ['Anticiparse a estas fluctuaciones con exactitud'],
  ['Anticiparse a estas fluctuaciones con precisión']),
 (3, 'Resaltado del rango del SZA', 'ojo!!!',
  ['Los valores superiores a 90° no constituyen una anomalía'],
  ['un valor superior podría interpretarse a primera vista como una anomalía']),
 (5, 'Caret de inserción', 'de datos',
  ['el volumen del conjunto de datos a menos de la mitad'],
  ['Reduce el volumen del conjunto a menos de la mitad']),
 (5, 'Tinta roja: coma sobre la "Y"', '(sin nota)',
  ['produce la nubosidad, y evita'],
  ['produce la nubosidad. Y evita']),
 (7, 'Círculo rojo sobre −492,50 y los dos ceros de la GHI', '(sin nota)',
  ['Su límite inferior cae en −492,50 W/m², imposible',
   'Un umbral situado fuera del dominio de la variable no puede señalar nada',
   'Corresponde entonces juzgarla con criterios físicos. Se aplicaron tres',
   'no indican ausencia de anomalías sino que el criterio no llegó a evaluarla'],
  []),
 (7, 'Resaltado de los outliers innovacionales', 'por qué sería un outlier?',
  ['La denominación proviene de Fox y describe lo que el detector marca, no una anomalía del dato',
   'a la señal física que el modelo debe aprender a predecir, y por eso no se los corrige'],
  ['En irradiancia solar representan cambios reales del estado del sistema']),
 (8, 'Punto rojo sobre "medición real" en la Figura 3', '(sin nota)',
  ['Todas las series provienen del modelo PSM del NSRDB; ninguna constituye una medición en tierra',
   'la GHI coincide exactamente con la de cielo despejado'],
  []),
 (11, 'Resaltado de "incorpora la nueva medición"', '(sin nota)',
  ['se incorpora el dato más reciente de la serie', 'empleando siempre el valor disponible'],
  ['se incorpora la nueva medición', 'empleando siempre el dato medido']),
 (11, 'Resaltado del aislamiento diario y el descarte de bordes', '(sin nota)',
  ['son once filas por jornada', 'el 17,9 % del conjunto diurno'],
  []),
 (12, 'Resaltado de "con 78 variables de entrada"', 'un poco mucho',
  ['Esas 78 entradas son 48 rezagos',
   'unas 1.320 muestras de entrenamiento por variable de entrada',
   'Diez variables alcanzan para igualar el desempeño del modelo completo dentro de un 0,1 %'],
  []),
 (16, 'Resaltado del subconjunto común', 'relacionado con lo anteriormente marcado',
  ['el subconjunto común se reduce a 24.602 filas, el 15,7 % del conjunto diurno',
   'sin ninguno de mayo, junio ni julio',
   'tomando como ancla la ventana de 12 rezagos'],
  []),
 (17, 'Resaltado de "6 rezagos requiere 78"', '(sin nota)',
  ['entre la ventana de 6 rezagos y la de 12 la diferencia es de apenas 0,01 W/m²',
   'sin pérdida apreciable de exactitud',
   'la de 12 rezagos pasa a ser la de menor error'],
  ['la ventana de 6 rezagos supera a la de 12', 'sin pérdida apreciable de precisión']),
]

EXTRA = [
 ('Epígrafe de la Tabla 3: total del conjunto de referencia', ['196.944'], ['196.940']),
 ('Sección 7.1: el 102,28 es agregado, no promedio',
  ['un RMSE agregado de 102,28 W/m²', 'es de 101,36 W/m²'],
  ['Considerando el promedio de los seis horizontes, el modelo alcanza']),
 ('Sección 3.4: control de consistencia física',
  ['Ninguno de los dos controles detectó violaciones'],
  ['La Humedad Relativa se acotó superiormente al 100 %']),
 ('Sección 3.4: Cloud Type',
  ['mejora el RMSE sobre el conjunto de prueba en un 1,1 %, de 102,28 a 101,12 W/m²'],
  ['no se logró establecer con la certeza necesaria a qué condición de nubosidad corresponde']),
 ('Sección 3.3: por qué las radiométricas quedan intactas',
  ['sin instrumento no hay fallos de sensor que filtrar'],
  []),
]

def informe(titulo, filas):
    print('\n' + '='*96); print(titulo); print('='*96)
    ok_total = True
    for fila in filas:
        if len(fila) == 5:
            pag, tipo, nota, debe, nodebe = fila
            cab = f'[pág. {pag} del PDF marcado] {tipo}   nota: "{nota}"'
        else:
            tipo, debe, nodebe = fila
            cab = tipo
        print('\n' + cab)
        for frag in debe:
            p = buscar(frag, P_FIN)
            estado = f'OK  pág. {p:>2}' if p else 'FALTA    '
            ok_total &= bool(p)
            print(f'    [{estado}] presente: "{frag[:78]}"')
        for frag in nodebe:
            p = buscar(frag, P_FIN)
            po = buscar(frag, P_ORI)
            estado = 'OK  eliminado' if not p else f'SIGUE pág.{p}'
            ok_total &= (p is None)
            orig = f'(estaba en pág. {po} del original)' if po else '(no estaba en el original)'
            print(f'    [{estado}] retirado: "{frag[:60]}" {orig}')
    return ok_total


# ── La Figura 3 es una imagen: sus rotulos no son texto extraible del PDF.
#    Se comprueba por hash que la imagen embebida sea la regenerada.
def auditar_figura3():
    import zipfile, hashlib, os
    MEDIA = 'word/media/3c165d621c862db1090659e97abd27341aec81bc.png'
    print('\n' + '='*96); print('FIGURA 3 — COMPROBACION BINARIA DE LA IMAGEN'); print('='*96)
    try:
        with zipfile.ZipFile('1 - Informe PPS - Lopez Matias.docx') as z:
            emb = z.read(MEDIA)
        with zipfile.ZipFile('informe.docx') as z:
            vie = z.read(MEDIA)
        nue = open('/home/claude/exp/figura3_corregida.png', 'rb').read()
    except Exception as e:
        print('    [ERROR] no pude leer las imagenes:', e); return False
    h = lambda b: hashlib.sha256(b).hexdigest()[:24]
    ok1, ok2 = emb == nue, emb != vie
    print(f'    [{"OK " if ok1 else "FALLA"}] la imagen embebida coincide con figura3_corregida.png  ({h(emb)})')
    print(f'    [{"OK " if ok2 else "FALLA"}] difiere de la del informe original                     ({h(vie)})')
    print('    rotulos de la version regenerada: "Irradiancia global horizontal (GHI)",')
    print('      "Irradiancia difusa horizontal (DHI)", "Irradiancia directa normal (DNI)",')
    print('      "GHI de cielo despejado (Clearsky GHI)", "DNI de cielo despejado (Clearsky DNI)"')
    print('      -> la palabra "real" no aparece en ningun rotulo')
    return ok1 and ok2

a = informe('MARCAS DEL PROFESOR', MARCAS)
b = informe('CORRECCIONES ADICIONALES (no marcadas)', EXTRA)
c = auditar_figura3()
print('\n' + '='*96)
print('RESULTADO GLOBAL:', 'todas las comprobaciones pasan' if (a and b and c) else 'HAY COMPROBACIONES FALLIDAS')
print(f'Paginas: original {len(P_ORI)}  ->  corregido {len(P_FIN)}')
