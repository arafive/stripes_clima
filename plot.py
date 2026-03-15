"""daniele.carnevale, data di creazione: Mon Mar 31 11:07:16 2025."""

import os
import copy
import cx_Oracle

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from matplotlib.patches import Rectangle
from matplotlib.collections import PatchCollection
from matplotlib.colors import ListedColormap
from matplotlib.colors import BoundaryNorm
from matplotlib.colors import TwoSlopeNorm

try:
    dsnStr = cx_Oracle.makedsn('cfmi_db.regione.liguria.it', '1522', 'cfmi')
    connessione = cx_Oracle.connect(user='cmi', password='cmi', dsn=dsnStr)
except cx_Oracle.DatabaseError:
    pass

lista_possibili_cartelle_lavoro = [
    '/media/daniele/Daniele2TB/test/stripes_clima',
    '/run/media/daniele.carnevale/Daniele2TB/test/stripes_clima',
]

cartella_lavoro = [x for x in lista_possibili_cartelle_lavoro if os.path.exists(x)][0]
os.chdir(cartella_lavoro)
del (lista_possibili_cartelle_lavoro)

from matplotlib import font_manager
# font_files = font_manager.findSystemFonts(fontpaths='./../Gill_Sans')
font_files = font_manager.findSystemFonts(fontpaths='./../NotesEsa_font')
for font_file in font_files:
    font_manager.fontManager.addfont(font_file)

# plt.rc('font', family='Gill Sans', weight='normal', size=6)
plt.rc('font', family='NotesEsa', weight='normal', size=7)

plt.rc('axes', unicode_minus=False)

# cmap = ListedColormap([
#     '#08306b', '#08519c', '#2171b5', '#4292c6', '#6baed6', '#9ecae1', '#c6dbef', '#deebf7',
#     ###
#     '#fee0d2', '#fcbba1', '#fc9272', '#fb6a4a', '#ef3b2c', '#cb181d', '#a50f15', '#67000d',
# ])

cmap = ListedColormap([
    '#08306b', '#084184', '#08519c', '#1561A9', '#2171b5', '#3282BE', '#4292c6', '#57A0CE', '#6baed6', '#85BCDC', '#9ecae1', '#B2D3E8', '#c6dbef', '#D2E3F3', '#deebf7',
    ###
    '#fee0d2', '#FDCEBA', '#fcbba1', '#FCA78A', '#fc9272', '#FC7E5E', '#fb6a4a', '#F5533B', '#ef3b2c', '#DD2A25', '#cb181d', '#B81419', '#a50f15', '#860811', '#67000d',
])

percorso_file_Rusca = '/home/cfmi.arpal.org/daniele.carnevale/Documenti/SQL_Developer/df_grafico_stile_Rusca.csv'
# percorso_file_Rusca = f'{cartella_lavoro}/df_grafico_stile_Rusca.csv'

# %%
#  _____     _           _      _
# |_   _|  _| |_ ___ _ _(_)__ _| |
#   | || || |  _/ _ \ '_| / _` | |
#   |_| \_,_|\__\___/_| |_\__,_|_|

### Tutorial https://matplotlib.org/matplotblog/posts/warming-stripes/
### e anche: https://chatgpt.com/c/67ea5e61-78d4-8005-aae0-9f9beb0b7eaa

first, last = 1850, 2018
first_ref, last_ref, lim = 1971, 2000, 0.7
# print(last_ref - first_ref) # è un trentennio

df = pd.read_fwf(
    'HadCRUT.4.6.0.0.annual_ns_avg.txt',
    index_col=0,
    usecols=(0, 1),
    names=['year', 'anomaly'],
    header=None,
)

anomaly = df.loc[first:last, 'anomaly'].dropna()
reference = anomaly.loc[first_ref:last_ref].mean()

### Plot
fig = plt.figure(figsize=(6, 2))

ax = fig.add_axes([0, 0, 1, 1])

col = PatchCollection([
    Rectangle((y, 0), 1, 1)
    for y in range(first, last + 1)
])

col.set_array(anomaly)
col.set_cmap(cmap)
col.set_clim(reference - lim, reference + lim) # reference non è proprio 0

ax.add_collection(col)
ax.set_ylim(0, 1)
ax.set_xlim(first, last + 1)
ax.tick_params(labelleft=False, left=False)

ax.set_title('Mean Temperature (°C) Climate Stripes', fontsize=8)
plt.savefig('./stripes_tutorial.png', dpi=300, format='png', bbox_inches='tight')

plt.show()
plt.close()

# %%
#  _    _               _                                _ _
# | |  (_)__ _ _  _ _ _(_)__ _   __ _ _ _  _ _ _  _ __ _| (_)
# | |__| / _` | || | '_| / _` | / _` | ' \| ' \ || / _` | | |
# |____|_\__, |\_,_|_| |_\__,_| \__,_|_||_|_||_\_,_\__,_|_|_|
#        |___/

first, last = 2003, 2025 # last è incluso
first_ref, last_ref, lim = first + 0 , last - 3, 2 # lim in gradi
print(first_ref, last_ref) # è solo un decennio

