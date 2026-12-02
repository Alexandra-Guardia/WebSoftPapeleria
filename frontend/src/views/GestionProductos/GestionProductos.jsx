import { useEffect, useState } from "react";
import EncabezadoPagina from "../../components/EncabezadoPagina";
import BotonAccion from "../../components/BotonAccion";
import TablaProductos from "../../components/TablaProductos";
import Modal from "../../components/Modal";
import FormularioProducto from "../../components/FormularioProducto";
import BarraBusqueda from "../../components/BarraBusqueda";
import DatoResumen from "../../components/DatoResumen";
import Aviso from "../../components/Aviso";
import FormularioCategoria from "../../components/FormularioCategoria";

import Loading from "../../components/Loading";

import {
  listarProductos,
  listarCategorias,
  crearProducto,
  actualizarProducto,
  desactivarProducto as desactivarProductoApi,
  crearCategoria,
} from "../../api/inventario";
import "./GestionProductos.css";

const BUSQUEDA_VALIDA = /^[^\p{C}]+$/u;
const MAX_BUSQUEDA = 100;

const sinAcentos = (texto) =>
  texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

// Convierte lo que manda el backend a lo que ya usa la tabla
const adaptarProducto = (p, cats) => ({
  id: p.id_producto,
  codigo: p.codigo,
  nombre: p.nombre,
  categoria: cats.find((c) => c.id_cat === p.id_cat)?.nombre ?? "",
  cantidad: p.stock,
  cantidadMinima: p.stockmin,
  precio: Number(p.precio), // el backend lo manda como texto: "5.00"
  activo: p.estado === "activo",
});

