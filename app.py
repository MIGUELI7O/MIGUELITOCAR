import os
from datetime import date
from decimal import Decimal, InvalidOperation

import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="MIGUELITOCAR - Sistema de Venta de Autos",
    page_icon="🚗",
    layout="wide",
)


def obtener_credencial(nombre: str):
    try:
        if nombre in st.secrets:
            return st.secrets[nombre]
    except Exception:
        pass
    return os.getenv(nombre)


SUPABASE_URL = obtener_credencial("SUPABASE_URL")
SUPABASE_KEY = obtener_credencial("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error(
        "Faltan SUPABASE_URL y SUPABASE_KEY. Configúralos en App settings -> Secrets en Streamlit Cloud."
    )
    st.stop()


@st.cache_resource
def init_supabase()[cite: 1]:
    return create_client(SUPABASE_URL, SUPABASE_KEY)


supabase = init_supabase()


def numero_decimal(valor, campo: str) -> float:
    try:
        numero = Decimal(str(valor).strip())
        if numero < 0:
            raise ValueError
        return float(numero)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"El campo {campo} debe ser un número válido y no negativo.")


st.title("🚗 MIGUELITOCAR")
st.caption("Sistema de gestión para compra y venta de autos")

menu = st.sidebar.radio(
    "Navegación",
    ["Inicio", "Autos", "Clientes", "Proveedores", "Ventas"],
)

# ---------------- INICIO ----------------
if menu == "Inicio":
    st.subheader("Resumen general")
    try:
        autos_res = supabase.table("autos").select("auto_id", count="exact").execute()
        clientes_res = supabase.table("clientes").select("cliente_id", count="exact").execute()
        ventas_res = supabase.table("ventas").select("venta_id", count="exact").execute()

        total_autos = autos_res.count if autos_res.count is not None else len(autos_res.data or [])
        total_clientes = clientes_res.count if clientes_res.count is not None else len(clientes_res.data or [])
        total_ventas = ventas_res.count if ventas_res.count is not None else len(ventas_res.data or [])

        col1, col2, col3 = st.columns(3)
        col1.metric("Total de Autos", total_autos)
        col2.metric("Total de Clientes", total_clientes)
        col3.metric("Total de Ventas", total_ventas)
    except Exception as error:
        st.error(f"No se pudo cargar el resumen: {error}")

