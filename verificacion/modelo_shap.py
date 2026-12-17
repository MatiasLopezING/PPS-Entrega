import time, numpy as np, pandas as pd, pipeline as P
from xgboost import XGBRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import shap

HP = dict(n_estimators=244, max_depth=6, learning_rate=0.018447603460908152,
          subsample=0.6, colsample_bytree=0.9607988138677259, min_child_weight=9,
          random_state=42, n_jobs=-1)

df = pd.read_pickle('df_proc.pkl')
idx_train, idx_test = P.split_idx(df)
X, Y = P.construir_matriz(df, 6)
tr, te = X.index.isin(idx_train), X.index.isin(idx_test)
X_tr, Y_tr, X_te, Y_te = X[tr], Y[tr], X[te], Y[te]
print(f'train={X_tr.shape}  test={X_te.shape}', flush=True)

def evaluar(modelo, Xte, Yte, etiqueta):
    pred = modelo.predict(Xte)
    filas=[]
    for i,h in enumerate(P.HORIZONTES):
        yt = Yte.iloc[:,i].values; yp = pred[:,i]
        rmse_base = np.sqrt(mean_squared_error(yt, Xte['GHI_lag0'].values))
        filas.append({'Horizonte':f't+{h}', 'R2':r2_score(yt,yp),
                      'MAE':mean_absolute_error(yt,yp),
                      'RMSE':np.sqrt(mean_squared_error(yt,yp)),
                      'RMSE_persist':rmse_base,
                      'Mejora_%':(1-np.sqrt(mean_squared_error(yt,yp))/rmse_base)*100})
    t = pd.DataFrame(filas)
    print(f'\n--- {etiqueta} ---'); print(t.round(2).to_string(index=False))
    print(f'  promedio: R2={t.R2.mean():.4f}  MAE={t.MAE.mean():.2f}  RMSE={t.RMSE.mean():.2f}', flush=True)
    return t

t0=time.time()
print('\n>>> Entrenando modelo final (78 variables)...', flush=True)
modelo = MultiOutputRegressor(XGBRegressor(**HP)); modelo.fit(X_tr, Y_tr)
print(f'  entrenado en {time.time()-t0:.0f}s', flush=True)
tab_full = evaluar(modelo, X_te, Y_te, 'REPLICA Tabla 11 — modelo con las 78 variables')
print('\n  informe Tabla 11 RMSE: 77.42 / 91.39 / 100.43 / 108.15 / 113.23 / 117.54')
print('  informe promedio     : R2=0.8845  MAE=62.75  RMSE=102.28', flush=True)

print('\n>>> SHAP sobre el submodelo t+6...', flush=True)
t0=time.time()
sub = modelo.estimators_[5]
muestra = X_te.sample(n=min(5000, len(X_te)), random_state=42)
sv = shap.TreeExplainer(sub).shap_values(muestra)
imp = pd.Series(np.abs(sv).mean(axis=0), index=X_te.columns).sort_values(ascending=False)
print(f'  SHAP en {time.time()-t0:.0f}s'); print(imp.head(20).round(3).to_string(), flush=True)
imp.to_csv('shap_importancia_t6.csv')
print('\n  informe: GHI_lag0 > SZA_t+6 > hora ciclica > GHI_lag1 > DNI > HR')

print('\n>>> Ablacion: reentrenar con las top-N variables por SHAP', flush=True)
res=[]
for N in [5,10,15,20,30,40,78]:
    t0=time.time()
    cols = list(imp.head(N).index) if N < 78 else list(X_tr.columns)
    m = MultiOutputRegressor(XGBRegressor(**HP)); m.fit(X_tr[cols], Y_tr)
    pred = m.predict(X_te[cols])
    rmses=[np.sqrt(mean_squared_error(Y_te.iloc[:,i].values, pred[:,i])) for i in range(6)]
    maes=[mean_absolute_error(Y_te.iloc[:,i].values, pred[:,i]) for i in range(6)]
    r2s=[r2_score(Y_te.iloc[:,i].values, pred[:,i]) for i in range(6)]
    res.append({'N':N,'RMSE_prom':np.mean(rmses),'MAE_prom':np.mean(maes),'R2_prom':np.mean(r2s),
                'RMSE_t1':rmses[0],'RMSE_t6':rmses[5]})
    print(f'  N={N:>3}  RMSE={np.mean(rmses):7.2f}  MAE={np.mean(maes):6.2f}  '
          f'R2={np.mean(r2s):.4f}  [{time.time()-t0:.0f}s]', flush=True)
tab = pd.DataFrame(res)
base = tab.loc[tab.N==78,'RMSE_prom'].iloc[0]
tab['delta_%'] = (tab.RMSE_prom/base - 1)*100
print('\n=== ABLACION ==='); print(tab.round(3).to_string(index=False))
tab.to_csv('ablacion_shap.csv', index=False)
