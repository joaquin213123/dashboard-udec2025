import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time
import warnings

# ==============================================================================
# 0. CONFIGURACIÓN INICIAL Y MANEJO DE ADVERTENCIAS
# ==============================================================================

warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="SARM UdeC | Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# 1. SISTEMA DE DISEÑO (CSS) E IDENTIDAD VISUAL UDEC
# ==============================================================================

# Paleta extraída y refinada del Escudo UdeC
COLOR_UDEC_AZUL_INST   = "#00396B"  # Azul Institucional Profundo
COLOR_UDEC_AZUL_CLARO  = "#005EB8"  # Azul para degradados
COLOR_UDEC_DORADO      = "#F4A900"  # Amarillo Oro (Fondo escudo)
COLOR_UDEC_NARANJA     = "#E37C1D"  # Naranja Llama (Acentos)
COLOR_ROJO_ALERTA      = "#D32F2F"  # Rojo Alerta estándar
COLOR_VERDE_OK         = "#2E7D32"  # Verde Éxito
COLOR_FONDO_GRIS       = "#F0F2F6"  # Gris muy suave para fondo app
COLOR_BLANCO           = "#FFFFFF"

# Inyección de CSS Profesional
st.markdown(f"""
<style>
    /* IMPORTACIÓN DE FUENTES */
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;600;700&family=Open+Sans:wght@400;600&display=swap');
    
    :root {{
        --azul-udec: {COLOR_UDEC_AZUL_INST};
        --dorado-udec: {COLOR_UDEC_DORADO};
        --naranja-udec: {COLOR_UDEC_NARANJA};
    }}

    html, body, [class*="css"] {{
        font-family: 'Open Sans', sans-serif;
        color: #1A202C;
        background-color: {COLOR_FONDO_GRIS};
    }}

    /* Títulos con fuente Montserrat (más moderna/académica) */
    h1, h2, h3 {{
        font-family: 'Montserrat', sans-serif !important;
        color: var(--azul-udec) !important;
        font-weight: 700;
    }}

    /* --- SIDEBAR PERSONALIZADO --- */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {COLOR_UDEC_AZUL_INST} 0%, #001A33 100%);
        box-shadow: 2px 0 10px rgba(0,0,0,0.2);
    }}
    
    /* Textos en Sidebar */
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3 {{
        color: {COLOR_BLANCO} !important;
        text-transform: uppercase;
        font-size: 14px;
        letter-spacing: 1px;
        opacity: 0.9;
    }}
    
    section[data-testid="stSidebar"] p, 
    section[data-testid="stSidebar"] label {{
        color: #E2E8F0 !important;
    }}

    /* Inputs en Sidebar */
    .stSelectbox div[data-baseweb="select"] > div {{
        background-color: rgba(255,255,255,0.1) !important;
        color: white !important;
        border: 1px solid rgba(255,255,255,0.2);
    }}
    
    /* Botones Estilizados */
    .stButton > button {{
        background: linear-gradient(90deg, {COLOR_UDEC_NARANJA} 0%, {COLOR_UDEC_DORADO} 100%);
        color: white !important;
        border: none;
        border-radius: 6px;
        font-weight: 600;
        transition: all 0.3s ease;
        text-shadow: 0 1px 2px rgba(0,0,0,0.2);
    }}
    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(227, 124, 29, 0.4);
    }}

    /* --- TARJETAS KPI (METRICS) --- */
    .kpi-card {{
        background: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        border-left: 5px solid var(--azul-udec); /* Borde indicador */
        text-align: center;
        transition: transform 0.2s;
    }}
    .kpi-card:hover {{
        transform: translateY(-3px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }}
    .kpi-title {{
        color: #718096;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 5px;
    }}
    .kpi-value {{
        color: var(--azul-udec);
        font-size: 2.2rem;
        font-weight: 800;
        font-family: 'Montserrat', sans-serif;
    }}
    .kpi-delta {{
        font-size: 0.8rem;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 10px;
        display: inline-block;
        margin-top: 5px;
    }}

    /* --- TABS (PESTAÑAS) --- */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 20px;
        border-bottom: 2px solid #E2E8F0;
        padding-bottom: 0px;
    }}
    .stTabs [data-baseweb="tab"] {{
        height: 50px;
        background-color: transparent;
        border: none;
        color: #718096;
        font-weight: 600;
        font-size: 1rem;
    }}
    .stTabs [aria-selected="true"] {{
        color: var(--azul-udec) !important;
        border-bottom: 3px solid var(--naranja-udec);
    }}

    /* --- DATA FRAME --- */
    [data-testid="stDataFrame"] {{
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        overflow: hidden;
    }}

</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. CONFIGURACIÓN Y CONSTANTES DEL NEGOCIO
# ==============================================================================

class ConfigApp:
    MAPEO_CARRERAS = {
        13072: {'udec': 3309, 'nombre': 'Ingeniería Civil Industrial', 'sigla': 'ICI'},
        13069: {'udec': 3310, 'nombre': 'Ingeniería Civil', 'sigla': 'IC'},
        13070: {'udec': 3311, 'nombre': 'Ingeniería Civil Eléctrica', 'sigla': 'ICE'},
        13071: {'udec': 3318, 'nombre': 'Ingeniería Civil Electrónica', 'sigla': 'ICEL'},
        13073: {'udec': 3319, 'nombre': 'Ingeniería Civil Informática', 'sigla': 'INF'}
    }
    
    CODIGOS_NACIONALES = list(MAPEO_CARRERAS.keys())
    CODIGOS_UDEC = [v['udec'] for v in MAPEO_CARRERAS.values()]
    NOMBRES_CARRERAS = [v['nombre'] for v in MAPEO_CARRERAS.values()]
    
    PESOS = {
        'MOTIVACION': 0.40,
        'ABANDONO': 0.35,
        'REPROBACION': 0.15,
        'NEM': 0.10
    }

# ==============================================================================
# 3. GESTIÓN DE DATOS (ETL Y SIMULACIÓN)
# ==============================================================================

class GestorDatos:
    def __init__(self):
        self.df_survey = pd.DataFrame()
        self.df_uinn = pd.DataFrame()
        self.df_final = pd.DataFrame()
        self.stats_academicas = {}

    def limpiar_numero(self, valor):
        if isinstance(valor, str):
            valor = valor.replace(',', '.').strip()
            try:
                return float(valor)
            except ValueError:
                return 0.0
        return valor

    def generar_datos_demo(self):
        np.random.seed(2025)
        n_rows = 600
        
        carreras = np.random.choice(ConfigApp.NOMBRES_CARRERAS, n_rows)
        generos = np.random.choice(['Femenino', 'Masculino'], n_rows, p=[0.3, 0.7])
        anos = np.random.choice([2020, 2021, 2022, 2023, 2024, 2025], n_rows, p=[0.05, 0.1, 0.15, 0.2, 0.25, 0.25])
        
        motivacion = np.random.choice([1, 2, 3, 4, 5], n_rows, p=[0.05, 0.15, 0.30, 0.35, 0.15])
        
        intencion_abandono = []
        for m in motivacion:
            if m <= 2:
                val = np.random.choice([3, 4, 5], p=[0.1, 0.3, 0.6])
            elif m == 3:
                val = np.random.choice([2, 3, 4], p=[0.3, 0.4, 0.3])
            else:
                val = np.random.choice([1, 2], p=[0.8, 0.2])
            intencion_abandono.append(val)
            
        reprobadas = []
        for i, ab in enumerate(intencion_abandono):
            if ab >= 4:
                base = np.random.choice([2, 3, 4, 5])
            elif ab == 3:
                base = np.random.choice([0, 1, 2, 3])
            else:
                base = np.random.choice([0, 1], p=[0.7, 0.3])
            reprobadas.append(base)

        nem_simulado = []
        for car in carreras:
            if 'Industrial' in car or 'Informática' in car:
                mu, sigma = 680, 60
            else:
                mu, sigma = 630, 50
            val = np.random.normal(mu, sigma)
            nem_simulado.append(max(450, min(850, val)))

        data = {
            'Nombre_Carrera': carreras,
            'Genero': generos,
            'Año_Ingreso': anos,
            'Nivel_Motivacion': np.array(motivacion),
            'Intencion_Abandono_Likert': np.array(intencion_abandono),
            'Asignaturas_Reprobadas': np.array(reprobadas),
            'Puntaje_NEM_Simulado': np.array(nem_simulado)
        }
        
        self.df_final = pd.DataFrame(data)
        return self.df_final

    def procesar_archivos(self, file_uinn, file_survey):
        try:
            df_s = pd.read_csv(file_survey)
            
            cols_map = {
                'Carrera que estudias actualmente': 'Codigo_UdeC',
                'Género': 'Genero',
                'Indica tu nivel actual de motivación por estudiar tu carrera': 'Nivel_Motivacion',
                'Estoy pensando seriamente en abandonar mi carrera o cambiarme a otra pronto': 'Intencion_Abandono_Likert',
                'Indica la cantidad de asignaturas reprobadas desde su inicio de la carrera hasta la fecha. Si no has reprobado, marca 0': 'Asignaturas_Reprobadas',
                'Año en que te matriculaste': 'Año_Ingreso'
            }
            df_s = df_s.rename(columns={k:v for k,v in cols_map.items() if k in df_s.columns})
            
            if 'Codigo_UdeC' not in df_s.columns:
                return False, "Error: No se encontró columna Código Carrera."

            df_s['Codigo_UdeC'] = pd.to_numeric(df_s['Codigo_UdeC'], errors='coerce')
            df_s = df_s[df_s['Codigo_UdeC'].isin(ConfigApp.CODIGOS_UDEC)].copy()
            
            if df_s.empty:
                return False, "Sin estudiantes de las ingenierías objetivo."

            mapa_inv = {v['udec']: v['nombre'] for v in ConfigApp.MAPEO_CARRERAS.values()}
            df_s['Nombre_Carrera'] = df_s['Codigo_UdeC'].map(mapa_inv)
            
            df_s['Nivel_Motivacion'] = pd.to_numeric(df_s['Nivel_Motivacion'], errors='coerce').fillna(3)
            df_s['Intencion_Abandono_Likert'] = pd.to_numeric(df_s['Intencion_Abandono_Likert'], errors='coerce').fillna(1)
            
            df_u = pd.read_csv(file_uinn, sep=';', skiprows=3)
            col_nem = next((c for c in df_u.columns if 'NEM' in c), None)
            col_cod = next((c for c in df_u.columns if 'Código Carrera Nacional' in c or 'Codigo Carrera' in c), None)
            
            if not col_nem or not col_cod:
                return False, "No se encontraron columnas NEM/Código en UINN."

            df_u['NEM_Clean'] = df_u[col_nem].apply(self.limpiar_numero)
            df_u['Codigo_Nacional'] = pd.to_numeric(df_u[col_cod], errors='coerce')
            df_u = df_u[df_u['Codigo_Nacional'].isin(ConfigApp.CODIGOS_NACIONALES)].copy()
            
            self.stats_academicas = {}
            for codigo, data in ConfigApp.MAPEO_CARRERAS.items():
                subset = df_u[df_u['Codigo_Nacional'] == codigo]['NEM_Clean']
                if not subset.empty:
                    self.stats_academicas[data['nombre']] = {
                        'mean': subset.mean(),
                        'std': subset.std() if len(subset) > 1 else 15.0
                    }
                else:
                    self.stats_academicas[data['nombre']] = {'mean': 550.0, 'std': 50.0}
            
            np.random.seed(42)
            df_s['Puntaje_NEM_Simulado'] = df_s.apply(self._simular_nem_contextual, axis=1)
            
            self.df_final = df_s
            return True, f"Éxito: {len(df_s)} registros procesados."
            
        except Exception as e:
            return False, f"Error: {str(e)}"

    def _simular_nem_contextual(self, row):
        stats = self.stats_academicas.get(row['Nombre_Carrera'], {'mean': 550, 'std': 50})
        val = np.random.normal(stats['mean'], stats['std'])
        return max(400, min(850, val))

# ==============================================================================
# 4. MOTOR DE RIESGO
# ==============================================================================

class MotorRiesgo:
    @staticmethod
    def calcular_score(df):
        df = df.copy()
        p = ConfigApp.PESOS
        
        norm_motiv = (5 - df['Nivel_Motivacion']) / 4.0
        norm_abandono = (df['Intencion_Abandono_Likert'] - 1) / 4.0
        repro = pd.to_numeric(df['Asignaturas_Reprobadas'], errors='coerce').fillna(0)
        norm_repro = repro.clip(0, 5) / 5.0
        norm_nem = (850 - df['Puntaje_NEM_Simulado']) / 450.0
        norm_nem = norm_nem.clip(0, 1)
        
        score_raw = (
            (norm_motiv * p['MOTIVACION']) +
            (norm_abandono * p['ABANDONO']) +
            (norm_repro * p['REPROBACION']) +
            (norm_nem * p['NEM'])
        )
        
        df['Risk_Score'] = (score_raw * 100).round(1)
        
        conditions = [
            (df['Risk_Score'] < 35),
            (df['Risk_Score'] >= 35) & (df['Risk_Score'] < 60),
            (df['Risk_Score'] >= 60)
        ]
        choices = ['Verde', 'Amarillo', 'Rojo']
        df['Semaforo'] = np.select(conditions, choices, default='Amarillo')
        
        return df

# ==============================================================================
# 5. DASHBOARD UI
# ==============================================================================

class DashboardApp:
    def __init__(self):
        self.gestor = GestorDatos()
        self.data = None
        # Mapeo de colores estricto con el escudo
        self.colors_plotly = {
            'Rojo': COLOR_ROJO_ALERTA,
            'Amarillo': COLOR_UDEC_DORADO, # Dorado del escudo
            'Verde': COLOR_VERDE_OK,
            'Azul': COLOR_UDEC_AZUL_INST
        }

    def render_sidebar(self):
        with st.sidebar:
            # Encabezado más limpio
            st.markdown(f"""
            <div style="text-align:center; padding-bottom:20px; border-bottom:1px solid rgba(255,255,255,0.1); margin-bottom:20px;">
                <h1 style="color:white !important; font-size:24px; margin:0;">SARM UdeC</h1>
                <p style="color:#A0AEC0 !important; font-size:12px; margin:0;">Analytics Enterprise</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("### 1. CONFIGURACIÓN")
            modo = st.radio("Fuente de Datos:", ["Carga CSV", "Modo Demo"], index=1)
            
            if modo == "Carga CSV":
                st.info("Suba los archivos institucionales.")
                f_uinn = st.file_uploader("Data Facultad (.csv)", type=['csv'])
                f_srvy = st.file_uploader("Encuesta Motivación (.csv)", type=['csv'])
                
                if f_uinn and f_srvy:
                    with st.spinner('Analizando estructura...'):
                        success, msg = self.gestor.procesar_archivos(f_uinn, f_srvy)
                        if success:
                            self.data = MotorRiesgo.calcular_score(self.gestor.df_final)
                            st.success("✔ Datos cargados")
                        else:
                            st.error(msg)
            else:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🚀 Iniciar Simulación", use_container_width=True):
                    with st.spinner('Generando escenario...'):
                        raw = self.gestor.generar_datos_demo()
                        self.data = MotorRiesgo.calcular_score(raw)
                        time.sleep(0.8) # Efecto visual
                        st.success("Simulación completada")

            st.markdown("---")
            
            if self.data is not None:
                st.markdown("### 2. FILTROS ACTIVOS")
                carreras = ['Todas'] + sorted(list(self.data['Nombre_Carrera'].unique()))
                self.filtro_carrera = st.selectbox("Filtrar Carrera:", carreras)
                
                generos = ['Todos'] + sorted(list(self.data['Genero'].unique()))
                self.filtro_genero = st.selectbox("Filtrar Género:", generos)
                
                n = len(self.filtrar_data())
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.05); padding:10px; border-radius:5px; margin-top:10px; text-align:center;">
                    <span style="color:#F4A900; font-weight:bold; font-size:1.2rem;">{n}</span>
                    <span style="color:white; font-size:0.8rem;"> Estudiantes</span>
                </div>
                """, unsafe_allow_html=True)

    def filtrar_data(self):
        df = self.data.copy()
        if hasattr(self, 'filtro_carrera') and self.filtro_carrera != 'Todas':
            df = df[df['Nombre_Carrera'] == self.filtro_carrera]
        if hasattr(self, 'filtro_genero') and self.filtro_genero != 'Todos':
            df = df[df['Genero'] == self.filtro_genero]
        return df

    def render_kpi_card(self, title, value, delta, color_mode="normal"):
        """Renderiza una tarjeta estilo UdeC"""
        # Determinamos el color del indicador lateral y texto delta
        colores = {
            'rojo': COLOR_ROJO_ALERTA,
            'verde': COLOR_VERDE_OK,
            'amarillo': COLOR_UDEC_DORADO,
            'normal': COLOR_UDEC_AZUL_INST
        }
        c = colores.get(color_mode, COLOR_UDEC_AZUL_INST)
        bg_delta = f"{c}15" # Transparencia para fondo del delta

        html = f"""
        <div class="kpi-card" style="border-left: 4px solid {c};">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-delta" style="color: {c}; background-color: {bg_delta};">
                {delta}
            </div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # GRÁFICOS REFINADOS
    # --------------------------------------------------------------------------

    def plot_distribucion_riesgo(self, df):
        fig = px.histogram(
            df, x='Nombre_Carrera', color='Semaforo',
            barmode='group',
            color_discrete_map=self.colors_plotly,
            height=320
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Open Sans", color=COLOR_UDEC_AZUL_INST),
            margin=dict(t=30, b=20, l=20, r=20),
            xaxis_title=None,
            yaxis_title="N° Estudiantes",
            legend=dict(orientation="h", y=1.1, x=1, xanchor="right", title=None)
        )
        return fig

    def plot_share_alertas(self, df):
        conteo = df['Semaforo'].value_counts()
        if conteo.empty: return None
        
        # Colores específicos ordenados
        colors = [self.colors_plotly.get(idx, '#ccc') for idx in conteo.index]
        
        fig = go.Figure(data=[go.Pie(
            labels=conteo.index, 
            values=conteo.values, 
            hole=.7,
            marker=dict(colors=colors, line=dict(color='#FFF', width=2)),
            textinfo='percent',
            hoverinfo='label+value'
        )])
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Open Sans", color=COLOR_UDEC_AZUL_INST),
            margin=dict(t=20, b=20, l=20, r=20),
            showlegend=False,
            annotations=[dict(text=f"<b>{len(df)}</b><br>Total", x=0.5, y=0.5, font_size=20, showarrow=False, font_color=COLOR_UDEC_AZUL_INST)]
        )
        return fig

    def plot_evolucion_temporal(self, df):
        trend = df.groupby('Año_Ingreso')[['Nivel_Motivacion', 'Risk_Score']].mean().reset_index()
        if len(trend) < 2: return None
        
        fig = go.Figure()
        
        # Línea de Motivación (Azul UdeC Sólido)
        fig.add_trace(go.Scatter(
            x=trend['Año_Ingreso'], y=trend['Nivel_Motivacion'],
            name="Motivación", mode='lines+markers',
            line=dict(color=COLOR_UDEC_AZUL_INST, width=4),
            marker=dict(size=8, color=COLOR_UDEC_DORADO, line=dict(width=2, color=COLOR_UDEC_AZUL_INST))
        ))
        
        # Línea de Riesgo (Rojo Alerta Punteado)
        fig.add_trace(go.Scatter(
            x=trend['Año_Ingreso'], y=trend['Risk_Score'],
            name="Riesgo", mode='lines+markers',
            line=dict(color=COLOR_ROJO_ALERTA, width=3, dash='dot'),
            yaxis='y2'
        ))
        
        fig.update_layout(
            title=dict(text="Tendencia Histórica", font=dict(size=14, color=COLOR_UDEC_AZUL_INST)),
            xaxis=dict(showgrid=False),
            yaxis=dict(title="Motivación", showgrid=True, gridcolor='#E2E8F0'),
            yaxis2=dict(
                title="Riesgo (%)", 
                overlaying='y', side='right', range=[0, 100], showgrid=False,
                title_font=dict(color=COLOR_ROJO_ALERTA),
                tickfont=dict(color=COLOR_ROJO_ALERTA)
            ),
            hovermode="x unified",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            legend=dict(orientation="h", y=1.1)
        )
        return fig

    def plot_radar(self, est):
        """Radar chart minimalista"""
        vals = [
            (5 - est['Nivel_Motivacion'])/4.0,
            (est['Intencion_Abandono_Likert']-1)/4.0,
            min(est['Asignaturas_Reprobadas'], 5)/5.0,
            (850 - est['Puntaje_NEM_Simulado'])/450.0
        ]
        vals = [max(0.1, min(1.0, v)) for v in vals]
        vals.append(vals[0]) # Cerrar loop
        
        cats = ['Baja Motiv', 'Abandono', 'Reprobación', 'Bajo NEM', 'Baja Motiv']
        
        # Color dinámico basado en semáforo
        color_map = {'Rojo': COLOR_ROJO_ALERTA, 'Amarillo': COLOR_UDEC_DORADO, 'Verde': COLOR_VERDE_OK}
        c = color_map.get(est['Semaforo'], COLOR_UDEC_AZUL_INST)
        
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=vals, theta=cats, fill='toself',
            line=dict(color=c, width=3),
            fillcolor=f"rgba{tuple(int(c.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)) + (0.2,)}"
        ))
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 1], showticklabels=False, linecolor='#E2E8F0'),
                angularaxis=dict(tickfont=dict(size=10, color=COLOR_UDEC_AZUL_INST))
            ),
            margin=dict(t=20, b=20, l=40, r=40),
            height=300,
            paper_bgcolor='rgba(0,0,0,0)'
        )
        return fig

    # --------------------------------------------------------------------------
    # VISTAS PRINCIPALES
    # --------------------------------------------------------------------------

    def view_dashboard(self, df):
        st.markdown("### 📊 Tablero Ejecutivo")
        
        # KPIs Superiores
        c1, c2, c3, c4 = st.columns(4)
        total = len(df)
        rojos = len(df[df['Semaforo']=='Rojo'])
        pct_rojo = (rojos/total*100) if total else 0
        motiv = df['Nivel_Motivacion'].mean()
        risk = df['Risk_Score'].mean()
        
        with c1: self.render_kpi_card("Matrícula Total", f"{total:,}".replace(',','.'), "Alumnos Filtrados", "normal")
        with c2: self.render_kpi_card("Riesgo Crítico", str(rojos), f"{pct_rojo:.1f}% del total", "rojo")
        with c3: self.render_kpi_card("Motivación Avg", f"{motiv:.1f}", "/ 5.0 Escala", "amarillo" if motiv<3 else "verde")
        with c4: self.render_kpi_card("Score Riesgo", f"{risk:.0f}", "/ 100 Puntos", "normal")
        
        st.markdown("---")
        
        # Sección Gráfica Principal
        c_left, c_right = st.columns([2, 1])
        
        with c_left:
            st.markdown("##### 🏛️ Distribución de Alertas por Carrera")
            # Contenedor con borde suave
            with st.container():
                st.plotly_chart(self.plot_distribucion_riesgo(df), use_container_width=True)
                
        with c_right:
            st.markdown("##### 🌍 Estado Global")
            f = self.plot_share_alertas(df)
            if f: st.plotly_chart(f, use_container_width=True)

    def view_advanced(self, df):
        st.markdown("### 🔬 Analytics Avanzado")
        
        t1, t2 = st.tabs(["Tendencias Históricas", "Correlaciones Académicas"])
        
        with t1:
            st.caption("Evolución de promedios según año de ingreso (Cohortes)")
            f = self.plot_evolucion_temporal(df)
            if f: st.plotly_chart(f, use_container_width=True)
            else: st.warning("Datos insuficientes para generar tendencias.")
            
        with t2:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Motivación vs Intención Abandono**")
                fig = px.density_heatmap(
                    df, x='Nivel_Motivacion', y='Intencion_Abandono_Likert', 
                    color_continuous_scale=[[0, 'white'], [1, COLOR_UDEC_AZUL_INST]]
                )
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig, use_container_width=True)
            with c2:
                st.markdown("**NEM vs Score de Riesgo**")
                fig = px.scatter(
                    df, x='Puntaje_NEM_Simulado', y='Risk_Score', 
                    color='Semaforo', color_discrete_map=self.colors_plotly,
                    opacity=0.7
                )
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(240,240,240,0.5)')
                st.plotly_chart(fig, use_container_width=True)

    def view_individual(self, df):
        st.markdown("### 👤 Ficha del Estudiante")
        if df.empty:
            st.warning("No hay datos cargados.")
            return
            
        df = df.reset_index(drop=True)
        # Etiqueta compuesta para búsqueda fácil
        df['Label'] = df['Nombre_Carrera'].str.split().str[-1] + " | " + df['Genero'] + " | ID:" + df.index.astype(str)
        
        sel = st.selectbox("Buscar Estudiante:", df['Label'].unique())
        est = df[df['Label'] == sel].iloc[0]
        
        col_viz, col_data = st.columns([1, 2])
        
        with col_viz:
            st.plotly_chart(self.plot_radar(est), use_container_width=True)
            
            # Badge de Estado
            bg_color = self.colors_plotly.get(est['Semaforo'], '#333')
            st.markdown(f"""
            <div style="background:{bg_color}; color:white; padding:15px; border-radius:10px; text-align:center;">
                <h2 style="color:white !important; margin:0;">{est['Risk_Score']:.0f} pts</h2>
                <small>RIESGO {est['Semaforo'].upper()}</small>
            </div>
            """, unsafe_allow_html=True)
            
        with col_data:
            st.markdown("#### Detalle Académico")
            c1, c2 = st.columns(2)
            c1.metric("Motivación (1-5)", f"{est['Nivel_Motivacion']}")
            c2.metric("NEM Simulado", f"{est['Puntaje_NEM_Simulado']:.0f}")
            c1.metric("Reprobadas", f"{est['Asignaturas_Reprobadas']}")
            c2.metric("Intención Abandono", f"{est['Intencion_Abandono_Likert']}")
            
            st.info(f"Carrera: {est['Nombre_Carrera']} | Cohorte: {est['Año_Ingreso']}")

    def run(self):
        self.render_sidebar()
        
        if self.data is not None:
            df = self.filtrar_data()
            
            # Tabs estilizados
            t1, t2, t3, t4 = st.tabs(["🏢 Dashboard", "📈 Análisis", "👤 Estudiantes", "💾 Datos"])
            
            with t1: self.view_dashboard(df)
            with t2: self.view_advanced(df)
            with t3: self.view_individual(df)
            with t4:
                st.dataframe(df.style.background_gradient(subset=['Risk_Score'], cmap='Blues'), use_container_width=True)
                st.download_button("Descargar Excel/CSV", df.to_csv(index=False), "SARM_Full_Data.csv")
        else:
            self.render_landing()

    def render_landing(self):
        # Landing Page con estética UdeC
        st.markdown(f"""
        <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 60vh; text-align: center;">
            <div style="background-color: white; padding: 40px; border-radius: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.1); max-width: 600px;">
                <h1 style="color:{COLOR_UDEC_AZUL_INST} !important; font-size: 3rem; margin-bottom: 10px;">SARM UdeC</h1>
                <div style="height: 4px; width: 100px; background-color: {COLOR_UDEC_DORADO}; margin: 0 auto 20px auto;"></div>
                <h3 style="color:#718096 !important; font-weight: 400;">Sistema de Alerta de Riesgo Motivacional</h3>
                <p style="color:#A0AEC0; margin-top: 20px;">
                    Plataforma de inteligencia de negocios para la gestión académica y retención estudiantil.
                    <br>Utilice el menú lateral para comenzar.
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    app = DashboardApp()
    app.run()