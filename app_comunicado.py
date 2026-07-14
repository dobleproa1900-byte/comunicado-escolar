import streamlit as st
import pandas as pd
import plotly.express as px
import datetime

st.set_page_config(
    page_title="ComunicadoIA — Comunicados Escolares",
    page_icon="📢",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #f0f9ff; }
[data-testid="metric-container"] {
    background: white;
    border: 1px solid #bae6fd;
    border-radius: 12px;
    padding: 16px;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 28px !important;
    font-weight: 700 !important;
    color: #0369a1 !important;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# LOGIN
# ==========================================
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

DEMO_USER = st.secrets.get("DEMO_USER", "escuela")
DEMO_PASS = st.secrets.get("DEMO_PASS", "comunicado2026")
NOMBRE_ESCUELA = st.secrets.get("NOMBRE_ESCUELA", "Escuela Primaria N°5")
LOCALIDAD = st.secrets.get("LOCALIDAD", "San Pedro, Buenos Aires")

if not st.session_state.autenticado:
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("<h1 style='text-align:center'>📢 ComunicadoIA</h1>", unsafe_allow_html=True)
        st.markdown("<h4 style='text-align:center;color:gray'>Comunicados Escolares por WhatsApp</h4>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        with st.form("login_form"):
            usuario = st.text_input("Usuario:", placeholder="escuela")
            clave = st.text_input("Contraseña:", type="password", placeholder="••••••••")
            st.caption("ℹ️ Demo: usuario `escuela` / contraseña `comunicado2026`")
            if st.form_submit_button("Ingresar", type="primary"):
                if usuario == DEMO_USER and clave == DEMO_PASS:
                    st.session_state.autenticado = True
                    st.rerun()
                else:
                    st.error("❌ Usuario o contraseña incorrectos.")
    st.stop()

# ==========================================
# DATOS DEMO
# ==========================================
PADRES = [
    {"ID": "A001", "Alumno": "Lucas González", "Grado": "1°", "Seccion": "A", "Turno": "Mañana", "Padre": "María González", "Telefono": "3329456789"},
    {"ID": "A002", "Alumno": "Sofía Pérez", "Grado": "1°", "Seccion": "A", "Turno": "Mañana", "Padre": "Carlos Pérez", "Telefono": "3329123456"},
    {"ID": "A003", "Alumno": "Mateo Rodríguez", "Grado": "2°", "Seccion": "B", "Turno": "Mañana", "Padre": "Ana Rodríguez", "Telefono": "3329789012"},
    {"ID": "A004", "Alumno": "Valentina Martínez", "Grado": "2°", "Seccion": "B", "Turno": "Tarde", "Padre": "Juan Martínez", "Telefono": "3329345678"},
    {"ID": "A005", "Alumno": "Benjamín Díaz", "Grado": "3°", "Seccion": "A", "Turno": "Mañana", "Padre": "Laura Díaz", "Telefono": "3329567890"},
    {"ID": "A006", "Alumno": "Isabella Sánchez", "Grado": "3°", "Seccion": "B", "Turno": "Tarde", "Padre": "Roberto Sánchez", "Telefono": "3329876543"},
    {"ID": "A007", "Alumno": "Santiago Torres", "Grado": "4°", "Seccion": "A", "Turno": "Mañana", "Padre": "Susana Torres", "Telefono": "3329210987"},
    {"ID": "A008", "Alumno": "Emilia Fernández", "Grado": "4°", "Seccion": "B", "Turno": "Tarde", "Padre": "Diego Fernández", "Telefono": "3329543210"},
    {"ID": "A009", "Alumno": "Tomás López", "Grado": "5°", "Seccion": "A", "Turno": "Mañana", "Padre": "Patricia López", "Telefono": "3329654321"},
    {"ID": "A010", "Alumno": "Martina García", "Grado": "5°", "Seccion": "A", "Turno": "Mañana", "Padre": "Eduardo García", "Telefono": "3329987654"},
    {"ID": "A011", "Alumno": "Facundo Ruiz", "Grado": "6°", "Seccion": "B", "Turno": "Tarde", "Padre": "Claudia Ruiz", "Telefono": "3329111222"},
    {"ID": "A012", "Alumno": "Camila Morales", "Grado": "6°", "Seccion": "B", "Turno": "Tarde", "Padre": "Héctor Morales", "Telefono": "3329333444"},
]

PLANTILLAS = {
    "Acto escolar": "Estimada familia, les comunicamos que el día {fecha} se realizará el Acto Escolar en conmemoración de {motivo}. El horario de inicio será a las {hora} hs. Les pedimos puntualidad y buena presentación. Esperamos contar con su presencia. Saludos, {escuela}.",
    "Reunión de padres": "Estimada familia, los convocamos a la Reunión de Padres del {grado} que se realizará el día {fecha} a las {hora} hs. en el aula del grado. Su presencia es muy importante. Saludos, {escuela}.",
    "Día de campo / salida": "Estimada familia, les informamos que el día {fecha} realizaremos una salida educativa a {destino}. Los alumnos deberán presentarse a las {hora} hs. con ropa cómoda y vianda. Se adjuntará autorización. Saludos, {escuela}.",
    "Suspensión de clases": "Estimada familia, les informamos que el día {fecha} NO habrá clases por {motivo}. Las actividades se reanudarán normalmente el día siguiente. Disculpen los inconvenientes. Saludos, {escuela}.",
    "Recordatorio de materiales": "Estimada familia, les recordamos que los alumnos deben traer {materiales} a partir del día {fecha}. Ante cualquier consulta pueden comunicarse con la institución. Saludos, {escuela}.",
    "Personalizado": "",
}

if "historial_comunicados" not in st.session_state:
    st.session_state.historial_comunicados = []

# ==========================================
# HEADER
# ==========================================
col_titulo, col_logout = st.columns([5, 1])
with col_titulo:
    st.title(f"📢 {NOMBRE_ESCUELA}")
    st.markdown(f"*ComunicadoIA — Sistema de comunicación escolar · {LOCALIDAD}*")
with col_logout:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚪 Cerrar sesión"):
        st.session_state.autenticado = False
        st.rerun()

st.markdown("---")

tab1, tab2, tab3 = st.tabs([
    "📢 Nuevo Comunicado",
    "📋 Historial",
    "👨‍👩‍👧 Directorio de Familias"
])

# ==========================================
# TAB 1: NUEVO COMUNICADO
# ==========================================
with tab1:
    df_padres = pd.DataFrame(PADRES)

    k1, k2, k3 = st.columns(3)
    k1.metric("👨‍👩‍👧 Familias registradas", len(PADRES))
    k2.metric("📢 Comunicados enviados", len(st.session_state.historial_comunicados))
    k3.metric("🏫 Grados", df_padres["Grado"].nunique())

    st.markdown("---")

    col_izq, col_der = st.columns([1, 1.2])

    with col_izq:
        st.subheader("⚙️ Configurar comunicado")

        # Destinatarios
        st.markdown("**¿A quién va dirigido?**")
        destinatario = st.radio("", [
            "Toda la escuela",
            "Por turno",
            "Por grado",
            "Por grado y sección",
            "Alumno específico"
        ])

        df_filtrado = df_padres.copy()

        if destinatario == "Por turno":
            turno = st.selectbox("Turno:", ["Mañana", "Tarde"])
            df_filtrado = df_filtrado[df_filtrado["Turno"] == turno]
        elif destinatario == "Por grado":
            grado = st.selectbox("Grado:", sorted(df_padres["Grado"].unique()))
            df_filtrado = df_filtrado[df_filtrado["Grado"] == grado]
        elif destinatario == "Por grado y sección":
            grado = st.selectbox("Grado:", sorted(df_padres["Grado"].unique()))
            df_filtrado = df_filtrado[df_filtrado["Grado"] == grado]
            seccion = st.selectbox("Sección:", sorted(df_filtrado["Seccion"].unique()))
            df_filtrado = df_filtrado[df_filtrado["Seccion"] == seccion]
        elif destinatario == "Alumno específico":
            alumno_sel = st.selectbox("Alumno:", df_padres["Alumno"].tolist())
            df_filtrado = df_filtrado[df_filtrado["Alumno"] == alumno_sel]

        st.success(f"✅ {len(df_filtrado)} familia(s) recibirán este comunicado")

        st.markdown("---")

        # Plantilla
        plantilla_sel = st.selectbox("Plantilla:", list(PLANTILLAS.keys()))

        if plantilla_sel != "Personalizado":
            st.info(f"📝 Plantilla seleccionada: {plantilla_sel}")

        texto_comunicado = st.text_area(
            "Texto del comunicado:",
            value=PLANTILLAS[plantilla_sel],
            height=180,
            placeholder="Escribí el comunicado acá..."
        )

        fecha_comunicado = st.date_input("Fecha:", datetime.date.today())

    with col_der:
        st.subheader("📤 Vista previa y envío")

        if texto_comunicado:
            st.markdown("**Vista previa del mensaje:**")
            st.info(f"📢 *{NOMBRE_ESCUELA}*\n\n{texto_comunicado}")

            st.markdown(f"**Se enviará a {len(df_filtrado)} familia(s):**")
            for _, row in df_filtrado.iterrows():
                st.markdown(f"• {row['Padre']} — {row['Alumno']} ({row['Grado']} {row['Seccion']})")

            st.markdown("---")

            # Botón de envío masivo simulado
            if st.button("📤 Ver todos los links de WhatsApp", type="primary", use_container_width=True):
                st.session_state.historial_comunicados.append({
                    "fecha": fecha_comunicado.strftime('%d/%m/%Y'),
                    "hora": datetime.datetime.now().strftime('%H:%M'),
                    "destinatarios": destinatario,
                    "cantidad": len(df_filtrado),
                    "texto": texto_comunicado[:80] + "..."
                })
                st.success(f"✅ Comunicado registrado. Enviá por WhatsApp a cada familia:")
                for _, row in df_filtrado.iterrows():
                    msg = texto_comunicado.replace('\n', ' ')
                    wsp_url = f"https://wa.me/54{row['Telefono']}?text={msg.replace(' ', '%20')}"
                    st.markdown(f"**{row['Padre']}** ({row['Alumno']}) — [{row['Telefono']}]({wsp_url})")

            # Envío individual
            st.markdown("---")
            st.markdown("**O enviá uno por uno:**")
            for _, row in df_filtrado.iterrows():
                msg = texto_comunicado.replace('\n', ' ')
                col_n, col_b = st.columns([2, 1])
                col_n.write(f"{row['Padre']} — {row['Alumno']}")
                col_b.link_button(
                    "💬 WhatsApp",
                    f"https://wa.me/54{row['Telefono']}?text={msg.replace(' ', '%20')}",
                    use_container_width=True
                )
        else:
            st.info("👈 Escribí el comunicado para ver la vista previa.")

# ==========================================
# TAB 2: HISTORIAL
# ==========================================
with tab2:
    st.subheader("📋 Historial de Comunicados")
    if st.session_state.historial_comunicados:
        df_hist = pd.DataFrame(st.session_state.historial_comunicados)
        st.dataframe(df_hist, use_container_width=True, hide_index=True)

        if len(df_hist) > 0:
            st.subheader("📊 Comunicados por destinatario")
            dest_counts = df_hist["destinatarios"].value_counts().reset_index()
            dest_counts.columns = ["Destinatario", "Cantidad"]
            fig = px.bar(dest_counts, x="Destinatario", y="Cantidad",
                        color="Cantidad", color_continuous_scale="Blues", text_auto=True)
            fig.update_layout(margin=dict(l=0, r=0, t=30, b=0))
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay comunicados registrados todavía.")

# ==========================================
# TAB 3: DIRECTORIO
# ==========================================
with tab3:
    st.subheader("👨‍👩‍👧 Directorio de Familias")

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        grado_filtro = st.selectbox("Filtrar por grado:", ["Todos"] + sorted(df_padres["Grado"].unique()))
    with col_f2:
        turno_filtro = st.selectbox("Filtrar por turno:", ["Todos", "Mañana", "Tarde"])

    df_dir = df_padres.copy()
    if grado_filtro != "Todos":
        df_dir = df_dir[df_dir["Grado"] == grado_filtro]
    if turno_filtro != "Todos":
        df_dir = df_dir[df_dir["Turno"] == turno_filtro]

    st.caption(f"Mostrando {len(df_dir)} familias")
    st.dataframe(df_dir[["Alumno", "Grado", "Seccion", "Turno", "Padre", "Telefono"]], 
                use_container_width=True, hide_index=True)

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        grado_counts = df_padres["Grado"].value_counts().reset_index()
        grado_counts.columns = ["Grado", "Alumnos"]
        fig2 = px.bar(grado_counts.sort_values("Grado"), x="Grado", y="Alumnos",
                     color="Alumnos", color_continuous_scale="Blues", 
                     text_auto=True, title="Alumnos por grado")
        st.plotly_chart(fig2, use_container_width=True)
    with col_g2:
        turno_counts = df_padres["Turno"].value_counts().reset_index()
        turno_counts.columns = ["Turno", "Cantidad"]
        fig3 = px.pie(turno_counts, names="Turno", values="Cantidad", hole=0.4, title="Por turno")
        st.plotly_chart(fig3, use_container_width=True)