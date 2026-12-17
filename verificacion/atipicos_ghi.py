# -*- coding: utf-8 -*-
"""Analisis de la deteccion de valores atipicos en la GHI del NSRDB.
Responde: (a) por que el limite inferior de Tukey cae en -492,50 W/m2,
(b) con que criterio SI corresponde juzgar un valor de GHI."""
import glob, numpy as np, pandas as pd
pd.set_option('display.width', 200)

f = sorted(glob.glob('/mnt/user-data/uploads/PPS/Datasets/clima/074e07af33ffc11d03af809135d86e76/*.csv'))
df = pd.concat([pd.read_csv(x, skiprows=2) for x in f], ignore_index=True)
df.index = pd.to_datetime(df[['Year','Month','Day','Hour','Minute']])
d = df[df['Solar Zenith Angle'] < 80].copy()
print(f'Conjunto diurno: {len(d):,} registros\n')

# ─────────────────────────────────────────────────────────────────────
print('='*74); print('1. FORMA DE LA DISTRIBUCION DE LA GHI DIURNA'); print('='*74)
g = d['GHI']
q1, q3 = g.quantile(.25), g.quantile(.75); iqr = q3-q1
print(f'min={g.min()}  Q1={q1}  mediana={g.median()}  Q3={q3}  max={g.max()}')
print(f'IQR={iqr}   rango observado={g.max()-g.min()}   IQR/rango={iqr/(g.max()-g.min()):.3f}')
print(f'asimetria={g.skew():.3f}   curtosis(exceso)={g.kurt():.3f}   (normal: 0 y 0)')
print(f'\nTukey inferior = Q1 - 1,5*IQR = {q1} - {1.5*iqr} = {q1-1.5*iqr}')
print(f'Para que el limite inferior sea >= 0 hace falta IQR <= Q1/1,5 = {q1/1.5:.1f} W/m2.')
print(f'El IQR real es {iqr:.0f} W/m2, {iqr/(q1/1.5):.1f} veces ese umbral.')
print('\nEn una normal, Q1-1,5*IQR equivale a mu - 2,698*sigma:')
mu, sd = g.mean(), g.std()
print(f'  mu={mu:.1f}  sigma={sd:.1f}  ->  mu-2,698*sigma = {mu-2.698*sd:.1f} W/m2 (tambien negativo)')
print('\nDecilos de la GHI diurna (la masa ocupa casi todo el rango fisico):')
print(g.quantile([.05,.1,.25,.5,.75,.9,.95]).round(1).to_string())

# ─────────────────────────────────────────────────────────────────────
print('\n'+'='*74); print('2. TEST DE CIERRE DE COMPONENTES  (GHI vs DHI + DNI*cos(theta_z))'); print('='*74)
cosz = np.cos(np.radians(d['Solar Zenith Angle']))
suma = d['DHI'] + d['DNI']*cosz
m = d['GHI'] > 50
ratio = (d['GHI']/suma)[m]
print(f'registros evaluados (GHI>50 W/m2, SZA<80): {m.sum():,}')
print(f'cociente GHI/(DHI+DNI*cos z):  mediana={ratio.median():.5f}  '
      f'p1={ratio.quantile(.01):.4f}  p99={ratio.quantile(.99):.4f}  '
      f'min={ratio.min():.4f}  max={ratio.max():.4f}')
for tol in [0.02, 0.05, 0.08]:
    viol = (ratio-1).abs() > tol
    print(f'  |cociente-1| > {tol:.0%}  ->  {viol.sum():,} registros ({100*viol.mean():.3f} %)')
print('  (tolerancia BSRN para SZA < 75 grados: 8 %)')

