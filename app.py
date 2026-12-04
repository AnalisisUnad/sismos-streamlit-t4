"""Visualización de la Tarea 3: Significant Earthquakes, 1965–2016."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy.stats import ttest_ind

st.set_page_config(page_title="Sismos en perspectiva", page_icon="🌐", layout="wide")
HERE = Path(__file__).resolve().parent
LABELS = {"Earthquake":"Terremoto", "Nuclear Explosion":"Explosión nuclear",
          "Explosion":"Explosión", "Rock Burst":"Estallido de roca"}
PLOT_LABELS = {"Magnitude":"Magnitud", "Depth":"Profundidad (km)", "Year":"Año",
    "Depth Seismic Stations":"Estaciones para profundidad",
    "Magnitude Seismic Stations":"Estaciones para magnitud", "Tipo":"Tipo de evento"}

st.markdown("""
<style>
[data-testid="stSidebar"] {background: #eaf4f4;}
.block-container {padding-top: 2.8rem; padding-bottom: 3rem; max-width: 1450px;}
.hero {background: linear-gradient(120deg,#0d2e42,#096a6f);color:#fff;padding:1.35rem 1.65rem;border-radius:18px;margin-bottom:1.15rem;}
.hero h1 {color:#fff;font-size:2.18rem;line-height:1.13;margin:0;padding:0;}
.hero p {color:#cde8e8;margin:.6rem 0 0;font-size:1.02rem;}
.eyebrow {letter-spacing:.14em;color:#b7e3dc;font-weight:700;font-size:.73rem;margin-bottom:.53rem;}
[data-testid="stMetric"] {background:#eef6f7;border:1px solid #c9e4e5;border-radius:13px;padding:.58rem .82rem;}
[data-testid="stMetricValue"] {color:#103a4e;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def cargar(ruta):
    required = ['Date','Type','Magnitude','Depth','Latitude','Longitude',
                'Depth Seismic Stations','Magnitude Seismic Stations','ID']
    df = pd.read_csv(ruta, usecols=required)
    for k in required[2:8]:
        df[k] = pd.to_numeric(df[k], errors='coerce')
    df["Year"] = pd.to_datetime(df["Date"], format="mixed", errors="coerce", utc=True).dt.year
    df["Tipo"] = df["Type"].map(LABELS).fillna(df["Type"])
    return df

@st.cache_data
def indicadores_base(df):
    eq = df.loc[df.Type.eq("Earthquake"), "Magnitude"].dropna()
    nu = df.loc[df.Type.eq("Nuclear Explosion"), "Magnitude"].dropna()
    t, p = ttest_ind(eq, nu, equal_var=False)
    cols = ["Depth Seismic Stations","Magnitude Seismic Stations"]
    ambos = df[cols].dropna()
    return {"t":float(t), "p":float(p), "eqn":len(eq), "nun":len(nu),
            "eqm":float(eq.mean()), "num":float(nu.mean()), "pairs":len(ambos), "total":len(df),
            "r":float(ambos.corr().iloc[0,1])}

def filtrar(df, tipo, magnitude):
    mask = df["Magnitude"].between(*magnitude)
    if tipo != "Todos":
        mask &= df["Tipo"].eq(tipo)
    return df.loc[mask].copy()

def number(value, decimals=2):
    if pd.isna(value):
        return "No aplica"
    return f"{value:,.{decimals}f}".replace(",","_").replace(".",",").replace("_",".")

def stylize(fig, altura=315):
    return fig.update_layout(template="plotly_white", height=altura, margin=dict(l=15,r=12,t=52,b=18),
        font=dict(family="Arial", color="#183b4d", size=13),
        title=dict(font=dict(size=17,color="#183b4d")), hoverlabel=dict(namelength=-1))

def visualizaciones(df, frecuencia):
    if df.empty:
        st.warning("No hay registros para los filtros seleccionados. Amplía el rango o cambia el tipo de evento.")
        return
    col1,col2 = st.columns(2)
    a=px.bar(frecuencia,x="Registros",y="Tipo",orientation="h",text="Registros",
        title="Registros según tipo de evento",color_discrete_sequence=["#087e84"])
    col1.plotly_chart(stylize(a.update_layout(yaxis={"categoryorder":"total ascending"})),
        width="stretch",key="tipo")
    b=px.box(df,x="Depth",points="outliers",title="Profundidades registradas",
        labels=PLOT_LABELS,color_discrete_sequence=["#19648c"])
    col2.plotly_chart(stylize(b),width="stretch",key="profundidad")
    col2.caption("La línea central es la mediana. Los puntos señalan profundidades fuera del rango típico del gráfico.")
    anual=(df.dropna(subset=["Year"]).groupby("Year",as_index=False)
           .agg(Registros=("Magnitude","size"),Magnitud_media=("Magnitude","mean")))
    c=px.line(anual,x="Year",y="Registros",markers=True,title="Cuántos eventos registra el catálogo por año",
        hover_data={"Magnitud_media":":.2f"},
        labels={**PLOT_LABELS,"Magnitud_media":"Magnitud media"},color_discrete_sequence=["#396797"])
    col1.plotly_chart(stylize(c),width="stretch",key="anual")
    pares=df[["Depth Seismic Stations","Magnitude Seismic Stations","Magnitude","Tipo"]].dropna()
    if pares.empty:
        col2.info("Estos filtros no dejan registros con ambos conteos de estaciones.")
    else:
        d=px.scatter(pares,x="Depth Seismic Stations",y="Magnitude Seismic Stations",
            color="Magnitude",color_continuous_scale="Tealgrn",hover_data=["Tipo"],
            labels=PLOT_LABELS,title="Estaciones empleadas en ambas estimaciones")
        col2.plotly_chart(stylize(d.update_traces(marker={"size":6,"opacity":.63})),
            width="stretch",key="estaciones")
        col2.caption(f"Solo registros con ambos conteos: {number(len(pares),0)}. Un punto representa un registro.")

def panel_hallazgos(base):
    st.markdown("**¿Qué analicé?** El catálogo histórico reúne 23.412 registros de eventos significativos entre 1965 y 2016. Los registros describen en qué año se observó cada evento, su tipo, su magnitud y su profundidad. El tablero permite pasar de la vista completa a un grupo de interés sin cambiar el catálogo de referencia.")
    st.markdown("**¿Qué encontré?** Los terremotos dominan el conteo. La magnitud media del catálogo ronda 5,88 y la profundidad varía bastante: la mitad de los eventos registra una profundidad de 33 km o menos, pero también hay registros a profundidades mucho mayores. Los años no tienen el mismo número de registros. La comparación de magnitudes entre terremotos y explosiones nucleares no estableció una diferencia clara con este análisis.")
    st.markdown(f"**¿Qué significa?** La profundidad aporta información que la magnitud por sí sola no muestra. En los {number(base['pairs'],0)} eventos con ambos datos disponibles, de un total de {number(base['total'],0)} registros, las dos mediciones tendieron a apoyarse en más estaciones al mismo tiempo. Esto describe cómo se midieron los eventos, no qué causó un sismo ni cuál medición produjo la otra. Un aumento del conteo tampoco demuestra que hayan ocurrido más sismos: la cobertura del monitoreo puede cambiar.")
    st.markdown("**¿Qué recomendaría?** Usa el conteo por tipo y la distribución de profundidades en Visualizaciones para decidir qué grupos vale la pena comparar. Antes de comparar años o zonas, revisa en qué proporción de registros se conoce cuántas estaciones se usaron. Si el objetivo es estimar riesgo, complementa el catálogo con intensidad observada, exposición de la población, infraestructura y daños. Este tablero resume un registro histórico; no es una herramienta de predicción.")

csv = HERE / "database.csv"
if not csv.is_file():
    st.error("No está disponible el archivo database.csv junto a app.py.")
    st.stop()
try:
    df = cargar(csv)
except (ValueError, OSError, pd.errors.ParserError):
    st.error("El CSV no tiene el formato esperado. Verifica que sea el catálogo original de la Tarea 3 y conserve sus columnas.")
    st.stop()
if df["Magnitude"].dropna().empty or not {"Earthquake", "Nuclear Explosion"}.issubset(set(df.dropna(subset=["Magnitude"])["Type"])):
    st.error("El archivo no contiene suficientes categorías con magnitud válida para reproducir la comparación de la Tarea 3.")
    st.stop()
base = indicadores_base(df)
st.markdown('<div class="hero"><div class="eyebrow">CATÁLOGO HISTÓRICO · USGS / NEIC</div><h1>Sismos en perspectiva</h1><p>Eventos significativos de 1965 a 2016: magnitud, profundidad y cobertura de observación</p></div>',unsafe_allow_html=True)
with st.sidebar:
    st.header("Filtros del tablero")
    tipo=st.selectbox("Tipo de evento",["Todos"]+sorted(df["Tipo"].dropna().unique().tolist()))
    magnast=float(df["Magnitude"].min()); magnmax=float(df["Magnitude"].max())
    rango=st.slider("Rango de magnitud",magnast,magnmax,(magnast,magnmax),.1,format="%.1f") if magnast<magnmax else (magnast,magnmax)
    st.caption("Los filtros cambian el conteo, las métricas, la tabla y todos los gráficos interactivos.")
    st.markdown("[Fuente del catálogo](https://www.kaggle.com/datasets/usgs/earthquake-database)")
f=filtrar(df,tipo,rango)
frecuencia=f["Tipo"].value_counts().rename_axis("Tipo").reset_index(name="Registros")
m1,m2,m3=st.columns(3)
m1.metric("Registros visibles",number(len(f),0))
m2.metric("Magnitud media",number(f.Magnitude.mean()))
m3.metric("Desviación estándar de magnitud",number(f.Magnitude.std()) if len(f)>=2 else "No aplica",help="Indica cuánto se alejan las magnitudes de su promedio.")
st.caption(f"Selección activa: {tipo} · Magnitud {number(rango[0],1)} a {number(rango[1],1)}. Catálogo completo: {number(len(df),0)} registros.")
visual,explorar,validar,hallazgos=st.tabs(["Visualizaciones","Exploración de datos","Validación estadística","Hallazgos"])
with visual:
    st.subheader("Qué cambia con la selección")
    visualizaciones(f, frecuencia)
with explorar:
    st.subheader("Registros del catálogo")
    st.dataframe(f[["Date","Tipo","Magnitude","Depth","Latitude","Longitude","ID"]].rename(columns={"Date":"Fecha","Magnitude":"Magnitud","Depth":"Profundidad (km)","Latitude":"Latitud","Longitude":"Longitud"}),
        hide_index=True,width="stretch",key="tabla")
    st.download_button("Descargar la selección en CSV",f.to_csv(index=False).encode("utf-8-sig"),"sismos_filtrados.csv","text/csv",disabled=f.empty)
with validar:
    st.subheader("¿Difiere la magnitud media entre los dos tipos?")
    st.caption("Prueba t de Welch de la Tarea 3, reproducida con el catálogo completo. Esta tarjeta no cambia al mover los filtros.")
    z1,z2,z3=st.columns(3)
    z1.metric("Terremotos",number(base["eqn"],0),f"Media {number(base['eqm'],4)}",delta_color="off")
    z2.metric("Explosiones nucleares",number(base["nun"],0),f"Media {number(base['num'],4)}",delta_color="off")
    z3.metric("Valor p",number(base["p"],6),f"t = {number(base['t'],4)}",delta_color="off")
    st.write("Con el criterio del 5 %, la evidencia no fue suficiente para afirmar que las magnitudes medias difieren. Esto no demuestra igualdad. El catálogo cubre eventos significativos y tiene muchos más terremotos que explosiones nucleares, por lo que no permite extrapolar el resultado a todos los eventos posibles.")
with hallazgos:
    st.subheader("Cómo leer los resultados del catálogo")
    panel_hallazgos(base)
    st.caption("Dos lecturas visuales clave: registros por tipo y distribución de profundidades, disponibles en Visualizaciones en su versión filtrable.")
    if not f.empty:
        ncol,bcol=st.columns(2)
        ncol.plotly_chart(stylize(px.bar(frecuencia,x="Registros",y="Tipo",orientation="h",title="¿Qué tipo aparece más?",color_discrete_sequence=["#087e84"]),275),width="stretch",key="hall_tipo")
        bcol.plotly_chart(stylize(px.histogram(f,x="Depth",nbins=35,title="¿Dónde se concentran las profundidades?",labels=PLOT_LABELS,color_discrete_sequence=["#19648c"]),275),width="stretch",key="hall_depth")
st.caption("Fuente: U.S. Geological Survey / National Earthquake Information Center. Datos distribuidos en Kaggle. Visualización derivada del EDA de la Tarea 3.")
