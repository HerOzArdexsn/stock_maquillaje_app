import streamlit as st
import csv
import os

ARCHIVO = "productos.csv"
CAMPOS = ["codigo", "nombre", "marca", "modelo", "descripcion", "cantidad", "compra", "venta", "imagen"]

def cargar_productos():
    productos = []
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                productos.append({
                    "codigo": row["codigo"],
                    "nombre": row["nombre"],
                    "marca": row["marca"],
                    "modelo": row["modelo"],
                    "descripcion": row["descripcion"],
                    "cantidad": int(row["cantidad"]),
                    "compra": float(row["compra"]),
                    "venta": float(row["venta"]),
                    "imagen": row["imagen"]
                })
    return productos

def guardar_productos(productos):
    with open(ARCHIVO, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CAMPOS)
        writer.writeheader()
        for p in productos:
            writer.writerow(p)

if "productos" not in st.session_state:
    st.session_state.productos = cargar_productos()

st.title("💄 Stock de Maquillaje")

# Buscar por código
st.header("🔎 Buscar producto por código de barras")
codigo_buscado = st.text_input("Ingresa el código de barras")
if codigo_buscado:
    resultado = [p for p in st.session_state.productos if p["codigo"] == codigo_buscado]
    if resultado:
        p = resultado[0]
        idx = st.session_state.productos.index(p)
        st.success(f"Producto encontrado: {p['nombre']}")
        cols = st.columns([1, 3])
        with cols[0]:
            if p["imagen"]:
                st.image(p["imagen"], width=150)
        with cols[1]:
            st.write(f"**Marca:** {p['marca']}")
            st.write(f"**Modelo:** {p['modelo']}")
            st.write(f"**Descripción:** {p['descripcion']}")
            st.write(f"**Cantidad:** {p['cantidad']}")
            st.write(f"Compra: ${p['compra']} | Venta: ${p['venta']}")
        if st.button("📝 Editar producto encontrado"):
            st.session_state.editar = idx
    else:
        st.warning("No se encontró ningún producto con ese código.")

# Agregar producto
st.header("Agregar producto")
with st.form("agregar"):
    col1, col2 = st.columns(2)
    with col1:
        codigo = st.text_input("Código de barras")
        nombre = st.text_input("Nombre del producto")
        marca = st.text_input("Marca")
        modelo = st.text_input("Modelo")
        descripcion = st.text_area("Descripción")
    with col2:
        cantidad = st.number_input("Cantidad", min_value=0, step=1)
        compra = st.number_input("Precio de compra", min_value=0.0, step=0.01)
        venta = st.number_input("Precio de venta", min_value=0.0, step=0.01)

        imagen_archivo = st.file_uploader("Sube una imagen", type=["png", "jpg", "jpeg"])
        imagen_url_input = st.text_input("...o pega la URL de la imagen")
        imagen_url = ""

        if imagen_archivo:
            if not os.path.exists("imagenes"):
                os.makedirs("imagenes")
            ruta_local = os.path.join("imagenes", imagen_archivo.name)
            with open(ruta_local, "wb") as f:
                f.write(imagen_archivo.getbuffer())
            imagen_url = ruta_local
        elif imagen_url_input:
            imagen_url = imagen_url_input

    submitted = st.form_submit_button("Agregar")
    if submitted:
        nuevo = {
            "codigo": codigo,
            "nombre": nombre,
            "marca": marca,
            "modelo": modelo,
            "descripcion": descripcion,
            "cantidad": cantidad,
            "compra": compra,
            "venta": venta,
            "imagen": imagen_url
        }
        st.session_state.productos.append(nuevo)
        guardar_productos(st.session_state.productos)
        st.success("Producto agregado correctamente")

# Mostrar todos los productos
st.header("📋 Productos en stock")
if st.session_state.productos:
    for idx, p in enumerate(st.session_state.productos):
        with st.container():
            cols = st.columns([1, 3, 1])
            with cols[0]:
                if p["imagen"]:
                    st.image(p["imagen"], width=120)
            with cols[1]:
                st.subheader(p["nombre"])
                st.write(f"**Marca:** {p['marca']} | Modelo: {p['modelo']}")
                st.write(f"Descripción: {p['descripcion']}")
                st.write(f"Código: {p['codigo']}")
                st.write(f"Cantidad: {p['cantidad']} | Compra: ${p['compra']} | Venta: ${p['venta']}")
            with cols[2]:
                if st.button("📝 Editar", key=f"edit_{idx}"):
                    st.session_state.editar = idx
                if st.button("❌ Eliminar", key=f"del_{idx}"):
                    st.session_state.productos.pop(idx)
                    guardar_productos(st.session_state.productos)
                    st.experimental_rerun()

# Formulario para editar
if "editar" in st.session_state:
    idx = st.session_state.editar
    producto = st.session_state.productos[idx]
    st.header(f"✏️ Editar: {producto['nombre']}")
    with st.form("editar_form"):
        codigo = st.text_input("Código de barras", value=producto["codigo"])
        nombre = st.text_input("Nombre", value=producto["nombre"])
        marca = st.text_input("Marca", value=producto["marca"])
        modelo = st.text_input("Modelo", value=producto["modelo"])
        descripcion = st.text_area("Descripción", value=producto["descripcion"])
        cantidad = st.number_input("Cantidad", value=producto["cantidad"], min_value=0)
        compra = st.number_input("Precio de compra", value=producto["compra"], min_value=0.0)
        venta = st.number_input("Precio de venta", value=producto["venta"], min_value=0.0)
        imagen = st.text_input("URL o ruta de imagen", value=producto["imagen"])

        guardar = st.form_submit_button("Guardar cambios")
        if guardar:
            st.session_state.productos[idx] = {
                "codigo": codigo,
                "nombre": nombre,
                "marca": marca,
                "modelo": modelo,
                "descripcion": descripcion,
                "cantidad": cantidad,
                "compra": compra,
                "venta": venta,
                "imagen": imagen
            }
            guardar_productos(st.session_state.productos)
            del st.session_state.editar
            st.success("Producto modificado")
            st.experimental_rerun()

# Ganancia total
st.divider()
st.header("💰 Ganancia potencial")
ganancia = sum((p["venta"] - p["compra"]) * p["cantidad"] for p in st.session_state.productos)
st.metric("Si vendes todo", f"${ganancia:.2f}")