# ─────────────────────────────────────────────────────────────────────
print('\n'+'='*74); print('3. LIMITES FISICOS BSRN SOBRE LA GHI'); print('='*74)
doy = d.index.dayofyear
E0n = 1367*(1 + 0.033*np.cos(2*np.pi*doy/365))
lim_pos = 1.5*E0n*np.power(cosz, 1.2) + 100     # physically possible
lim_raro = 1.2*E0n*np.power(cosz, 1.2) + 50     # extremely rare
print(f'GHI por encima del limite "fisicamente posible": {(d["GHI"]>lim_pos).sum():,}')
print(f'GHI por encima del limite "extremadamente raro": {(d["GHI"]>lim_raro).sum():,}')
print(f'GHI por debajo de -4 W/m2 (limite inferior BSRN): {(d["GHI"]<-4).sum():,}')
print(f'rango del limite superior fisico a lo largo del conjunto: '
      f'{lim_pos.min():.0f} a {lim_pos.max():.0f} W/m2  <- el umbral NO es una constante')

# ─────────────────────────────────────────────────────────────────────
print('\n'+'='*74); print('4. INDICE DE CLARIDAD kt = GHI / Clearsky GHI'); print('='*74)
kt = (d['GHI']/d['Clearsky GHI'].replace(0, np.nan)).dropna()
print(f'kt: min={kt.min():.4f}  Q1={kt.quantile(.25):.4f}  mediana={kt.median():.4f}  '
      f'Q3={kt.quantile(.75):.4f}  max={kt.max():.4f}')
print(f'asimetria={kt.skew():.3f}  curtosis={kt.kurt():.3f}')
q1k, q3k = kt.quantile(.25), kt.quantile(.75); iqrk = q3k-q1k
print(f'Tukey sobre kt: [{q1k-1.5*iqrk:.4f} , {q3k+1.5*iqrk:.4f}]  -> el inferior cae dentro del dominio fisico')
print(f'kt > 1,0 : {(kt>1).sum():,} ({100*(kt>1).mean():.2f} %)   kt > 1,1 : {(kt>1.1).sum():,}')
print(f'kt = 0   : {(kt==0).sum():,}')

# ─────────────────────────────────────────────────────────────────────
print('\n'+'='*74); print('5. Z-SCORE ROBUSTO: SOBRE LA GHI vs SOBRE kt'); print('='*74)
def zrob(serie, w=11, thr=3.5):
    med = serie.rolling(w, center=True, min_periods=1).median()
    mad = (serie-med).abs().rolling(w, center=True, min_periods=1).median()
    mad = mad.replace(0, np.nan).bfill().ffill()
    z = 0.6745*(serie-med)/mad
    o = z.abs() > thr
    ao = o & ~o.shift(1, fill_value=False) & ~o.shift(-1, fill_value=False)
    return int(o.sum()), int(ao.sum()), int((o & ~ao).sum())
for nombre, serie in [('GHI', d['GHI']), ('kt', d['GHI']/d['Clearsky GHI'].replace(0,np.nan))]:
    t, ao, io = zrob(serie)
    print(f'{nombre:<4}: marcados={t:>6,}  de los cuales AO (pico aislado)={ao:>5,}  IO={io:>6,}')

# ─────────────────────────────────────────────────────────────────────
print('\n'+'='*74); print('6. CLOUD TYPE: EL DICCIONARIO ESTA EN LA CABECERA DEL CSV'); print('='*74)
CT = {0:'Clear',1:'Probably Clear',2:'Fog',3:'Water',4:'Super-Cooled Water',5:'Mixed',
      6:'Opaque Ice',7:'Cirrus',8:'Overlapping',9:'Overshooting',10:'Unknown',11:'Dust',12:'Smoke',-15:'N/A'}
t = d.groupby('Cloud Type').agg(n=('GHI','size'), kt_mediana=('GHI','size'))
res = []
ktser = d['GHI']/d['Clearsky GHI'].replace(0, np.nan)
for c, sub in d.groupby('Cloud Type'):
    k = (sub['GHI']/sub['Clearsky GHI'].replace(0, np.nan))
    res.append({'codigo':c, 'etiqueta':CT.get(c,'?'), 'registros':len(sub),
                '%':100*len(sub)/len(d), 'kt_mediana':k.median()})
print(pd.DataFrame(res).round(3).to_string(index=False))
