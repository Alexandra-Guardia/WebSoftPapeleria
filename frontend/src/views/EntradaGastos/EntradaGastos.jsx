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

/*son ejemplos, es para ver si funcionaba*/
const registrosIniciales = [
  { folio: "E-0006", fechaHora: "2026-11-23 10:30", tipo: COMPRA, concepto: "Cuaderno profesional, Lápiz HB", importe: 1850, registro: "Admin", estado: "Activo", productos: [{ id: 1, cantidad: 30, costo: 40, precioNuevo: 55 }, { id: 2, cantidad: 13, costo: 50, precioNuevo: 60 }] },
  { folio: "G-0005", fechaHora: "2026-11-20 16:05", tipo: "Gasto general", concepto: "Pago de luz", importe: 640, registro: "Admin", estado: "Activo" },
  { folio: "G-0004", fechaHora: "2026-11-15 09:12", tipo: "Gasto general", concepto: "Pago de internet", importe: 499, registro: "Vendedor", estado: "Activo" },
  { folio: "G-0003", fechaHora: "2026-11-10 13:40", tipo: "Gasto general", concepto: "Pago duplicado de agua", importe: 200, registro: "Admin", estado: "Anulado" },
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

  const anularRegistro = (folio) => {
    setRegistros(
      registros.map((registro) =>
      registro.folio === folio ? { ...registro, estado: "Anulado" } : registro
      )
    );
  };

  const abrirAgregar = () => {
    setRegistroEditando(null);
    setModalAbierto(true);
  };

  const abrirEditar = (folio) => {
    setRegistroEditando(registros.find((registro) => registro.folio === folio));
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
          registro.folio === registroEditando.folio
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

    const numero =
      registros.reduce((max, r) => Math.max(max, Number(r.folio.slice(2))), 0) + 1;
    const prefijo = datos.tipo === COMPRA ? "E" : "G";

    setRegistros([
      {
        folio: `${prefijo}-${String(numero).padStart(4, "0")}`,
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