# -*- coding: utf-8 -*-
"""Regenera la Figura 3 del informe con los rotulos corregidos:
la GHI y la DNI del NSRDB no son mediciones, son salidas del modelo PSM."""
import glob, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

f = sorted(glob.glob('/mnt/user-data/uploads/PPS/Datasets/clima/074e07af33ffc11d03af809135d86e76/*.csv'))
df_raw = pd.concat([pd.read_csv(x, skiprows=2) for x in f], ignore_index=True)
df = df_raw[df_raw['Solar Zenith Angle'] < 80]

NOMBRES_ES = {
    'GHI': 'Irradiancia global horizontal (GHI)',
    'DHI': 'Irradiancia difusa horizontal (DHI)',
    'DNI': 'Irradiancia directa normal (DNI)',
    'Clearsky GHI': 'GHI de cielo despejado (Clearsky GHI)',
    'Clearsky DNI': 'DNI de cielo despejado (Clearsky DNI)',
    'Solar Zenith Angle': 'Ángulo cenital solar',
    'Relative Humidity': 'Humedad relativa',
    'Temperature': 'Temperatura',
}
vars_outliers = ['GHI','DHI','DNI','Clearsky GHI','Clearsky DNI',
                 'Solar Zenith Angle','Relative Humidity','Temperature']

n_cols = 3
n_rows = int(np.ceil(len(vars_outliers)/n_cols))
fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 4*n_rows))
axes = np.array(axes).flatten()
for i, col in enumerate(vars_outliers):
    axes[i].boxplot(df[col].dropna(), vert=True, patch_artist=True,
                    boxprops=dict(facecolor='steelblue'),
                    flierprops=dict(marker='o', markersize=3, alpha=0.4))
    axes[i].set_title(NOMBRES_ES.get(col, col), fontsize=9.5, fontweight='bold')
    axes[i].grid(axis='y', linestyle='--', alpha=0.5)
for j in range(len(vars_outliers), len(axes)):
    axes[j].set_visible(False)
plt.suptitle('Boxplots — dataset diurno', fontsize=14)
plt.tight_layout()
fig.savefig('figura3_corregida.png', dpi=110)
print('figura3_corregida.png', fig.get_size_inches()*110)
