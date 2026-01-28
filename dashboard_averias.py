import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import gspread
from google.oauth2.service_account import Credentials

# Configuración de la página - OPTIMIZADA PARA MÓVILES
st.set_page_config(
    page_title="BRIPPAS San Juan - Averías",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed"  # Sidebar colapsado en móvil
)

# CSS personalizado para móviles
st.markdown("""
    <style>
    /* Optimización para móviles */
    @media (max-width: 768px) {
        .block-container {
            padding: 1rem 0.5rem;
        }
        h1 {
            font-size: 1.5rem !important;
        }
        h2 {
            font-size: 1.2rem !important;
        }
        h3 {
            font-size: 1rem !important;
        }
        .stMetric label {
            font-size: 0.9rem !important;
        }
        .stMetric .metric-value {
            font-size: 1.5rem !important;
        }
    }
    
    /* Estilos generales */
    .main-header {
        background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .kpi-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
        border-left: 4px solid #3b82f6;
    }
    
    .kpi-value {
        font-size: 2rem;
        font-weight: bold;
        color: #1e3a8a;
    }
    
    .kpi-label {
        color: #64748b;
        font-size: 0.9rem;
        margin-top: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Función para conectar con Google Sheets
@st.cache_resource
def conectar_google_sheets():
    """
    Conecta con Google Sheets usando credenciales de servicio
    """
    try:
        # Define los scopes necesarios
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        
        # Carga las credenciales desde Streamlit secrets
        creds = Credentials.from_service_account_info(
            st.secrets["gcp_service_account"],
            scopes=scopes
        )
        
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        st.error(f"Error al conectar con Google Sheets: {e}")
        return None

# Función para cargar datos
@st.cache_data(ttl=300)  # Cache por 5 minutos
def cargar_datos(sheet_url):
    """
    Carga los datos desde Google Sheets
    """
    try:
        client = conectar_google_sheets()
        if client is None:
            return None
        
        # Abre la hoja de cálculo
        sheet = client.open_by_url(sheet_url)
        worksheet = sheet.worksheet("DATOS_UNICOS")  # Hoja con datos filtrados sin duplicados
        
        # Obtiene todos los datos
        data = worksheet.get_all_records()
        df = pd.DataFrame(data)
        
        # Limpieza y transformación de datos
        if 'FECHA DE ATENCION: ‎' in df.columns:
            df['FECHA DE ATENCION: ‎'] = pd.to_datetime(df['FECHA DE ATENCION: ‎'], errors='coerce')
            df['FECHA DE ATENCION'] = df['FECHA DE ATENCION: ‎']  # Crear columna sin espacios
        
        # Normalizar nombres de columnas (remover espacios extras y caracteres especiales)
        df.columns = df.columns.str.strip()
        
        # Convertir columnas numéricas
        numeric_columns_keywords = ['FAMILIAS', 'POBLACIÓN', 'POBLACION', 'METROS', 'HABITANTES']
        
        for col in df.columns:
            # Si la columna contiene alguna palabra clave numérica
            if any(keyword in col.upper() for keyword in numeric_columns_keywords):
                try:
                    # Convertir a numérico, reemplazando errores con 0
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
                except:
                    pass
        
        return df
    except Exception as e:
        st.error(f"Error al cargar datos: {e}")
        return None

# Función para crear KPIs
def mostrar_kpis(df):
    """
    Muestra los KPIs principales en tarjetas
    """
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_averias = len(df)
        st.metric(
            label="📊 Total Averías",
            value=f"{total_averias}",
            delta=None
        )
    
    with col2:
        # Buscar la columna de familias (puede tener caracteres especiales)
        col_familias = None
        for col in df.columns:
            if 'FAMILIAS BENEFICIADAS' in col.upper():
                col_familias = col
                break
        
        familias = 0
        if col_familias and col_familias in df.columns:
            try:
                familias = pd.to_numeric(df[col_familias], errors='coerce').fillna(0).sum()
            except:
                familias = 0
        
        st.metric(
            label="👨‍👩‍👧‍👦 Familias",
            value=f"{int(familias):,}"
        )
    
    with col3:
        # Buscar la columna de población
        col_poblacion = None
        for col in df.columns:
            if 'POBLACIÓN BENEFICIADA' in col.upper():
                col_poblacion = col
                break
        
        poblacion = 0
        if col_poblacion and col_poblacion in df.columns:
            try:
                poblacion = pd.to_numeric(df[col_poblacion], errors='coerce').fillna(0).sum()
            except:
                poblacion = 0
        
        st.metric(
            label="👥 Población",
            value=f"{int(poblacion):,}"
        )
    
    with col4:
        # Buscar la columna de metros
        col_metros = None
        for col in df.columns:
            if 'METROS LINEALES' in col.upper():
                col_metros = col
                break
        
        metros = 0
        if col_metros and col_metros in df.columns:
            try:
                metros = pd.to_numeric(df[col_metros], errors='coerce').fillna(0).sum()
            except:
                metros = 0
        
        st.metric(
            label="📏 Metros Tubería",
            value=f"{metros:.2f}"
        )

# Función para gráfico de estatus
def grafico_estatus(df):
    """
    Crea gráfico de barras para estatus de averías
    """
    # Buscar la columna de estatus
    col_estatus = None
    for col in df.columns:
        if 'ESTATUS DE LA AVERÍA' in col.upper() or 'ESTATUS DE LA AVERIA' in col.upper():
            col_estatus = col
            break
    
    if not col_estatus:
        return None
    
    estatus_counts = df[col_estatus].value_counts()
    
    fig = px.bar(
        x=estatus_counts.index,
        y=estatus_counts.values,
        title="📋 Estatus de Averías",
        labels={'x': 'Estatus', 'y': 'Cantidad'},
        color=estatus_counts.index,
        color_discrete_map={
            'EJECUTADA': '#10b981',
            'EN EJECUCION': '#f59e0b'
        }
    )
    
    fig.update_layout(
        showlegend=False,
        height=400,
        margin=dict(l=20, r=20, t=60, b=20),
        font=dict(size=12)
    )
    
    return fig

# Función para gráfico de tipo de avería
def grafico_tipo_averia(df):
    """
    Crea gráfico de torta para tipos de avería
    """
    # Buscar la columna de tipo de avería
    col_tipo = None
    for col in df.columns:
        if 'TPO DE AVERIA' in col.upper() or 'TIPO DE AVERIA' in col.upper():
            col_tipo = col
            break
    
    if not col_tipo:
        return None
    
    tipo_counts = df[col_tipo].value_counts()
    
    fig = px.pie(
        values=tipo_counts.values,
        names=tipo_counts.index,
        title="💧 Tipo de Avería",
        color_discrete_sequence=['#3b82f6', '#ef4444']
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        textfont_size=12
    )
    
    fig.update_layout(
        height=400,
        margin=dict(l=20, r=20, t=60, b=20),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5
        )
    )
    
    return fig

# Función para gráfico por eje territorial
def grafico_ejes(df):
    """
    Crea gráfico de barras por eje territorial y estatus
    """
    # Buscar columnas
    col_eje = None
    col_estatus = None
    
    for col in df.columns:
        if 'EJE TERRITORIAL' in col.upper():
            col_eje = col
        if 'ESTATUS DE LA AVERÍA' in col.upper() or 'ESTATUS DE LA AVERIA' in col.upper():
            col_estatus = col
    
    if not col_eje or not col_estatus:
        return None
    
    # Filtra nulls
    df_clean = df[df[col_eje].notna()].copy()
    
    # Agrupa por eje y estatus
    eje_estatus = df_clean.groupby([col_eje, col_estatus]).size().reset_index(name='Cantidad')
    
    fig = px.bar(
        eje_estatus,
        x=col_eje,
        y='Cantidad',
        color=col_estatus,
        title="🗺️ Averías por Eje Territorial",
        barmode='group',
        color_discrete_map={
            'EJECUTADA': '#10b981',
            'EN EJECUCION': '#f59e0b'
        }
    )
    
    fig.update_layout(
        height=400,
        margin=dict(l=20, r=20, t=60, b=20),
        xaxis_title="Eje Territorial",
        yaxis_title="Cantidad de Averías",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.3,
            xanchor="center",
            x=0.5
        ),
        font=dict(size=11)
    )
    
    return fig

# Función para gráfico de códigos
def grafico_codigos(df):
    """
    Crea gráfico de barras horizontales para códigos VENAPP/X50
    """
    # Buscar columna de código
    col_codigo = None
    for col in df.columns:
        if 'CODIGO' in col.upper() and ('VENAPP' in col.upper() or 'X50' in col.upper() or '0800' in col.upper()):
            col_codigo = col
            break
    
    if not col_codigo:
        return None
    
    codigo_counts = df[col_codigo].value_counts()
    
    fig = px.bar(
        y=codigo_counts.index,
        x=codigo_counts.values,
        orientation='h',
        title="📞 Distribución por Código",
        labels={'x': 'Cantidad', 'y': 'Código'},
        color=codigo_counts.index,
        color_discrete_map={
            'VENAPP': '#3b82f6',
            'X50': '#8b5cf6',
            '0800': '#ec4899'
        }
    )
    
    fig.update_layout(
        showlegend=False,
        height=300,
        margin=dict(l=20, r=20, t=60, b=20),
        font=dict(size=12)
    )
    
    return fig

# APLICACIÓN PRINCIPAL
def main():
    # Header
    st.markdown("""
        <div class="main-header">
            <h1>💧 REPORTE DE AVERÍAS BRIPPAS SAN JUAN</h1>
            <p style="margin: 0; opacity: 0.9;">Fugas + Agua Para el Pueblo</p>
        </div>
    """, unsafe_allow_html=True)
    
    # URL de tu Google Sheet (configurable)
    sheet_url = st.secrets.get("sheet_url", "")
    
    if not sheet_url:
        st.warning("⚠️ Por favor, configura la URL de tu Google Sheet en los secrets de Streamlit")
        st.info("""
        **Instrucciones:**
        1. Ve a tu repositorio en Streamlit Cloud
        2. Accede a Settings > Secrets
        3. Agrega: `sheet_url = "TU_URL_AQUI"`
        """)
        return
    
    # Cargar datos
    with st.spinner("Cargando datos..."):
        df = cargar_datos(sheet_url)
    
    if df is None or df.empty:
        st.error("No se pudieron cargar los datos. Verifica la conexión con Google Sheets.")
        return
    
    # Sidebar con filtros
    with st.sidebar:
        st.header("🔍 Filtros")
        
        # Buscar columna de fecha
        col_fecha = None
        for col in df.columns:
            if 'FECHA DE ATENCION' in col.upper():
                col_fecha = col
                break
        
        # Filtro por fecha
        if col_fecha and col_fecha in df.columns:
            fecha_min = df[col_fecha].min()
            fecha_max = df[col_fecha].max()
            
            if pd.notna(fecha_min) and pd.notna(fecha_max):
                fecha_inicio = st.date_input(
                    "Fecha inicio",
                    value=fecha_min,
                    min_value=fecha_min,
                    max_value=fecha_max
                )
                
                fecha_fin = st.date_input(
                    "Fecha fin",
                    value=fecha_max,
                    min_value=fecha_min,
                    max_value=fecha_max
                )
                
                # Aplicar filtro
                df = df[
                    (df[col_fecha] >= pd.Timestamp(fecha_inicio)) &
                    (df[col_fecha] <= pd.Timestamp(fecha_fin))
                ]
        
        # Buscar columna de eje territorial
        col_eje = None
        for col in df.columns:
            if 'EJE TERRITORIAL' in col.upper():
                col_eje = col
                break
        
        # Filtro por eje territorial
        if col_eje and col_eje in df.columns:
            ejes_unicos = ['Todos'] + sorted(df[col_eje].dropna().unique().tolist())
            eje_seleccionado = st.selectbox("Eje Territorial", ejes_unicos)
            
            if eje_seleccionado != 'Todos':
                df = df[df[col_eje] == eje_seleccionado]
        
        # Buscar columna de estatus
        col_estatus = None
        for col in df.columns:
            if 'ESTATUS DE LA AVERÍA' in col.upper() or 'ESTATUS DE LA AVERIA' in col.upper():
                col_estatus = col
                break
        
        # Filtro por estatus
        if col_estatus and col_estatus in df.columns:
            estatus_unicos = ['Todos'] + sorted(df[col_estatus].dropna().unique().tolist())
            estatus_seleccionado = st.selectbox("Estatus", estatus_unicos)
            
            if estatus_seleccionado != 'Todos':
                df = df[df[col_estatus] == estatus_seleccionado]
        
        # Botón para actualizar
        if st.button("🔄 Actualizar datos", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    
    # Mostrar KPIs
    mostrar_kpis(df)
    
    st.markdown("---")
    
    # Primera fila de gráficos
    col1, col2 = st.columns(2)
    
    with col1:
        fig_estatus = grafico_estatus(df)
        if fig_estatus:
            st.plotly_chart(fig_estatus, use_container_width=True)
    
    with col2:
        fig_tipo = grafico_tipo_averia(df)
        if fig_tipo:
            st.plotly_chart(fig_tipo, use_container_width=True)
    
    # Segunda fila de gráficos
    fig_ejes = grafico_ejes(df)
    if fig_ejes:
        st.plotly_chart(fig_ejes, use_container_width=True)
    
    # Gráfico de códigos
    fig_codigos = grafico_codigos(df)
    if fig_codigos:
        st.plotly_chart(fig_codigos, use_container_width=True)
    
    # Tabla de datos
    with st.expander("📊 Ver tabla de datos completa"):
        st.dataframe(
            df,
            use_container_width=True,
            height=400
        )
    
    # Footer
    st.markdown("---")
    st.markdown("""
        <div style="text-align: center; color: #64748b; padding: 1rem;">
            <small>Dashboard BRIPPAS San Juan | Actualizado automáticamente desde Google Sheets</small>
        </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
