"""
Dashboard interactivo — Plantas de generación eléctrica del mundo
Global Power Plant Database (WRI, v1.3.0)

Tarea 4 · Programación para el análisis de datos (203008069) · UNAD
Autor: Carlos Hernando Henao Vargas · Grupo 13

Extensión comunicativa del EDA de la Tarea 3: mismos datos, mismas conclusiones,
presentadas para una audiencia no técnica.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from scipy import stats

# ----------------------------------------------------------------------------
# Configuración general
# ----------------------------------------------------------------------------
st.set_page_config(page_title='Plantas eléctricas del mundo', page_icon='⚡', layout='wide')
sns.set_theme(style='whitegrid', palette='colorblind')

ARCHIVO = 'global_power_plant_database.csv'
COLUMNAS = ['country', 'country_long', 'name', 'capacity_mw', 'latitude', 'longitude',
            'primary_fuel', 'commissioning_year', 'owner', 'generation_gwh_2017']

# Mismo color por combustible que en la Tarea 3 (paleta colorblind de seaborn)
PAL = sns.color_palette('colorblind')
GRIS = (0.6, 0.6, 0.6)
COLOR_COMB = {'Carbón': PAL[0], 'Gas': PAL[1], 'Hidro': PAL[2], 'Eólica': PAL[3],
              'Solar': PAL[4], 'Nuclear': PAL[5], 'Petróleo': PAL[8]}

NOMBRE_COMB = {'Coal': 'Carbón', 'Gas': 'Gas', 'Hydro': 'Hidro', 'Wind': 'Eólica',
               'Solar': 'Solar', 'Nuclear': 'Nuclear', 'Oil': 'Petróleo',
               'Biomass': 'Biomasa', 'Waste': 'Residuos', 'Geothermal': 'Geotérmica',
               'Storage': 'Almacenamiento', 'Cogeneration': 'Cogeneración',
               'Petcoke': 'Coque de petróleo', 'Wave and Tidal': 'Mareomotriz',
               'Other': 'Otro'}

PAIS_ES = {'United States of America': 'Estados Unidos', 'Russia': 'Rusia', 'Japan': 'Japón',
           'Brazil': 'Brasil', 'Germany': 'Alemania', 'France': 'Francia', 'Spain': 'España',
           'United Kingdom': 'Reino Unido', 'Italy': 'Italia', 'Mexico': 'México',
           'Canada': 'Canadá', 'South Korea': 'Corea del Sur', 'Turkey': 'Turquía'}

CORTES = [0, 20, 100, 1000, np.inf]
CATEGORIAS = ['Menor (<20 MW)', 'Mediana (20-100 MW)', 'Grande (100-1.000 MW)',
              'Muy grande (≥1.000 MW)']

PASOS_MW = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 22500]


def color(comb):
    return COLOR_COMB.get(comb, GRIS)


def num(x, dec=0):
    """Formato numérico colombiano: 1.234,5"""
    return f'{x:,.{dec}f}'.replace(',', '§').replace('.', ',').replace('§', '.')


# ----------------------------------------------------------------------------
# Carga de datos (se guarda en caché para no releer el CSV en cada interacción)
# ----------------------------------------------------------------------------
@st.cache_data
def cargar_datos():
    df = pd.read_csv(ARCHIVO, usecols=COLUMNAS, low_memory=False)
    df['combustible'] = df['primary_fuel'].map(NOMBRE_COMB)
    df['pais'] = df['country_long'].replace(PAIS_ES)
    # Años con decimales (plantas de varias unidades) -> año entero, como en la Tarea 3
    df['anio'] = np.floor(df['commissioning_year'])
    df['categoria_capacidad'] = pd.cut(df['capacity_mw'], bins=CORTES, labels=CATEGORIAS, right=False)
    return df


df = cargar_datos()
N_TOTAL = len(df)

# ----------------------------------------------------------------------------
# Sidebar: filtros
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header('Filtros')
    st.caption('Todo el tablero se actualiza con estas opciones.')

    orden_comb = df['combustible'].value_counts().index.tolist()
    comb_sel = st.multiselect('Tecnología (fuente de energía)', orden_comb, default=orden_comb,
                              help='Combustible o recurso principal con el que genera la planta.')

    paises = ['Todos los países'] + sorted(df['pais'].unique())
    pais_sel = st.selectbox('País', paises)

    cap_min, cap_max = st.select_slider(
        'Tamaño de la planta (MW de potencia instalada)', options=PASOS_MW, value=(1, 22500),
        help='1 MW ≈ un parque solar pequeño; 22.500 MW = la represa de las Tres Gargantas (China).')

    anio_min, anio_max = st.slider('Año en que empezó a operar', 1896, 2020, (1896, 2020))
    incluir_sin_anio = st.checkbox('Incluir plantas sin año registrado', value=True,
                                   help='La mitad de las plantas de la base no informa su año.')

    st.divider()
    st.caption('Fuente: Global Power Plant Database v1.3.0 — World Resources Institute (WRI).')


def aplicar_filtros(datos, combustibles, usar_combustible=True):
    m = datos['capacity_mw'].between(cap_min, cap_max)
    if usar_combustible:
        m &= datos['combustible'].isin(combustibles)
    if pais_sel != 'Todos los países':
        m &= datos['pais'] == pais_sel
    en_rango = datos['anio'].between(anio_min, anio_max)
    m &= (en_rango | datos['anio'].isna()) if incluir_sin_anio else en_rango
    return datos[m]


dff = aplicar_filtros(df, comb_sel)

# ----------------------------------------------------------------------------
# Encabezado
# ----------------------------------------------------------------------------
st.title('⚡ ¿Cómo se produce la electricidad en el mundo?')
st.markdown(
    'Análisis de **34.936 centrales eléctricas de 167 países** (*Global Power Plant Database*, '
    'WRI). Use los filtros de la izquierda para explorar por tecnología, país, tamaño y antigüedad.')
st.caption(f'Plantas que cumplen los filtros: **{num(len(dff))}** de {num(N_TOTAL)} '
           f'({num(len(dff) / N_TOTAL * 100, 1)} %).')

if dff.empty:
    st.warning('Ninguna planta cumple los filtros elegidos. Amplíe el rango o agregue tecnologías.')
    st.stop()

tab_exp, tab_vis, tab_est, tab_hal = st.tabs(
    ['Exploración de datos', 'Visualizaciones', 'Validación estadística', 'Hallazgos'])

# ----------------------------------------------------------------------------
# 1. Exploración de datos
# ----------------------------------------------------------------------------
with tab_exp:
    st.subheader('Exploración de datos')
    cap = dff['capacity_mw']
    # Fila 1: las tres métricas que pide la guía (conteo, media, desviación estándar)
    c1, c3, c4 = st.columns(3)
    c1.metric('Plantas (registros)', num(len(dff)),
              f'{num(len(dff) / N_TOTAL * 100, 1)} % del total', delta_color='off')
    c3.metric('Tamaño promedio', f'{num(cap.mean(), 1)} MW')
    c4.metric('Desviación estándar', f'{num(cap.std(), 1)} MW' if len(dff) > 1 else '—',
              help='Qué tanto se alejan los tamaños del promedio. Si es mucho mayor que el '
                   'promedio, las plantas son muy distintas entre sí.')
    # Fila 2: métricas complementarias
    c2, c5, _ = st.columns(3)
    c2.metric('Potencia total', f'{num(cap.sum() / 1000, 1)} GW')
    c5.metric('Tamaño típico (mediana)', f'{num(cap.median(), 1)} MW',
              help='La mitad de las plantas es más pequeña que este valor. Describe mejor a la '
                   '"planta típica" que el promedio, que lo inflan unas pocas plantas gigantes.')

    st.markdown('**Resumen por tecnología**')
    resumen = (dff.groupby('combustible')['capacity_mw']
                  .agg(Plantas='count', Promedio_MW='mean', Mediana_MW='median',
                       Desv_estandar_MW='std', Total_GW='sum')
                  .sort_values('Total_GW', ascending=False))
    resumen['Total_GW'] /= 1000
    resumen.index.name = 'Tecnología'
    st.dataframe(resumen, width='stretch', column_config={
        'Promedio_MW': st.column_config.NumberColumn('Promedio (MW)', format='%.1f'),
        'Mediana_MW': st.column_config.NumberColumn('Mediana (MW)', format='%.1f'),
        'Desv_estandar_MW': st.column_config.NumberColumn('Desv. estándar (MW)', format='%.1f'),
        'Total_GW': st.column_config.NumberColumn('Potencia total (GW)', format='%.1f')})

    st.markdown('**Detalle de las plantas** (ordenadas de mayor a menor potencia)')
    tabla = (dff[['name', 'pais', 'combustible', 'capacity_mw', 'anio', 'generation_gwh_2017', 'owner']]
             .sort_values('capacity_mw', ascending=False)
             .rename(columns={'name': 'Planta', 'pais': 'País', 'combustible': 'Tecnología',
                              'capacity_mw': 'Potencia (MW)', 'anio': 'Año de operación',
                              'generation_gwh_2017': 'Generación 2017 (GWh)', 'owner': 'Propietario'}))
    st.dataframe(tabla, width='stretch', hide_index=True, height=380, column_config={
        'Año de operación': st.column_config.NumberColumn(format='%d'),
        'Generación 2017 (GWh)': st.column_config.NumberColumn(format='%.1f')})
    st.download_button('Descargar datos filtrados (CSV)', tabla.to_csv(index=False).encode('utf-8'),
                       'plantas_filtradas.csv', 'text/csv')
    st.caption('Celdas vacías = dato no reportado por la fuente. Solo el 18–28 % de las plantas '
               'informa su generación real, y la mitad no informa su año de operación.')

# ----------------------------------------------------------------------------
# 2. Visualizaciones (gráficos de la Tarea 3, Parte 3, ahora filtrables)
# ----------------------------------------------------------------------------
with tab_vis:
    st.subheader('Visualizaciones')
    st.caption('Cada tecnología conserva siempre el mismo color. Paleta apta para daltonismo.')

    # --- 3.1 Barras: plantas (o potencia) por tecnología ---
    col_a, col_b = st.columns(2)
    with col_a:
        medida = st.radio('Medir por:', ['Número de plantas', 'Potencia total (GW)'], horizontal=True)
        if medida == 'Número de plantas':
            serie = dff['combustible'].value_counts()
            xlabel = 'Número de plantas'
        else:
            serie = dff.groupby('combustible')['capacity_mw'].sum().div(1000).sort_values(ascending=False)
            xlabel = 'Potencia instalada (GW)'
        fig, ax = plt.subplots(figsize=(7, 5))
        ax.barh(serie.index, serie.values, color=[color(c) for c in serie.index])
        ax.invert_yaxis()
        ax.set_title(f'{medida} por tecnología')
        ax.set_xlabel(xlabel)
        ax.set_ylabel('Tecnología')
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption('Cambie entre "plantas" y "potencia": la solar gana en número de plantas, '
                   'pero el carbón y el gas ganan en potencia.')

    # --- 3.2 Boxplot: tamaño de las plantas por tecnología ---
    with col_b:
        validos = dff['combustible'].value_counts()
        validos = validos[validos >= 5].index
        caja = dff[dff['combustible'].isin(validos)]
        if caja.empty:
            st.info('Se necesitan al menos 5 plantas por tecnología para dibujar las cajas.')
        else:
            orden = caja.groupby('combustible')['capacity_mw'].median().sort_values(ascending=False).index
            fig, ax = plt.subplots(figsize=(7, 5.6))
            sns.boxplot(data=caja, y='combustible', x='capacity_mw', order=orden, hue='combustible',
                        palette={c: color(c) for c in orden}, legend=False, fliersize=1.5,
                        linewidth=1, ax=ax)
            ax.set_xscale('log')
            ax.set_title('Tamaño de las plantas según su tecnología')
            ax.set_xlabel('Potencia por planta (MW, escala logarítmica)')
            ax.set_ylabel('Tecnología')
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            st.caption('Cada caja reúne a la mitad central de las plantas; la raya interior es el '
                       'tamaño típico. Los puntos son plantas excepcionalmente grandes (reales, no errores).')

    st.divider()

    # --- 3.4 Dispersión: potencia contra generación real ---
    col_c, col_d = st.columns(2)
    with col_c:
        disp = dff[dff['generation_gwh_2017'] > 0]
        if len(disp) < 10:
            st.info('Con estos filtros hay muy pocas plantas que reporten su generación real de 2017.')
        else:
            disp = disp.assign(grupo=disp['combustible'].where(
                disp['combustible'].isin(['Carbón', 'Gas', 'Hidro', 'Eólica', 'Solar', 'Nuclear']), 'Otros'))
            fig, ax = plt.subplots(figsize=(7, 5.5))
            # 'Otros' primero para que quede al fondo, como en la Tarea 3
            for comb in ['Otros', 'Solar', 'Eólica', 'Hidro', 'Gas', 'Carbón', 'Nuclear']:
                sub = disp[disp['grupo'] == comb]
                if sub.empty:
                    continue
                ax.scatter(sub['capacity_mw'], sub['generation_gwh_2017'], s=9, alpha=0.5,
                           color=color(comb), label=f'{comb} ({num(len(sub))})', edgecolors='none')
            x_ref = np.array([max(disp['capacity_mw'].min(), 0.5), disp['capacity_mw'].max()])
            ax.plot(x_ref, x_ref * 8.76, 'k--', linewidth=1, label='Máximo posible (100 % del año)')
            ax.set_xscale('log')
            ax.set_yscale('log')
            ax.set_title(f'Potencia instalada vs. electricidad producida en 2017 (n = {num(len(disp))})')
            ax.set_xlabel('Potencia instalada (MW, escala log)')
            ax.set_ylabel('Electricidad producida en 2017 (GWh, escala log)')
            handles, labels = ax.get_legend_handles_labels()
            ax.legend(handles[::-1], labels[::-1], fontsize=7, markerscale=2, loc='upper left')
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            st.caption('Más potencia suele ir con más producción, pero no en la misma medida para todas: '
                       'las plantas cerca de la línea punteada funcionan casi todo el año. '
                       f'Ojo: {num((disp["country"] == "USA").mean() * 100)} % de estos puntos son de EE. UU.')

    # --- 3.7 Tendencia: potencia acumulada por tecnología ---
    with col_d:
        tiempo = dff.dropna(subset=['anio'])
        principales = [c for c in ['Carbón', 'Gas', 'Hidro', 'Eólica', 'Solar', 'Nuclear']
                       if c in tiempo['combustible'].unique()]
        if tiempo.empty or not principales:
            st.info('No hay plantas con año de operación registrado para estos filtros.')
        else:
            acumulada = (tiempo[tiempo['combustible'].isin(principales)]
                         .pivot_table(index='anio', columns='combustible', values='capacity_mw',
                                      aggfunc='sum', fill_value=0)
                         .reindex(range(int(tiempo['anio'].min()), int(tiempo['anio'].max()) + 1),
                                  fill_value=0)
                         .cumsum() / 1000)
            fig, ax = plt.subplots(figsize=(7, 5.5))
            for comb in principales:
                ax.plot(acumulada.index, acumulada[comb], linewidth=2, color=color(comb), label=comb)
            ax.set_title('Potencia acumulada en operación, por tecnología')
            ax.set_xlabel('Año')
            ax.set_ylabel('Potencia acumulada (GW)')
            ax.legend(title='Tecnología', loc='upper left')
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            st.caption('Solo cuenta plantas que siguen registradas y con año conocido; las plantas '
                       'ya desmanteladas no aparecen, así que el pasado está subestimado.')

    st.divider()

    # --- 3.8 Barras combinadas: país × tecnología ---
    top = dff.groupby('pais')['capacity_mw'].sum().nlargest(6).index
    comb_top = [c for c in ['Carbón', 'Gas', 'Hidro', 'Nuclear', 'Eólica', 'Solar']
                if c in dff['combustible'].unique()]
    tabla_pc = (dff[dff['pais'].isin(top) & dff['combustible'].isin(comb_top)]
                .groupby(['pais', 'combustible'])['capacity_mw'].sum().div(1000)
                .rename('GW').reset_index())
    if not tabla_pc.empty:
        fig, ax = plt.subplots(figsize=(13, 5))
        sns.barplot(data=tabla_pc, x='pais', y='GW', hue='combustible', order=list(top),
                    hue_order=comb_top, palette={c: color(c) for c in comb_top}, ax=ax)
        titulo = ('Potencia instalada por país y tecnología (6 países con más potencia)'
                  if pais_sel == 'Todos los países' else f'Potencia instalada por tecnología — {pais_sel}')
        ax.set_title(titulo)
        ax.set_xlabel('País')
        ax.set_ylabel('Potencia instalada (GW)')
        ax.legend(title='Tecnología')
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption('Cada país tiene una "huella" distinta: China depende del carbón, EE. UU. del gas '
                   'y Brasil del agua. Elija "Colombia" en el filtro de país para ver su perfil.')

# ----------------------------------------------------------------------------
# 3. Validación estadística (prueba t de Welch de la Tarea 3, Parte 1)
# ----------------------------------------------------------------------------
with tab_est:
    st.subheader('Validación estadística')
    st.markdown(
        '**Pregunta:** ¿las plantas de **carbón** son realmente más grandes que las de **gas**, '
        'o la diferencia que vemos podría ser pura casualidad?')

    # Resultado de la Tarea 3 (base completa, sin filtros)
    carbon_all = df.loc[df['primary_fuel'] == 'Coal', 'capacity_mw']
    gas_all = df.loc[df['primary_fuel'] == 'Gas', 'capacity_mw']
    t_all, p_all = stats.ttest_ind(carbon_all, gas_all, equal_var=False)

    st.markdown('#### Resultado con toda la base de datos (Tarea 3)')
    k1, k2, k3 = st.columns(3)
    k1.metric('Planta de carbón promedio', f'{num(carbon_all.mean())} MW', f'{num(len(carbon_all))} plantas',
              delta_color='off')
    k2.metric('Planta de gas promedio', f'{num(gas_all.mean())} MW', f'{num(len(gas_all))} plantas',
              delta_color='off')
    k3.metric('Diferencia', f'{num(carbon_all.mean() - gas_all.mean())} MW',
              f'{num(carbon_all.mean() / gas_all.mean(), 1)} veces más grande', delta_color='off')
    st.success(
        '**En lenguaje sencillo:** una planta de carbón típica es más del doble de grande que una de gas, '
        'y esa diferencia es real, no casualidad. Si en verdad ambas tecnologías tuvieran el mismo tamaño, '
        'sería prácticamente imposible (menos de una posibilidad en un millón) encontrar una diferencia '
        'tan grande con miles de plantas medidas. Tiene sentido técnico: el carbón se usa en grandes '
        'centrales que funcionan todo el día, mientras el gas incluye muchas turbinas pequeñas de respaldo.')

    fig, ax = plt.subplots(figsize=(9, 3.2))
    datos_t = df[df['primary_fuel'].isin(['Coal', 'Gas'])]
    sns.boxplot(data=datos_t, x='capacity_mw', y='combustible', order=['Carbón', 'Gas'], hue='combustible',
                palette={'Carbón': color('Carbón'), 'Gas': color('Gas')}, legend=False, fliersize=1.5, ax=ax)
    ax.set_xscale('log')
    ax.set_title('Tamaño de las plantas de carbón y de gas (toda la base)')
    ax.set_xlabel('Potencia por planta (MW, escala logarítmica)')
    ax.set_ylabel('')
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    with st.expander('Detalle técnico de la prueba'):
        t_log, p_log = stats.ttest_ind(np.log10(carbon_all), np.log10(gas_all), equal_var=False)
        st.markdown(
            f'- Prueba **t de Welch** (`scipy.stats.ttest_ind`, `equal_var=False`), porque las dos '
            f'tecnologías tienen dispersiones distintas (desv. {num(carbon_all.std())} vs. '
            f'{num(gas_all.std())} MW).\n'
            f'- H0: la capacidad media del carbón y del gas es igual. H1: es diferente. α = 0,05.\n'
            f'- Estadístico t = {t_all:.2f}; p-value = {p_all:.1e} → se rechaza H0.\n'
            f'- Verificación de robustez sobre log10(capacidad): t = {t_log:.2f}; p-value = {p_log:.1e}.\n'
            f'- Con muestras tan grandes casi cualquier diferencia resulta "significativa"; lo relevante '
            f'es que aquí la diferencia también es grande en la práctica (≈ '
            f'{num(carbon_all.mean() - gas_all.mean())} MW).')

    # Misma prueba con los filtros de país, tamaño y año del sidebar
    st.markdown('#### ¿Se mantiene con los filtros actuales?')
    st.caption('Aplica los filtros de país, tamaño y año (no el de tecnología, porque la prueba '
               'compara siempre carbón contra gas).')
    base_t = aplicar_filtros(df, comb_sel, usar_combustible=False)
    carbon_f = base_t.loc[base_t['primary_fuel'] == 'Coal', 'capacity_mw']
    gas_f = base_t.loc[base_t['primary_fuel'] == 'Gas', 'capacity_mw']
    if min(len(carbon_f), len(gas_f)) < 10:
        st.info(f'No hay suficientes plantas para comparar (carbón: {len(carbon_f)}, gas: {len(gas_f)}; '
                'se necesitan al menos 10 de cada una).')
    else:
        t_f, p_f = stats.ttest_ind(carbon_f, gas_f, equal_var=False)
        f1, f2, f3 = st.columns(3)
        f1.metric('Carbón promedio', f'{num(carbon_f.mean())} MW', f'{num(len(carbon_f))} plantas',
                  delta_color='off')
        f2.metric('Gas promedio', f'{num(gas_f.mean())} MW', f'{num(len(gas_f))} plantas', delta_color='off')
        f3.metric('Diferencia', f'{num(carbon_f.mean() - gas_f.mean())} MW')
        if p_f < 0.05:
            mayor = 'carbón' if carbon_f.mean() > gas_f.mean() else 'gas'
            st.success(f'Con estos filtros la diferencia también es real: las plantas de **{mayor}** son '
                       f'más grandes, y es muy poco probable que sea casualidad (t = {t_f:.1f}; '
                       f'p = {p_f:.1e}).')
        else:
            st.warning('Con estos filtros **no hay evidencia suficiente** para afirmar que una tecnología '
                       f'tenga plantas más grandes que la otra (t = {t_f:.1f}; p = {p_f:.2f}). '
                       'La diferencia observada podría deberse al azar.')

# ----------------------------------------------------------------------------
# 4. Hallazgos — narrativa para audiencia no técnica (base completa)
# ----------------------------------------------------------------------------
with tab_hal:
    st.subheader('Hallazgos: lo que dicen los datos, en palabras sencillas')
    st.caption('Esta sección resume el análisis con toda la base de datos; no cambia con los filtros.')

    st.markdown('### ¿Qué analicé?')
    st.markdown(
        'Una base de datos pública del World Resources Institute con casi **35.000 centrales eléctricas** '
        'de 167 países. Para cada una dice qué fuente de energía usa (sol, viento, agua, carbón, gas, '
        'nuclear…), cuánta potencia tiene, en qué país está, desde qué año funciona y, en algunos casos, '
        'cuánta electricidad produjo. La potencia se mide en megavatios (MW): es el "tamaño del motor" '
        'de la planta, no lo que realmente produce.')

    st.markdown('### ¿Qué encontré?')
    st.markdown(
        '1. **Pocas plantas gigantes concentran la mayor parte de la potencia.** La mitad de las '
        'plantas son pequeñas (menos de 20 MW) y entre todas apenas suman el 2 % de la potencia mundial. '
        'En cambio, menos del 5 % de las plantas, las de más de 1.000 MW, reúnen más de la mitad.\n'
        '2. **La tecnología define el tamaño.** Una planta de carbón típica es más del doble de grande '
        'que una de gas, y esa diferencia es real, no casualidad. Los parques solares son los más '
        'numerosos, pero también los más pequeños.\n'
        '3. **Más potencia no significa producir lo mismo.** Las plantas más grandes tienden a producir '
        'más electricidad, pero cuánto producen depende mucho de su tecnología: con el mismo tamaño, '
        'una nuclear produce unas cuatro veces más que un parque solar, porque funciona día y noche.\n'
        '4. **El carbón sigue dominando, pero lo nuevo empieza a ser distinto.** El carbón es la fuente '
        'con más potencia instalada, impulsado sobre todo por China. Sin embargo, la entrada de plantas '
        'de carbón nuevas cae con fuerza desde 2016 y, en 2019, la eólica fue la tecnología que más '
        'potencia nueva sumó.\n'
        '5. **Los datos tienen vacíos importantes.** La mitad de las plantas no informa su año de '
        'operación, la mayoría no informa cuánto produce y Estados Unidos aporta más de una cuarta '
        'parte de los registros.')

    g1, g2 = st.columns(2)
    with g1:
        conteo = df['categoria_capacidad'].value_counts(sort=False)
        potencia = df.groupby('categoria_capacidad', observed=True)['capacity_mw'].sum()
        pct = pd.DataFrame({'% de las plantas': conteo / conteo.sum() * 100,
                            '% de la potencia': potencia / potencia.sum() * 100})
        etiquetas = ['Pequeñas\n(<20 MW)', 'Medianas\n(20–100 MW)', 'Grandes\n(100–1.000 MW)',
                     'Gigantes\n(≥1.000 MW)']
        fig, ax = plt.subplots(figsize=(7, 4.8))
        x = np.arange(len(pct))
        ax.bar(x - 0.2, pct['% de las plantas'], 0.4, label='Parte de las plantas', color='#9ecae1')
        ax.bar(x + 0.2, pct['% de la potencia'], 0.4, label='Parte de la potencia', color='#08519c')
        for i, (a, b) in enumerate(pct.values):
            ax.text(i - 0.2, a + 1, f'{num(a)} %', ha='center', fontsize=9)
            ax.text(i + 0.2, b + 1, f'{num(b)} %', ha='center', fontsize=9)
        ax.set_xticks(x, etiquetas)
        ax.set_ylabel('Porcentaje del total mundial')
        ax.set_title('Muchas plantas pequeñas, pocas gigantes que\nconcentran más de la mitad de la potencia')
        ax.set_ylim(0, 65)
        ax.legend()
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with g2:
        prod = df[df['generation_gwh_2017'] > 0].copy()
        prod['uso'] = prod['generation_gwh_2017'] * 1000 / (prod['capacity_mw'] * 8760) * 100
        uso = (prod.groupby('combustible')['uso'].median()
                   .loc[['Nuclear', 'Carbón', 'Hidro', 'Eólica', 'Gas', 'Solar']].sort_values())
        fig, ax = plt.subplots(figsize=(7, 4.8))
        ax.barh(uso.index, uso.values, color=[color(c) for c in uso.index])
        for i, v in enumerate(uso.values):
            ax.text(v + 1, i, f'{num(v)} %', va='center', fontsize=10)
        ax.set_xlim(0, 100)
        ax.set_xlabel('Porcentaje de lo máximo que podría producir en un año')
        ax.set_ylabel('')
        ax.set_title('Con el mismo tamaño, unas tecnologías\nproducen mucho más que otras')
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption('Planta típica de cada tecnología que reportó su producción de 2017.')

    st.markdown('### ¿Qué significa?')
    st.markdown(
        '- Contar plantas engaña: un país con miles de paneles solares puede tener menos potencia que '
        'otro con una sola represa grande. Para comparar hay que mirar la potencia y, mejor aún, la '
        'electricidad producida.\n'
        '- Como cada tecnología tiene un tamaño y un ritmo de trabajo distintos, reemplazar una central '
        'de carbón no se hace con la misma potencia en paneles solares: se necesita bastante más '
        'potencia renovable, o sistemas de respaldo, para producir la misma energía.\n'
        '- El cambio hacia energías limpias ya empezó en lo nuevo, pero el parque existente sigue '
        'siendo mayoritariamente fósil, y cambiarlo tomará décadas.\n'
        '- Por los vacíos de información, estas cifras describen bien el panorama general, pero no '
        'sirven por sí solas para decisiones sobre un país o una planta específica.')

    st.markdown('### ¿Qué se recomendaría?')
    st.markdown(
        '1. **Medir por energía producida, no solo por potencia instalada**, al comparar tecnologías, '
        'proyectos o países.\n'
        '2. **Al planear proyectos solares o eólicos, incluir almacenamiento o respaldo** desde el '
        'diseño, porque producen solo una parte del día o del año.\n'
        '3. **Diversificar las fuentes** en sistemas muy dependientes de una sola: en Colombia, casi la '
        'mitad de las plantas registradas son hidroeléctricas, lo que expone al país a los años secos.\n'
        '4. **Completar esta base con fuentes oficiales** (en Colombia, XM y la UPME) antes de tomar '
        'decisiones locales, dados los vacíos de información.')

st.divider()
st.caption('Carlos Hernando Henao Vargas · Programación para el análisis de datos (203008069) · '
           'UNAD · Grupo 13 · 2026')
