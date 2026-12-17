# -*- coding: utf-8 -*-
"""Mide cuanto habria aportado Cloud Type al modelo final, para saber si su
exclusion tuvo costo real sobre el desempeno."""
import glob, time, numpy as np, pandas as pd
from xgboost import XGBRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import pipeline as P

HP = dict(n_estimators=244, max_depth=6, learning_rate=0.018447603460908152,
          subsample=0.6, colsample_bytree=0.9607988138677259, min_child_weight=9,
          random_state=42, n_jobs=-1)
CT = {0:'Clear',1:'Probably Clear',2:'Fog',3:'Water',4:'Super-Cooled Water',5:'Mixed',
      6:'Opaque Ice',7:'Cirrus',8:'Overlapping',9:'Overshooting'}

# ── df con Cloud Type conservado ───────────────────────────────────────
f = sorted(glob.glob('/mnt/user-data/uploads/PPS/Datasets/clima/074e07af33ffc11d03af809135d86e76/*.csv'))
raw = pd.concat([pd.read_csv(x, skiprows=2) for x in f], ignore_index=True)
raw.index = pd.to_datetime(raw[['Year','Month','Day','Hour','Minute']])
ct = raw.loc[raw['Solar Zenith Angle'] < 80, 'Cloud Type']

df = pd.read_pickle('df_proc.pkl')          # mismo preprocesamiento del informe
df['Cloud Type'] = ct.reindex(df.index)
idx_tr, idx_te = P.split_idx(df)

print('='*74); print('A. ORDINALIDAD DEL CODIGO vs EFECTO FISICO'); print('='*74)
kt = df['GHI']/df['Clearsky GHI'].replace(0, np.nan)
tab = df.assign(kt=kt).groupby('Cloud Type')['kt'].agg(['size','median']).reset_index()
tab['etiqueta'] = tab['Cloud Type'].map(CT)
tab = tab[['Cloud Type','etiqueta','size','median']].rename(columns={'median':'kt_mediana'})
print(tab.round(3).to_string(index=False))
med = tab.set_index('Cloud Type')['kt_mediana']
dif = med.diff().dropna()
print(f'\nsignos de los saltos de kt al recorrer el codigo 0->9: '
      f'{"".join("+" if v>0 else "-" for v in dif)}')
print(f'cambios de signo: {(np.sign(dif).diff().fillna(0)!=0).sum()-0}  -> el codigo NO es ordinal '
      f'respecto de la atenuacion (Spearman codigo~kt = {med.index.to_series().corr(med, method="spearman"):.3f})')

# ── matrices ───────────────────────────────────────────────────────────
def construir(data, n_lags, extra_lag=(), extra_lag0=()):
    Xs, Ys = [], []
    for _, g in data.groupby(data.index.normalize()):
        g = g.sort_index(); cols = {}
        for feat in P.LAG_FEATURES:
            for l in range(n_lags):
                cols[f'{feat}_lag{l}'] = g[feat].shift(l)
        for feat in extra_lag:
            for l in range(n_lags):
                cols[f'{feat}_lag{l}'] = g[feat].shift(l)
        for feat in extra_lag0:
            cols[f'{feat}_lag0'] = g[feat]
        for feat in P.FUT_FEATURES:
            for h in P.HORIZONTES:
                cols[f'{feat}_t+{h}'] = g[feat].shift(-h)
        Xs.append(pd.DataFrame(cols, index=g.index))
        Ys.append(pd.DataFrame({f'GHI_t+{h}': g['GHI'].shift(-h) for h in P.HORIZONTES}, index=g.index))
    X, Y = pd.concat(Xs), pd.concat(Ys)
    M = pd.concat([X, Y], axis=1).dropna()
    return M[X.columns], M[Y.columns]

dfo = df.copy()
for c, nom in CT.items():
    dfo[f'CT_{c}'] = (dfo['Cloud Type'] == c).astype(float)
onehot = [f'CT_{c}' for c in CT]

print('\n'+'='*74); print('B. APORTE AL DESEMPENO SOBRE EL CONJUNTO DE PRUEBA'); print('='*74)
casos = [
    ('78  — modelo del informe (sin Cloud Type)', df,  (), ()),
    ('84  — + Cloud Type como entero, 6 rezagos', df,  ('Cloud Type',), ()),
    ('88  — + Cloud Type one-hot (10 categorias), instante actual', dfo, (), tuple(onehot)),
    ('138 — + Cloud Type one-hot, 6 rezagos', dfo, tuple(onehot), ()),
]
res = []
for nombre, data, el, el0 in casos:
    t0 = time.time()
    X, Y = construir(data, 6, el, el0)
    tr, te = X.index.isin(idx_tr), X.index.isin(idx_te)
    m = MultiOutputRegressor(XGBRegressor(**HP)); m.fit(X[tr], Y[tr])
    p = m.predict(X[te])
    glob = float(np.sqrt(mean_squared_error(Y[te].values, p)))
    mae = float(np.mean([mean_absolute_error(Y[te].iloc[:,i], p[:,i]) for i in range(6)]))
    r2  = float(np.mean([r2_score(Y[te].iloc[:,i], p[:,i]) for i in range(6)]))
    rt6 = float(np.sqrt(mean_squared_error(Y[te].iloc[:,5], p[:,5])))
    res.append({'modelo':nombre,'vars':X.shape[1],'RMSE':glob,'MAE':mae,'R2':r2,'RMSE_t6':rt6})
    print(f'  {nombre:<60} vars={X.shape[1]:>4}  RMSE={glob:7.2f}  MAE={mae:6.2f}  '
          f'R2={r2:.4f}  RMSE_t+6={rt6:6.2f}  [{time.time()-t0:.0f}s]', flush=True)
t = pd.DataFrame(res); base = t.RMSE.iloc[0]
t['delta_%'] = (t.RMSE/base - 1)*100
print('\n'+t[['vars','RMSE','MAE','R2','RMSE_t6','delta_%']].round(3).to_string(index=False))
t.to_csv('cloudtype_aporte.csv', index=False)
