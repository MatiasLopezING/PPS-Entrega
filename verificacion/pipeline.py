"""Replica del preprocesamiento del Anexo B, desde los CSV originales del NSRDB."""
import glob, numpy as np, pandas as pd

RAW = '/mnt/user-data/uploads/PPS/Datasets/clima/074e07af33ffc11d03af809135d86e76/*.csv'

def cargar():
    files = sorted(glob.glob(RAW))
    df_raw = pd.concat([pd.read_csv(f, skiprows=2) for f in files], ignore_index=True)
    df_raw['datetime'] = pd.to_datetime(df_raw[['Year','Month','Day','Hour','Minute']])
    df_raw = df_raw.sort_values('datetime').set_index('datetime')
    return df_raw

def tukey(data, variables):
    filas = []
    for col in variables:
        s = data[col].dropna()
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        li_l, ls_l = q1 - 1.5*iqr, q3 + 1.5*iqr
        li_e, ls_e = q1 - 3.0*iqr, q3 + 3.0*iqr
        extremos = int(s[(s < li_e) | (s > ls_e)].count())
        leves = int(s[((s >= li_e) & (s < li_l)) | ((s > ls_l) & (s <= ls_e))].count())
        filas.append({'Variable': col, 'LimInf': round(li_l,2), 'LimSup': round(ls_l,2),
                      'Leves': leves, 'Extremos': extremos, 'min_real': s.min(), 'max_real': s.max()})
    return pd.DataFrame(filas)

def suavizar_outliers_robusto(data, variables, window=11, threshold=3.5):
    out = data.copy(); resumen = {}
    for col in variables:
        med = out[col].rolling(window, center=True, min_periods=1).median()
        mad = (out[col]-med).abs().rolling(window, center=True, min_periods=1).median()
        mad = mad.replace(0, np.nan).bfill().ffill()
        z = 0.6745*(out[col]-med)/mad
        es_outlier = z.abs() > threshold
        es_ao = es_outlier & ~es_outlier.shift(1, fill_value=False) & ~es_outlier.shift(-1, fill_value=False)
        es_io = es_outlier & ~es_ao
        out[col] = out[col].where(~es_ao).interpolate(method='linear')
        resumen[col] = {'AO': int(es_ao.sum()), 'IO': int(es_io.sum())}
    return out, resumen

def preparar(verbose=True):
    df_raw = cargar()
    if verbose: print(f'Filas totales 24h : {len(df_raw):,}  cols={len(df_raw.columns)}')
    df_raw['kt'] = df_raw['GHI']/df_raw['Clearsky GHI'].replace(0, np.nan)
    if 'Cloud Type' in df_raw.columns:
        df_raw = df_raw.drop(columns=['Cloud Type'])
    df = df_raw[df_raw['Solar Zenith Angle'] < 80.0].copy()
    if verbose: print(f'Diurno SZA<80     : {len(df):,}   GHI==0: {(df["GHI"]==0).sum()}')
    df = df.drop(columns=['kt'])

    VARS_TUKEY = ['GHI','DHI','DNI','Clearsky GHI','Clearsky DNI',
                  'Solar Zenith Angle','Relative Humidity','Temperature']
    tab4 = tukey(df, VARS_TUKEY)

    VARS_SUAV = ['Clearsky GHI','Clearsky DNI','Solar Zenith Angle','Relative Humidity','Temperature']
    df, resumen = suavizar_outliers_robusto(df, VARS_SUAV)

    hora_dec = df.index.hour + df.index.minute/60
    df['hour_cos'] = np.cos(2*np.pi*hora_dec/24)
    df['hour_sen'] = np.sin(2*np.pi*hora_dec/24)
    df['day_of_year_cos'] = np.cos(2*np.pi*df.index.dayofyear/365.25)
    df['day_of_year_sen'] = np.sin(2*np.pi*df.index.dayofyear/365.25)
    df = df.drop(columns=[c for c in ['Hour','Minute','Day','Month'] if c in df.columns])
    return df, tab4, resumen

TARGET='GHI'
H=6; HORIZONTES=list(range(1,H+1))
LAG_FEATURES=['GHI','DNI','DHI','Temperature','Relative Humidity','Pressure','Wind Speed','Dew Point']
FUT_FEATURES=['Solar Zenith Angle','hour_cos','hour_sen','day_of_year_cos','day_of_year_sen']

def construir_matriz(data, n_lags, horizontes=HORIZONTES):
    Xs, Ys = [], []
    for _, g in data.groupby(data.index.normalize()):
        g = g.sort_index(); cols = {}
        for f in LAG_FEATURES:
            for l in range(n_lags):
                cols[f'{f}_lag{l}'] = g[f].shift(l)
        for f in FUT_FEATURES:
            for h in horizontes:
                cols[f'{f}_t+{h}'] = g[f].shift(-h)
        ycols = {f'GHI_t+{h}': g[TARGET].shift(-h) for h in horizontes}
        Xs.append(pd.DataFrame(cols, index=g.index)); Ys.append(pd.DataFrame(ycols, index=g.index))
    X = pd.concat(Xs); Y = pd.concat(Ys)
    M = pd.concat([X,Y], axis=1).dropna()
    return M[X.columns], M[Y.columns]

def split_idx(df, frac=0.80):
    i = int(len(df)*frac)
    return df.index[:i], df.index[i:]