export default function GestionProductos() {
  const [productos, setProductos] = useState([]);
  const [modalAbierto, setModalAbierto] = useState(false);
  const [productoEditando, setProductoEditando] = useState(null);
  const [busqueda, setBusqueda] = useState("");
  const [terminoBusqueda, setTerminoBusqueda] = useState("");
  const [aviso, setAviso] = useState({ mensaje: "", tipo: "error" });
  const [categorias, setCategorias] = useState([]); // [{ id_cat, nombre }]
  const [modalCategoriaAbierto, setModalCategoriaAbierto] = useState(false);
  const [cargando, setCargando] = useState(true);

  // El formulario de producto solo necesita los nombres
  const nombresCategorias = categorias.map((c) => c.nombre);

  const mostrarError = (e) => setAviso({ mensaje: e.message, tipo: "error" });

  // Pide los productos al backend (buscar se filtra en el servidor)
  async function cargarProductos(texto = "", cats = categorias) {
    setCargando(true);
    try {
      const prods = await listarProductos({ limit: 100, buscar: texto });
      setProductos(prods.map((p) => adaptarProducto(p, cats)));
    } finally {
      setCargando(false);
    }
  }

  // Recarga la tabla con el filtro actual; no lanza error hacia afuera
  const recargar = async () => {
    try {
      await cargarProductos(terminoBusqueda);
    } catch (e) {
      mostrarError(e);
    }
  };

  useEffect(() => {
    async function cargar() {
      try {
        const [prods, cats] = await Promise.all([
          listarProductos({ limit: 100 }),
          listarCategorias(),
        ]);
        setCategorias(cats);
        setProductos(prods.map((p) => adaptarProducto(p, cats)));
      } catch (e) {
        mostrarError(e);
      } finally {
        setCargando(false);
      }
    }
    cargar();
  }, []);

  const buscarProducto = async () => {
    const texto = busqueda.trim().replace(/\s+/g, " ");

    if (texto && (texto.length > MAX_BUSQUEDA || !BUSQUEDA_VALIDA.test(texto))) {
      setAviso({
        mensaje: "La búsqueda no puede tener más de 100 caracteres ni caracteres de control",
        tipo: "error",
      });
      return;
    }

    setBusqueda(texto);
    setTerminoBusqueda(texto);
    setAviso({ mensaje: "", tipo: "error" });
    try {
      await cargarProductos(texto);
    } catch (e) {
      mostrarError(e);
    }
  };

  const desactivarProducto = async (id) => {
    try {
      await desactivarProductoApi(id);
      await recargar();
      setAviso({ mensaje: "Producto desactivado.", tipo: "exito" });
    } catch (e) {
      mostrarError(e);
    }
  };

  const abrirAgregar = () => {
    setProductoEditando(null);
    setModalAbierto(true);
  };

  const abrirEditar = (id) => {
    setProductoEditando(productos.find((producto) => producto.id === id));
    setModalAbierto(true);
  };

  const cerrarModal = () => {
    setModalAbierto(false);
    setProductoEditando(null);
  };

  // Sin try/catch a propósito: si falla, el error llega al formulario y él lo muestra
  const guardarProducto = async (datos) => {
    const id_cat =
      categorias.find((c) => c.nombre === datos.categoria)?.id_cat ?? null;

    if (productoEditando) {
      // PATCH solo acepta estos campos (codigo y nombre no se pueden cambiar)
      await actualizarProducto(productoEditando.id, {
        precio: datos.precio,
        stock: datos.cantidad,
        stockmin: datos.cantidadMinima,
        id_cat,
      });
    } else {
      await crearProducto({
        codigo: datos.codigo,
        nombre: datos.nombre,
        precio: datos.precio,
        stock: datos.cantidad,
        stockmin: datos.cantidadMinima,
        id_cat,
      });
    }

    cerrarModal();
    await recargar();
    setAviso({ mensaje: "Producto guardado correctamente.", tipo: "exito" });
  };

  // Devuelve un texto si hay error (FormularioCategoria lo muestra)
  const guardarCategoria = async (nombre) => {
    const repetida = categorias.some(
      (c) => sinAcentos(c.nombre) === sinAcentos(nombre)
    );
    if (repetida) return "Esa categoría ya existe.";

    try {
      const nueva = await crearCategoria({ nombre }); // { id_cat, nombre }
      setCategorias([...categorias, nueva]);
      setModalCategoriaAbierto(false);
      setAviso({ mensaje: "Categoría agregada correctamente.", tipo: "exito" });
    } catch (e) {
      return e.message;
    }
  };

  return (
    <>
      <Aviso
        mensaje={aviso.mensaje}
        tipo={aviso.tipo}
        onCerrar={() => setAviso({ mensaje: "", tipo: "error" })}
      />
      <EncabezadoPagina titulo="Gestión de productos" />
      <div className="gestion-productos__acciones">
        <BotonAccion
          texto="Agregar producto"
          variante="azul"
          activo={modalAbierto && !productoEditando}
          onClick={abrirAgregar}
        />
        <BotonAccion
          texto="Agregar categoría"
          variante="azul"
          activo={modalCategoriaAbierto}
          onClick={() => setModalCategoriaAbierto(true)}
        />
      </div>
      <BarraBusqueda
        valor={busqueda}
        placeholder="Buscar por nombre o código"
        onCambiar={setBusqueda}
        onBuscar={buscarProducto}
      />
      {cargando ? (
        <Loading />
      ) : (
        <>
          <TablaProductos
            productos={productos}
            onEditar={abrirEditar}
            onDesactivar={desactivarProducto}
          />
          <DatoResumen etiqueta="Productos encontrados" valor={productos.length} />
        </>
      )}

      {modalAbierto && (
        <Modal
          titulo={productoEditando ? "Editar producto" : "Agregar producto"}
          onCerrar={cerrarModal}
        >
          <FormularioProducto
            producto={productoEditando}
            categorias={nombresCategorias}
            onGuardar={guardarProducto}
            onCancelar={cerrarModal}
          />
        </Modal>
      )}

      {modalCategoriaAbierto && (
        <Modal
          titulo="Agregar categoría"
          onCerrar={() => setModalCategoriaAbierto(false)}
        >
          <FormularioCategoria
            onGuardar={guardarCategoria}
            onCancelar={() => setModalCategoriaAbierto(false)}
          />
        </Modal>
      )}
    </>
  );
}