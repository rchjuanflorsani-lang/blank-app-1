import streamlit as st
from PIL import Image
import io

# Asegurar que se intente importar la librería de firmas táctiles
try:
    from streamlit_canvas import st_canvas
except ImportError:
    st.error("Falta instalar la librería de firmas. Asegúrate de incluir 'streamlit-drawable-canvas' en tu archivo requirements.txt")

# Configuración de la interfaz móvil
st.set_page_config(page_title="Gestión Motorhome", page_icon="🚐", layout="centered")

# --- BASE DE DATOS EN MEMORIA (Estado de la Sesión) ---
if "arrendatarios" not in st.session_state:
    st.session_state.arrendatarios = {
        "Torres Julio Emanuel": {
            "dni": "35.884.112",
            "contrato_firmado": False,
            "firma_imagen": None,
            "entrega": {"km": 0, "combustible": "Tanque Lleno", "observaciones": "", "fotos": {}},
            "devolucion": {"km": 0, "combustible": "Tanque Lleno", "observaciones": "", "fotos": {}}
        }
    }

# --- MENÚ LATERAL (SIDEBAR) ---
st.sidebar.title("🚐 Panel de Control")
st.sidebar.header("👤 Selección de Cliente")

opciones_clientes = list(st.session_state.arrendatarios.keys()) + ["+ Agregar Nuevo Cliente"]
cliente_seleccionado = st.sidebar.selectbox("Seleccionar Arrendatario", opciones_clientes)

# Lógica para registrar un nuevo cliente desde el teléfono
if cliente_seleccionado == "+ Agregar Nuevo Cliente":
    st.title("👤 Registrar Nuevo Cliente")
    nuevo_nombre = st.text_input("Nombre Completo:")
    nuevo_dni = st.text_input("DNI / Pasaporte:")
    if st.button("Guardar Nuevo Cliente"):
        if nuevo_nombre and nuevo_dni:
            st.session_state.arrendatarios[nuevo_nombre] = {
                "dni": nuevo_dni,
                "contrato_firmado": False,
                "firma_imagen": None,
                "entrega": {"km": 0, "combustible": "Tanque Lleno", "observaciones": "", "fotos": {}},
                "devolucion": {"km": 0, "combustible": "Tanque Lleno", "observaciones": "", "fotos": {}}
            }
            st.success(f"¡{nuevo_nombre} registrado con éxito!")
            st.rerun()
    st.stop()

# Cargar datos del cliente activo elegido
cliente_data = st.session_state.arrendatarios[cliente_seleccionado]

# Navegación interna entre los pasos del arriendo
seccion = st.sidebar.radio("Ir a la sección:", [
    "📄 1. Contrato y Firma", 
    "📤 2. Checklist de Entrega", 
    "📥 3. Checklist de Devolución", 
    "📋 4. Resumen General"
])

# --- SECCIÓN 1: CONTRATO DIGITAL Y FIRMA TÁCTIL ---
if seccion == "📄 1. Contrato y Firma":
    st.title("📄 Contrato de Arriendo Temporal")
    st.info(f"**Cliente:** {cliente_seleccionado} | **DNI:** {cliente_data['dni']}")
    
    texto_contrato = f"""
    **CONTRATO DE ARRIENDO TEMPORAL DE MOTORHOME**
    
    **Arrendador:** Juan Carlos Rocha | DNI: 28.995.906  
    **Arrendatario:** {cliente_seleccionado} | DNI: {cliente_data['dni']}  
    
    *   **Vehículo:** Mercedes Benz Sprinter (2001) | Patente: AAS411
    *   **Período:** Jueves 9 de julio de 2026 al Lunes 13 de julio de 2026.
    *   **Seguro:** El deducible/exceso aplicable en caso de siniestro es de **NZD $1.000**.
    
    *El arrendatario se compromete a devolver el vehículo limpio, con el tanque lleno y los depósitos de aguas grises y baño químico completamente vacíos.*
    """
    st.markdown(texto_contrato)
    
    st.markdown("---")
    st.subheader("✍️ Firma Táctil (Con el dedo en la pantalla)")
    
    if cliente_data["contrato_firmado"]:
        st.success("✅ Este contrato ya se encuentra firmado.")
        if cliente_data["firma_imagen"] is not None:
            st.image(cliente_data["firma_imagen"], caption="Firma del Arrendatario", width=300)
    else:
        st.write("Haga que el cliente dibuje su firma en el recuadro de abajo:")
        
        # Lienzo interactivo para firmar con el dedo
        canvas_result = st_canvas(
            fill_color="rgba(255, 255, 255, 1)",
            stroke_width=3,
            stroke_color="#000000",
            background_color="#FFFFFF",
            height=150,
            width=320,
            drawing_mode="freedraw",
            key="canvas_firma",
        )
        
        if st.button("📝 Registrar Firma"):
            if canvas_result.image_data is not None:
                cliente_data["firma_imagen"] = canvas_result.image_data
                cliente_data["contrato_firmado"] = True
                st.success("¡Firma guardada correctamente en el perfil!")
                st.rerun()

