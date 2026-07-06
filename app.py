import streamlit as st
import pandas as pd
import plotly.express as px

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Biodiversidade - Baixo São Francisco",
    page_icon="🌿",
    layout="wide"
)

# Título Principal
st.title("🌿 Dashboard de Biodiversidade: Baixo São Francisco")
st.markdown("Análise exploratória de ocorrências de plantas registradas na plataforma **SiBBr / GBIF**.")

# Carregar os dados
@st.cache_data
def load_data():
    df = pd.read_csv("ocorrencias_limpas.csv")
    # Limpeza rápida de coordenadas para o mapa
    df = df.dropna(subset=['lat', 'lon'])
    # Garantir que o ano seja tratado corretamente
    df['year'] = pd.to_numeric(df['year'], errors='coerce')
    return df

df = load_data()

# --- BARRA LATERAL (FILTROS) ---
st.sidebar.header("Filtros")

# Filtro de Estado
estados = st.sidebar.multiselect(
    "Selecione o Estado:",
    options=df['estado'].dropna().unique(),
    default=df['estado'].dropna().unique()
)

# Filtro de Família
familias_disponiveis = df[df['estado'].isin(estados)]['family'].dropna().unique()
familias = st.sidebar.multiselect(
    "Selecione a Família Botânica:",
    options=sorted(familias_disponiveis),
    default=[]
)

# Aplicando os filtros ao DataFrame
df_filtered = df[df['estado'].isin(estados)]
if familias:
    df_filtered = df_filtered[df_filtered['family'].isin(familias)]

# --- HIGHLIGHTS / METRICAS KPINs ---
total_registros = df_filtered.shape[0]
total_especies = df_filtered['species'].nunique()
total_familias = df_filtered['family'].nunique()
total_generos = df_filtered['genus'].nunique()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Ocorrências", f"{total_registros:,}")
col2.metric("Espécies Únicas", f"{total_especies:,}")
col3.metric("Famílias", f"{total_familias:,}")
col4.metric("Gêneros", f"{total_generos:,}")

st.markdown("---")

# --- GRÁFICOS: TAXONOMIA E TEMPO ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("🏆 Top 10 Famílias Mais Abundantes")
    top_families = df_filtered['family'].value_counts().head(10).reset_index()
    top_families.columns = ['Família', 'Ocorrências']
    fig_fam = px.bar(top_families, x='Ocorrências', y='Família', orientation='h', 
                     color='Ocorrências', color_continuous_scale='Greens')
    fig_fam.update_layout(yaxis={'categoryorder':'total ascending'}, showlegend=False)
    st.plotly_chart(fig_fam, use_container_width=True)

with col_right:
    st.subheader("📈 Histórico de Coletas ao Longo dos Anos")
    # Filtrando anos válidos para evitar ruído no gráfico (ex: pós 1950)
    df_years = df_filtered[df_filtered['year'] > 1950]['year'].value_counts().reset_index()
    df_years.columns = ['Ano', 'Ocorrências']
    df_years = df_years.sort_values(by='Ano')
    fig_time = px.line(df_years, x='Ano', y='Ocorrências', markers=True,
                       color_discrete_sequence=['#2ca02c'])
    st.plotly_chart(fig_time, use_container_width=True)

st.markdown("---")

# --- DISTRIBUIÇÃO GEOGRÁFICA ---
st.subheader("📍 Mapa de Distribuição das Ocorrências")
if not df_filtered.empty:
    fig_map = px.scatter_mapbox(
        df_filtered, 
        lat="lat", 
        lon="lon", 
        hover_name="species", 
        hover_data=["family", "institution", "year"],
        color="family", 
        zoom=7, 
        height=500
    )
    fig_map.update_layout(mapbox_style="open-street-map")
    fig_map.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
    st.plotly_chart(fig_map, use_container_width=True)
else:
    st.warning("Nenhum dado geográfico disponível para os filtros selecionados.")

st.markdown("---")

# --- TABELA DE DADOS ---
st.subheader("🔍 Visualização dos Dados Filtrados")
st.dataframe(
    df_filtered[['record_id', 'institution', 'family', 'genus', 'species', 'estado', 'year']],
    use_container_width=True
)
