import { useState } from "react";
import EncabezadoPagina from "../../components/EncabezadoPagina";
import BotonAccion from "../../components/BotonAccion";
import TablaEntradaGastos from "../../components/TablaEntradaGastos";
import TotalVenta from "../../components/TotalVenta";
import Modal from "../../components/Modal";
import FormularioEntradaGasto from "../../components/FormularioEntradaGasto";
import "./EntradaGastos.css";

const COMPRA = "Compra de mercancía";
const FILTROS = ["Todos", COMPRA, "Gasto general"];
const CODIGO_GASTO = /^GAS-\d{16}$/;
const CODIGO_COMPRA = /^E-\d{4}$/;

const siguienteCodigo = (registros, tipo) => {
  if (tipo === COMPRA) {
    const numero =
      registros
        .filter((registro) => CODIGO_COMPRA.test(registro.codigo))
        .reduce((max, registro) => Math.max(max, Number(registro.codigo.slice(2))), 0) + 1;
    return `E-${String(numero).padStart(4, "0")}`;
  }

  const numero =
    registros
      .filter((registro) => CODIGO_GASTO.test(registro.codigo))
      .reduce((max, registro) => Math.max(max, Number(registro.codigo.slice(4))), 0) + 1;
  return `GAS-${String(numero).padStart(16, "0")}`;
};

/*son ejemplos, es para ver si funcionaba*/
const registrosIniciales = [
  { id: 1, codigo: "E-0006", fechaHora: "2026-11-23 10:30", tipo: COMPRA, concepto: "Cuaderno profesional, Lápiz HB", importe: 1850, registro: "Admin", estado: "Activo", productos: [{ id: 1, cantidad: 30, costo: 40, precioNuevo: 55 }, { id: 2, cantidad: 13, costo: 50, precioNuevo: 60 }] },
  { id: 2, codigo: "GAS-0000000000000005", fechaHora: "2026-11-20 16:05", tipo: "Gasto general", concepto: "Pago de luz", importe: 640, registro: "Admin", estado: "Activo" },
  { id: 3, codigo: "GAS-0000000000000004", fechaHora: "2026-11-15 09:12", tipo: "Gasto general", concepto: "Pago de internet", importe: 499, registro: "Vendedor", estado: "Activo" },
  { id: 4, codigo: "GAS-0000000000000003", fechaHora: "2026-11-10 13:40", tipo: "Gasto general", concepto: "Pago duplicado de agua", importe: 200, registro: "Admin", estado: "Anulado" },
];

const productosEjemplo = [
  { id: 1, nombre: "Cuaderno profesional", stock: 6, precioActual: 50 },
  { id: 2, nombre: "Lápiz HB", stock: 3, precioActual: 55 },
  { id: 3, nombre: "Marcador negro", stock: 8, precioActual: 20 },
];

export default function EntradaGastos() {
  const [registros, setRegistros] = useState(registrosIniciales);
  const [modalAbierto, setModalAbierto] = useState(false);
  const [registroEditando, setRegistroEditando] = useState(null);
  const [filtro, setFiltro] = useState("Todos");

  const registrosVisibles =
    filtro === "Todos"
      ? registros
      : registros.filter((registro) => registro.tipo === filtro);

  const totalMostrado = Number(
    registrosVisibles
      .filter((registro) => registro.estado === "Activo")
      .reduce((suma, registro) => suma + registro.importe, 0)
      .toFixed(2)
  );

  const anularRegistro = (codigo) => {
    setRegistros(
      registros.map((registro) =>
        registro.codigo === codigo ? { ...registro, estado: "Anulado" } : registro
      )
    );
  };

  const abrirAgregar = () => {
    setRegistroEditando(null);
    setModalAbierto(true);
  };

  const abrirEditar = (codigo) => {
    setRegistroEditando(registros.find((registro) => registro.codigo === codigo));
    setModalAbierto(true);
  };

  const cerrarModal = () => {
    setModalAbierto(false);
    setRegistroEditando(null);
  };

  const guardarRegistro = (datos) => {
    if (registroEditando) {
      setRegistros(
        registros.map((registro) =>
          registro.codigo === registroEditando.codigo
            ? {
                ...registro,
                fechaHora: datos.fechaHora.replace("T", " "),
                concepto: datos.concepto,
                importe: datos.importe,
                productos: datos.productos,
              }
            : registro
        )
      );
      cerrarModal();
      return;
    }

    setRegistros([
      {
        id: Math.max(0, ...registros.map((registro) => registro.id)) + 1,
        codigo: siguienteCodigo(registros, datos.tipo),
        fechaHora: datos.fechaHora.replace("T", " "),
        tipo: datos.tipo,
        concepto: datos.concepto,
        importe: datos.importe,
        productos: datos.productos,
        registro: "Admin",
        estado: "Activo",
      },
      ...registros,
    ]);
    cerrarModal();
  };

  return (
    <>
      <EncabezadoPagina titulo="Entradas y Gastos" />
      <div className="entrada-gastos__barra">
        <div className="entrada-gastos__filtros">
          {FILTROS.map((opcion) => (
            <BotonAccion
              key={opcion}
              texto={opcion}
              variante={filtro === opcion ? "azul" : "turquesa"}
              onClick={() => setFiltro(opcion)}
            />
          ))}
        </div>
        <BotonAccion
          texto="Agregar registro"
          variante="verde"
          onClick={abrirAgregar}
        />
      </div>
      <TablaEntradaGastos
        registros={registrosVisibles}
        onEditar={abrirEditar}
        onAnular={anularRegistro}
      />
      <TotalVenta etiqueta="Total mostrado" monto={totalMostrado} destacado />
      <p className="entrada-gastos__nota">No incluye registros anulados</p>
      {modalAbierto && (
        <Modal
          titulo={registroEditando ? "Editar registro" : "Agregar registro"}
          onCerrar={cerrarModal}
        >
          <FormularioEntradaGasto
            registro={registroEditando}
            productosDisponibles={productosEjemplo}
            onGuardar={guardarRegistro}
            onCancelar={cerrarModal}
          />
        </Modal>
      )}
    </>
  );
}