# ---------------- AUTOS ----------------
elif menu == "Autos":
    st.subheader("Gestión de Autos")

    with st.expander("Registrar nuevo auto", expanded=True):
        with st.form("form_auto", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            marca = c1.text_input("Marca*")
            modelo = c2.text_input("Modelo*")
            anio = c3.number_input("Año*", min_value=1950, max_value=2100, value=2024, step=1)

            c4, c5, c6 = st.columns(3)
            color = c4.text_input("Color")
            kilometraje = c5.number_input("Kilometraje", min_value=0, value=0, step=100)
            precio_venta = c6.text_input("Precio de venta*")

            descripcion = st.text_area("Descripción")
            submitted = st.form_submit_button("Guardar auto")

            if submitted:
                try:
                    datos = {
                        "marca": marca.strip(),
                        "modelo": modelo.strip(),
                        "anio": int(anio),
                        "color": color.strip() or None,
                        "kilometraje": int(kilometraje or 0),
                        "precio_venta": numero_decimal(precio_venta, "precio"),
                        "estado": "disponible",
                        "descripcion": descripcion.strip() or None,
                    }
                    if not datos["marca"] or not datos["modelo"]:
                        raise ValueError("Marca y modelo son obligatorios.")
                    supabase.table("autos").insert(datos).execute()
                    st.success("Auto registrado correctamente.")
                    st.rerun()
                except Exception as error:
                    st.error(f"No se pudo registrar el auto: {error}")

    st.markdown("### Autos registrados")
    try:
        lista = supabase.table("autos").select("*").order("auto_id", desc=True).execute().data or []
        if lista:
            st.dataframe(lista, use_container_width=True)

            st.markdown("#### Eliminar un auto")
            col_sel, col_btn = st.columns([3, 1])
            ids_autos = [a["auto_id"] for a in lista if "auto_id" in a]
            if ids_autos:
                auto_a_eliminar = col_sel.selectbox("Selecciona ID de auto para eliminar", ids_autos)
                if col_btn.button("Eliminar auto", type="primary"):
                    try:
                        supabase.table("autos").delete().eq("auto_id", int(auto_a_eliminar)).execute()
                        st.success("Auto eliminado.")
                        st.rerun()
                    except Exception as error:
                        st.error(
                            f"No se pudo eliminar. Comprueba que el auto no tenga compras o ventas relacionadas: {error}"
                        )
        else:
            st.info("No hay autos registrados todavía.")
    except Exception as error:
        st.error(f"Error al consultar autos: {error}")

# ---------------- CLIENTES ----------------
elif menu == "Clientes":
    st.subheader("Gestión de Clientes")

    with st.expander("Registrar nuevo cliente", expanded=True):
        with st.form("form_cliente", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            dni = c1.text_input("DNI*")
            nombres = c2.text_input("Nombres*")
            apellidos = c3.text_input("Apellidos*")

            c4, c5 = st.columns(2)
            telefono = c4.text_input("Teléfono")
            direccion = c5.text_input("Dirección")

            submitted = st.form_submit_button("Guardar cliente")
            if submitted:
                try:
                    datos = {
                        "dni": dni.strip(),
                        "nombres": nombres.strip(),
                        "apellidos": apellidos.strip(),
                        "telefono": telefono.strip() or None,
                        "direccion": direccion.strip() or None,
                    }
                    if not datos["dni"] or not datos["nombres"] or not datos["apellidos"]:
                        raise ValueError("DNI, nombres y apellidos son obligatorios.")
                    supabase.table("clientes").insert(datos).execute()
                    st.success("Cliente registrado correctamente.")
                    st.rerun()
                except Exception as error:
                    st.error(f"No se pudo registrar el cliente: {error}")

    st.markdown("### Clientes registrados")
    try:
        lista = supabase.table("clientes").select("*").order("cliente_id", desc=True).execute().data or []
        if lista:
            st.dataframe(lista, use_container_width=True)
        else:
            st.info("No hay clientes registrados todavía.")
    except Exception as error:
        st.error(f"Error al consultar clientes: {error}")

# ---------------- PROVEEDORES ----------------
elif menu == "Proveedores":
    st.subheader("Gestión de Proveedores")

    with st.expander("Registrar nuevo proveedor", expanded=True):
        with st.form("form_proveedor", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            nombre = c1.text_input("Nombre*")
            telefono = c2.text_input("Teléfono")
            direccion = c3.text_input("Dirección")

            submitted = st.form_submit_button("Guardar proveedor")
            if submitted:
                try:
                    datos = {
                        "nombre": nombre.strip(),
                        "telefono": telefono.strip() or None,
                        "direccion": direccion.strip() or None,
                    }
                    if not datos["nombre"]:
                        raise ValueError("El nombre del proveedor es obligatorio.")
                    supabase.table("proveedores").insert(datos).execute()
                    st.success("Proveedor registrado correctamente.")
                    st.rerun()
                except Exception as error:
                    st.error(f"No se pudo registrar el proveedor: {error}")

    st.markdown("### Proveedores registrados")
    try:
        lista = supabase.table("proveedores").select("*").order("proveedor_id", desc=True).execute().data or []
        if lista:
            st.dataframe(lista, use_container_width=True)
        else:
            st.info("No hay proveedores registrados todavía.")
    except Exception as error:
        st.error(f"Error al consultar proveedores: {error}")

# ---------------- VENTAS ----------------
elif menu == "Ventas":
    st.subheader("Gestión de Ventas")

    try:
        clientes_lista = (
            supabase.table("clientes").select("cliente_id,nombres,apellidos").order("nombres").execute().data or []
        )
        vendedores_lista = (
            supabase.table("vendedores").select("vendedor_id,nombres,apellidos").order("nombres").execute().data or []
        )
        autos_lista = (
            supabase.table("autos")
            .select("auto_id,marca,modelo,anio,precio_venta")
            .eq("estado", "disponible")
            .order("marca")
            .execute()
            .data
            or []
        )
        ventas_lista = supabase.table("ventas").select("*").order("venta_id", desc=True).execute().data or []
    except Exception as error:
        clientes_lista, vendedores_lista, autos_lista, ventas_lista = [], [], [], []
        st.error(f"Error al cargar ventas: {error}. Revisa que exista al menos un vendedor.")

    with st.expander("Registrar nueva venta", expanded=True):
        with st.form("form_venta", clear_on_submit=True):
            opciones_clientes = {
                f"{c['nombres']} {c['apellidos']} (ID {c['cliente_id']})": c["cliente_id"]
                for c in clientes_lista
            }
            opciones_vendedores = {
                f"{v['nombres']} {v['apellidos']} (ID {v['vendedor_id']})": v["vendedor_id"]
                for v in vendedores_lista
            }
            opciones_autos = {
                f"{a['marca']} {a['modelo']} ({a['anio']}) - ${a['precio_venta']} (ID {a['auto_id']})": a
                for a in autos_lista
            }

            sel_cliente = st.selectbox("Cliente*", list(opciones_clientes.keys()) if opciones_clientes else ["Sin clientes"])
            sel_vendedor = st.selectbox("Vendedor*", list(opciones_vendedores.keys()) if opciones_vendedores else ["Sin vendedores"])
            sel_auto = st.selectbox("Auto disponible*", list(opciones_autos.keys()) if opciones_autos else ["Sin autos disponibles"])

            precio_sugerido = ""
            if opciones_autos and sel_auto in opciones_autos:
                precio_sugerido = str(opciones_autos[sel_auto].get("precio_venta", ""))

            total_input = st.text_input("Total de venta*", value=precio_sugerido)
            metodo_pago = st.selectbox("Método de pago", ["efectivo", "transferencia", "tarjeta", "financiamiento"])

            submitted = st.form_submit_button("Registrar venta")
            if submitted:
                try:
                    if not opciones_clientes or not opciones_vendedores or not opciones_autos:
                        raise ValueError("Debe existir al menos un cliente, un vendedor y un auto disponible.")

                    cliente_id = int(opciones_clientes[sel_cliente])
                    vendedor_id = int(opciones_vendedores[sel_vendedor])
                    auto_seleccionado = opciones_autos[sel_auto]
                    auto_id = int(auto_seleccionado["auto_id"])
                    precio = numero_decimal(total_input, "total")

                    auto = supabase.table("autos").select("*").eq("auto_id", auto_id).single().execute().data
                    if auto["estado"] != "disponible":
                        raise ValueError("Este auto no está disponible.")

                    venta = (
                        supabase.table("ventas")
                        .insert(
                            {
                                "cliente_id": cliente_id,
                                "vendedor_id": vendedor_id,
                                "fecha_venta": date.today().isoformat(),
                                "total": precio,
                                "metodo_pago": metodo_pago,
                            }
                        )
                        .execute()
                        .data[0]
                    )

                    supabase.table("detalle_venta").insert(
                        {
                            "venta_id": venta["venta_id"],
                            "auto_id": auto_id,
                            "precio_unitario": precio,
                            "cantidad": 1,
                            "subtotal": precio,
                        }
                    ).execute()

                    supabase.table("autos").update({"estado": "vendido"}).eq("auto_id", auto_id).execute()

                    st.success("Venta registrada correctamente.")
                    st.rerun()
                except Exception as error:
                    st.error(f"No se pudo registrar la venta: {error}")

    st.markdown("### Ventas registradas")
    if ventas_lista:
        st.dataframe(ventas_lista, use_container_width=True)
    else:
        st.info("No hay ventas registradas todavía.")
