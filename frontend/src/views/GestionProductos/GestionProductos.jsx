import { useState } from "react";
import EncabezadoPagina from "../../components/EncabezadoPagina";
import BotonAccion from "../../components/BotonAccion";
import TablaProductos from "../../components/TablaProductos";
import Modal from "../../components/Modal";
import FormularioProducto from "../../components/FormularioProducto";
import BarraBusqueda from "../../components/BarraBusqueda";
import DatoResumen from "../../components/DatoResumen";
import Aviso from "../../components/Aviso";
import FormularioCategoria from "../../components/FormularioCategoria";
import "./GestionProductos.css";

const BUSQUEDA_VALIDA = /^[^\p{C}]+$/u;
const MAX_BUSQUEDA = 100;

const sinAcentos = (texto) =>
  texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

//info temporal mis amiguitos zentrixeros
const productosIniciales = [
  { id: 1, codigo: "CUA01-00001", nombre: "Cuaderno A5", categoria: "Libreta", cantidad: 10, cantidadMinima: 5, precio: 5.0, activo: true },
  { id: 2, codigo: "LAP01-00001", nombre: "Lapicero Azul", categoria: "Lapicero", cantidad: 25, cantidadMinima: 5, precio: 1.5, activo: true },
  { id: 3, codigo: "MAR01-00001", nombre: "Marcador Permanente", categoria: "Plumones", cantidad: 15, cantidadMinima: 5, precio: 2.75, activo: true },
  { id: 4, codigo: "REG01-00001", nombre: "Regla 30 cm", categoria: "Medidas", cantidad: 3, cantidadMinima: 5, precio: 3.0, activo: true },
];

export default function GestionProductos() {
  const [productos, setProductos] = useState(productosIniciales);
  const [modalAbierto, setModalAbierto] = useState(false);
  const [productoEditando, setProductoEditando] = useState(null);
  const [busqueda, setBusqueda] = useState("");
  const [terminoBusqueda, setTerminoBusqueda] = useState("");
  const [aviso, setAviso] = useState({ mensaje: "", tipo: "error" });
  const [categorias, setCategorias] = useState(["Libreta", "Lapicero", "Plumones", "Medidas"]);
  const [modalCategoriaAbierto, setModalCategoriaAbierto] = useState(false);
  const productosActivos = productos.filter((producto) => producto.activo);

  const productosVisibles = productosActivos.filter(
    (producto) =>
      producto.nombre.toLowerCase().includes(terminoBusqueda) ||
      producto.codigo.toLowerCase().includes(terminoBusqueda)
  );

  const buscarProducto = () => {
    const texto = busqueda.trim().replace(/\s+/g, " ");

    if (texto && (texto.length > MAX_BUSQUEDA || !BUSQUEDA_VALIDA.test(texto))) {
      setAviso({
        mensaje: "La búsqueda no puede tener más de 100 caracteres ni caracteres de control",
        tipo: "error",
      });
      return;
    }

    setBusqueda(texto);
    setTerminoBusqueda(texto.toLowerCase());
    setAviso({ mensaje: "", tipo: "error" });
  };

  const desactivarProducto = (id) => {
    setProductos(
      productos.map((producto) =>
        producto.id === id ? { ...producto, activo: false } : producto
      )
    );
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

  const guardarProducto = (datos) => {
    if (productoEditando) {
      setProductos(
        productos.map((producto) =>
          producto.id === productoEditando.id
            ? { ...producto, ...datos }
            : producto
        )
      );
    } else {
      const nuevoId = productos.reduce((max, p) => Math.max(max, p.id), 0) + 1;
      setProductos([...productos, { id: nuevoId, ...datos, activo: true }]);
    }
    cerrarModal();
  };

  const guardarCategoria = (nombre) => {
    const repetida = categorias.some(
      (categoria) => sinAcentos(categoria) === sinAcentos(nombre)
    );
    if (repetida) return "Esa categoría ya existe.";

    setCategorias([...categorias, nombre]);
    setModalCategoriaAbierto(false);
    setAviso({ mensaje: "Categoría agregada correctamente.", tipo: "exito" });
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
      <TablaProductos
        productos={productosVisibles}
        onEditar={abrirEditar}
        onDesactivar={desactivarProducto}
      />
      <DatoResumen etiqueta="Productos encontrados" valor={productosVisibles.length} />

      {modalAbierto && (
        <Modal
          titulo={productoEditando ? "Editar producto" : "Agregar producto"}
          onCerrar={cerrarModal}
        >
          <FormularioProducto
            producto={productoEditando}
            categorias={categorias}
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