df = pd.read_csv(percorso_file_Rusca, index_col=0, parse_dates=True)
df = df.groupby(df.index.year).mean()
df.index.name = ''


def f_calcolo_anomalie_annuali(df, first, last, first_ref, last_ref, lim):
    """Ritorna l'anomalia e la reference.

    Parameters
    ----------
    df : pandas.core.frame.DataFrame
        Una colonna dal nome 'anomaly' che contiene le anomalie annuali. Ogni riga è un anno.
    first : int
        Anno iniziale.
    last : int
        Anno finale (incluso).
    first_ref : int
        Anno iniziale del periodo di riferimento.
    last_ref : int
        Anno finale del periodo di riferimento (incluso).
    lim : float
        Limite assoluto di variazione di anomalia di temperatura per clippare i colori (non usato).

    Returns
    -------
    anomaly : pandas.core.series.Series
        Anomalie annuali.
    reference : np.float
        Anomalia di riferimento.

    """
    df_anomaly = pd.DataFrame()

    try:
        media_ref = float(df.loc[first_ref:last_ref + 1].mean().iloc[0])
    except AttributeError:
        media_ref = float(df.loc[first_ref:last_ref + 1].mean())
        
    # media_ref = 13.9815889194988 # climatologica 1991-2020

    for anno in range(first, last + 1):
        try:
            df_anomaly.loc[anno, 'anomaly'] = float(df.loc[anno].iloc[0]) - media_ref
        except AttributeError:
            df_anomaly.loc[anno, 'anomaly'] = float(df.loc[anno]) - media_ref

    anomaly = df_anomaly.loc[first:last, 'anomaly']
    reference = df_anomaly.loc[first_ref:last_ref].mean()

    return anomaly, reference

anomaly, reference = f_calcolo_anomalie_annuali(df, first, last, first_ref, last_ref, lim)

###################################
###################################

### Plot
fig = plt.figure(figsize=(6, 2))

ax = fig.add_axes([0, 0, 1, 1])

col = PatchCollection([Rectangle((y, 0), 1, 1) for y in range(first, last + 1)])

col.set_array(anomaly)
col.set_cmap(cmap)
# col.set_clim(reference - lim, reference + lim) # reference non è proprio 0
col.set_clim(-2, 2)
ax.add_collection(col)

ax.set_ylim(0, 1)
ax.set_xlim(first, last + 1)

ax.set_xticks([y + 0.5 for y in range(first, last + 1)])
ax.set_xticklabels(range(first, last + 1), fontsize=6)
ax.tick_params(axis='x', rotation=45)
ax.tick_params(labelleft=False, left=False)

cbar_ax = fig.add_axes([1.02, 0.0, 0.02, 1])
cbar = fig.colorbar(col, cax=cbar_ax, orientation='vertical')
cbar.set_ticks(np.arange(-2, 2.5, 0.5))

ax.set_title(f'Anomalia media di temperatura in Liguria rispetto alla media del periodo {first_ref}-{last_ref} - Climate Stripes', fontsize=8)
plt.savefig('./stripes_liguria.png', dpi=300, format='png', bbox_inches='tight')

plt.show()
plt.close()

# %% Temperatura media annuale in Liguria

nome_t_media = 'temperatura_media_stripes' # temperatura_media_stripes oppure temperatura_media_climatologica

if nome_t_media == 'temperatura_media_stripes':
    t_media = float(df.loc[first_ref:last_ref + 1].mean().iloc[0])
    titolo = f'Temperatura media annuale in Liguria\nrispetto alla media {first_ref}-{last_ref} (linea orizzontale)'

else:
    ### Calcolo la temperatura media climatologica
    titolo = 'Temperatura media annuale in Liguria\nrispetto alla media climatologica 1991-2020 (linea orizzontale)'
    lista_t_medie = []
    for i in os.listdir(f'{cartella_lavoro}/../climatologia/query_clima'):
        df9 = pd.read_csv(f'{cartella_lavoro}/../climatologia/query_clima/{i}', index_col=0, parse_dates=True)['TMEAN']
        lista_t_medie.append(float(df9.mean()))
        
    t_media = float(np.mean(lista_t_medie))

print(t_media)

####################
####################

df = pd.read_csv(percorso_file_Rusca, index_col=0, parse_dates=True)
df = df.groupby(df.index.year).mean()

df = df.iloc[:-1,:]
df.index.name = ''

num_colors = cmap.N
half = num_colors // 2
# norm = TwoSlopeNorm(vmin=df.iloc[:,0].min(), vcenter=t_media, vmax=df.iloc[:,0].max())
norm = TwoSlopeNorm(vmin=t_media-1, vcenter=t_media, vmax=t_media+1)

colors = [cmap(norm(val)) for val in df.iloc[:,0]]

fig, ax = plt.subplots(figsize=(8,4))
bars = ax.bar(df.index, df.iloc[:,0], color=colors, width=0.9, zorder=2)

xmin, xmax = ax.get_xlim()
ax.hlines(y=t_media, xmin=xmin, xmax=xmax, linewidth=0.5, color='k', alpha=0.5)