# --- SECCIÓN 2: HOJA DE ENTREGA (SALIDA) ---
elif seccion == "📤 2. Checklist de Entrega":
    st.title("📤 Hoja de Entrega (Salida)")
    st.subheader(f"Registro para: {cliente_seleccionado}")
    
    cliente_data["entrega"]["km"] = st.number_input("Kilometraje al entregar:", min_value=0, value=cliente_data["entrega"]["km"])
    cliente_data["entrega"]["combustible"] = st.selectbox("Combustible al entregar:", ["Tanque Lleno", "3/4", "1/2", "1/4"], index=0)
    
    st.markdown("---")
    st.subheader("📋 Estado del Equipamiento")
    st.checkbox("Cocina completa (Vajilla, ollas, utensilios, hervidor)")
    st.checkbox("Dormitorio completo (Almohadas, sábanas, mantas, toallas)")
    st.checkbox("Equipamiento del vehículo (Cables, mangueras, niveladores, llaves)")
    
    cliente_data["entrega"]["observaciones"] = st.text_area("Observaciones o daños previos encontrados:", value=cliente_data["entrega"]["observaciones"])
    
    st.markdown("---")
    st.subheader("📸 Fotos de Entrega (Usa la cámara del móvil)")
    st.camera_input("Foto Frontal Exterior", key="f_front_e")
    st.camera_input("Foto Interior General", key="f_int_e")
    st.camera_input("Foto Tablero (Kilometraje/Combustible)", key="f_tab_e")
    
    if st.button("Guardar Entrega"):
        st.success("¡Datos e imágenes de salida asociados al cliente!")

# --- SECCIÓN 3: HOJA DE DEVOLUCIÓN (RETORNO) ---
elif seccion == "📥 3. Checklist de Devolución":
    st.title("📥 Hoja de Devolución (Retorno)")
    st.subheader(f"Registro para: {cliente_seleccionado}")
    
    cliente_data["devolucion"]["km"] = st.number_input("Kilometraje al devolver:", min_value=0, value=cliente_data["devolucion"]["km"])
    cliente_data["devolucion"]["combustible"] = st.selectbox("Combustible al devolver:", ["Tanque Lleno", "Falta Combustible"], index=0)
    
    st.markdown("---")
    st.subheader("📋 Verificación de Devolución")
    st.checkbox("Interior limpio y ordenado")
    st.checkbox("Baño químico vaciado y limpio")
    st.checkbox("Depósito de aguas grises vaciado")
    st.checkbox("Todos los accesorios devueltos")
    
    cliente_data["devolucion"]["observaciones"] = st.text_area("Observaciones sobre el retorno:", value=cliente_data["devolucion"]["observaciones"])
    
    st.markdown("---")
    st.subheader("📸 Fotos de Devolución")
    st.camera_input("Foto Frontal Exterior (Retorno)", key="f_front_d")
    st.camera_input("Foto Tablero (Retorno)", key="f_tab_d")
    
    if st.button("Guardar Devolución"):
        st.success("¡Datos de retorno consolidados con éxito!")

# --- SECCIÓN 4: RESUMEN GENERAL ---
elif seccion == "📋 4. Resumen General":
    st.title("📋 Resumen Técnico del Alquiler")
    st.header(cliente_seleccionado)
    
    st.write(f"**DNI / Pasaporte:** {cliente_data['dni']}")
    st.write(f"**Contrato Firmado:** {'✅ SÍ' if cliente_data['contrato_firmado'] else '❌ NO'}")
    
    if cliente_data["firma_imagen"] is not None:
        st.image(cliente_data["firma_imagen"], caption="Firma del Arrendatario", width=200)
        
    st.markdown("---")
    st.subheader("📊 Comparativa de Estado")
    col1, col2 = st.columns(2)
    with col1:
        st.write("**ENTREGA (Salida):**")
        st.write(f"• KM: {cliente_data['entrega']['km']} km")
        st.write(f"• Combustible: {cliente_data['entrega']['combustible']}")
        if cliente_data["entrega"]["observaciones"]:
            st.write(f"*Notas:* {cliente_data['entrega']['observaciones']}")
    with col2:
        st.write("**DEVOLUCIÓN (Retorno):**")
        st.write(f"• KM: {cliente_data['devolucion']['km']} km")
        st.write(f"• Combustible: {cliente_data['devolucion']['combustible']}")
        if cliente_data["devolucion"]["observaciones"]:
            st.write(f"*Notas:* {cliente_data['devolucion']['observaciones']}")
        
    st.markdown("---")
    st.info("📲 **Para guardar o enviar:** Abre el menú de opciones de tu navegador web en el celular (los tres puntitos) y selecciona **'Compartir' -> 'Imprimir' -> 'Guardar como PDF'**. Se descargará un archivo digital completo listo para enviar por WhatsApp o guardar.")
