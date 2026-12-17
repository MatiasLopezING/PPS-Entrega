import glob, pandas as pd
files = sorted(glob.glob('/mnt/user-data/uploads/PPS/Datasets/clima/074e07af33ffc11d03af809135d86e76/*.csv'))
df = pd.concat([pd.read_csv(f, skiprows=2) for f in files], ignore_index=True)
d = df[df['Solar Zenith Angle'] < 80]
print('--- dato CRUDO, 24 h ---')
hr = df['Relative Humidity']
print(f'Relative Humidity: min={hr.min()}  max={hr.max()}  >100: {(hr>100).sum()}  ==100: {(hr==100).sum()}')
ex = df['DNI'] > df['Clearsky DNI']
print(f'DNI > Clearsky DNI: {ex.sum():,} de {len(df):,} ({100*ex.mean():.2f} %)')
if ex.any():
    exc = (df['DNI'] - df['Clearsky DNI'])[ex]
    print(f'   exceso: max={exc.max()} W/m2, mediana={exc.median()}, p99={exc.quantile(.99)}')
print('\n--- conjunto DIURNO (SZA<80) ---')
hr = d['Relative Humidity']
print(f'Relative Humidity: min={hr.min()}  max={hr.max()}  >100: {(hr>100).sum()}  ==100: {(hr==100).sum()}')
ex = d['DNI'] > d['Clearsky DNI']
print(f'DNI > Clearsky DNI: {ex.sum():,} de {len(d):,} ({100*ex.mean():.2f} %)')
if ex.any():
    exc = (d['DNI'] - d['Clearsky DNI'])[ex]
    print(f'   exceso: max={exc.max()} W/m2, mediana={exc.median()}, p99={exc.quantile(.99)}')
ex2 = d['GHI'] > d['Clearsky GHI']
print(f'GHI > Clearsky GHI: {ex2.sum():,} ({100*ex2.mean():.2f} %)')