ax.set_xlim(df.index[0] - 0.6, df.index[-1] + 0.6)
ax.set_ylim(12,15)

ax.set_title(titolo)
ax.grid(axis='y', linestyle='--', alpha=0.3, linewidth=0.7)
ax.set_ylabel('Temperatura [°C]')
ax.set_xticks(df.index)
ax.tick_params(axis='x', labelsize=6, rotation=45)

plt.savefig(f'./t_media_Liguria_{nome_t_media}.png', dpi=300, format='png', bbox_inches='tight')

plt.show()
plt.close()

# %%
#   ___                _                _    _                           _ _
#  / __|__ _ _ __  ___| |_  _ ___  __ _| |_ (_)  __ _ _ _  _ _ _  _ __ _| (_)
# | (__/ _` | '_ \/ _ \ | || / _ \/ _` | ' \| | / _` | ' \| ' \ || / _` | | |
#  \___\__,_| .__/\___/_|\_,_\___/\__, |_||_|_| \__,_|_||_|_||_\_,_\__,_|_|_|
#           |_|                   |___/

first, last = 2003, 2025 # last è incluso
first_ref, last_ref, lim = first + 5 , last - 5, 2 # lim in gradi
# print(last_ref - first_ref) è solo un decennio

### !!! I dataframe devo riestrarli

stazioni = ['IMPER', 'CFUNZ', 'INASV', 'SPZIA']
dict_nome_codici_stazioni = {'IMPER': 'Imperia - Oss. Meteosismico',
                             'CFUNZ': 'Genova - Centro Funzionale',
                             'INASV': 'Savona - Istituto Nautico',
                             'SPZIA': 'La Spezia'}

lista_df_stazioni = []

for stazione in stazioni:
    print(stazione)

    query = f"""
    select
    data_1h.code,
    to_char(data_1h.dtrf, 'YYYY-MM-DD HH24:MI:SS') as tempo,

    tempm/10 as TMEAN

    from data_1h, anag where
    data_1h.code = anag.code and
    data_1h.code = '{stazione}' and
    anag.region = 'LIGURIA' and
    data_1h.dtrf between to_date('200301010000', 'YYYYMMDDHH24MI') and to_date('202601010000', 'YYYYMMDDHH24MI')
    """

    df_query = pd.read_sql(query, con=connessione)
    df_query = df_query.set_index('TEMPO')
    df_query = df_query.dropna()

    df_query.to_csv(f'{cartella_lavoro}/df_{stazione}.csv', index=True, header=True, na_rep=np.nan, mode='w')

    lista_df_stazioni.append(df_query)

dict_anomaly_ref = {x: {} for x in stazioni}

for ind_s, stazione in enumerate(stazioni):
    df = lista_df_stazioni[ind_s]['TMEAN']
    df.index = pd.to_datetime(df.index)
    df = df.groupby(df.index.year).mean()
    df.index.name = ''

    dict_anomaly_ref[stazione]['anomaly'], dict_anomaly_ref[stazione]['reference'] \
        = f_calcolo_anomalie_annuali(df, first, last, first_ref, last_ref, lim)

###################################
###################################

dict_indici_plot_stazioni = {'IMPER': (0, 0), 'CFUNZ': (0, 1), 'INASV': (1, 0), 'SPZIA': (1, 1)}

figura, assi = plt.subplots(nrows=2, ncols=2, figsize=(12, 5))
figura.suptitle('Anomalia media di temperatura (°C) Climate Stripes', fontsize=14, y=0.98, weight='bold')

for chiave, valore in dict_indici_plot_stazioni.items():
    ax = assi[valore[0], valore[1]]

    col = PatchCollection([Rectangle((y, 0), 1, 1) for y in range(first, last + 1)])

    col.set_array(dict_anomaly_ref[chiave]['anomaly'])
    col.set_cmap(cmap)
    # col.set_clim(dict_anomaly_ref[chiave]['reference'] - lim, dict_anomaly_ref[chiave]['reference'] + lim) # reference non è proprio 0
    col.set_clim(-2, 2)
    ax.add_collection(col)

    ax.set_ylim(0, 1)
    ax.set_xlim(first, last + 1)

    ax.tick_params(labelleft=False, left=False)

    if valore[0] == 1:
        ax.set_xticks([y + 0.5 for y in range(first, last + 1)])
        ax.set_xticklabels(range(first, last + 1, 1), fontsize=6)
        ax.tick_params(axis="x", rotation=45)
    else:
        ax.set_xticks([y + 0.5 for y in range(first, last + 1)])
        ax.tick_params(labelbottom=False)

    ax.set_title(dict_nome_codici_stazioni[chiave], fontsize=10)

fig.colorbar(col, ax=assi.ravel().tolist(), orientation='vertical', label="Anomalia [°C]", pad=0.03)
cbar.set_ticks(np.arange(-2, 2.5, 0.5))

plt.savefig('./stripes_liguria_capoluoghi.png', dpi=300, format='png', bbox_inches='tight')
plt.show()
plt.close()

print('\n\nDone')
