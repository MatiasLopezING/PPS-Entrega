import time, numpy as np, pandas as pd, pipeline as P
from xgboost import XGBRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import TimeSeriesSplit, cross_val_score

df = pd.read_pickle('df_proc.pkl')
idx_train, idx_test = P.split_idx(df)
tscv = TimeSeriesSplit(n_splits=4)

def modelo_fijo():
    return MultiOutputRegressor(XGBRegressor(n_estimators=200, max_depth=5,
                                             learning_rate=0.1, random_state=42, n_jobs=-1))

def perfil(idx, nombre):
    s = pd.Series(1, index=idx)
    por_mes = s.groupby(s.index.month).size()
    jornadas = len(set(idx.normalize()))
    verano = por_mes.reindex([10,11,12,1,2,3]).fillna(0).sum()
    print(f'  [{nombre}] filas={len(idx):,}  jornadas={jornadas}  '
          f'oct-mar={100*verano/len(idx):.1f}%  abr-sep={100*(1-verano/len(idx)):.1f}%')
    print('   filas por mes:', dict(por_mes))

def corrida(titulo, grid, k_ancla):
    print('\n' + '='*72); print(titulo); print('='*72)
    idx_comun = P.construir_matriz(df, k_ancla)[0].index
    perfil(idx_comun, f'subconjunto comun (ancla k={k_ancla})')
    res = {}
    for k in grid:
        t0 = time.time()
        X, Y = P.construir_matriz(df, k)
        m = X.index.isin(idx_train) & X.index.isin(idx_comun)
        sc = -cross_val_score(modelo_fijo(), X[m], Y[m], cv=tscv,
                              scoring='neg_root_mean_squared_error')
        res[k] = sc.mean()
        print(f'  k={k:>2}  vars={X.shape[1]:>3}  filas_cv={m.sum():>7,}  '
              f'RMSE CV={sc.mean():7.2f}  (folds: {np.round(sc,2).tolist()})  [{time.time()-t0:.0f}s]',
              flush=True)
    mejor = min(res, key=res.get)
    print(f'  --> ventana ganadora: k={mejor}  ({res[mejor]:.2f} W/m²)')
    return res

if __name__ == '__main__':
    t0=time.time()
    r48 = corrida('CONTROL — replica de la Tabla 9 (subconjunto comun = el que sobrevive a k=48)',
                  [3,6,12,24,48], 48)
    r12 = corrida('EXPERIMENTO A — subconjunto comun = el que sobrevive a k=12 (ninguna jornada perdida)',
                  [3,6,12], 12)
    print('\n=== RESUMEN ===')
    print('informe Tabla 9 :', {3:79.95, 6:79.22, 12:79.23, 24:79.61, 48:79.26})
    print('replica ancla 48:', {k: round(v,2) for k,v in r48.items()})
    print('experimento A   :', {k: round(v,2) for k,v in r12.items()})
    print(f'total {time.time()-t0:.0f}s')
