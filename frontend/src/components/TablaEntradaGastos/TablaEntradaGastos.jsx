import BotonAccion from "../BotonAccion";
import Etiqueta from "../Etiqueta";
import "./TablaEntradaGastos.css";

export default function TablaEntradaGastos({
  registros,
  onEditar = () => {},
  onAnular = () => {},
}) {
  return (
    <table className="tabla tabla-entradas-gastos">
      <thead>
        <tr>
          <th className="columna-id">ID</th>
          <th>CÓDIGO</th>
          <th>FECHA Y HORA</th>
          <th>TIPO</th>
          <th>CONCEPTO</th>
          <th>IMPORTE</th>
          <th>REGISTRÓ</th>
          <th>ESTADO</th>
          <th>ACCIONES</th>
        </tr>
      </thead>
      <tbody>
        {registros.map((registro) => {
          const anulado = registro.estado === "Anulado";

          return (
            <tr
              key={registro.codigo}
              className={anulado ? "tabla-entradas-gastos__fila--anulada" : ""}
            >
              <td className="columna-id">{registro.id}</td>
              <td>{registro.codigo}</td>
              <td>{registro.fechaHora}</td>
              <td>{registro.tipo}</td>
              <td>{registro.concepto}</td>
              <td className="tabla-entradas-gastos__importe">$ {registro.importe}</td>
              <td>{registro.registro}</td>
              <td>
                <Etiqueta
                  texto={registro.estado}
                  variante={anulado ? "gris" : "verde"}
                />
              </td>
              <td>
                {anulado ? (
                  "—"
                ) : (
                  <div className="tabla-entradas-gastos__acciones">
                    <BotonAccion
                      texto="Editar"
                      variante="verde"
                      onClick={() => onEditar(registro.codigo)}
                    />
                    <BotonAccion
                      texto="Anular"
                      variante="naranja"
                      onClick={() => onAnular(registro.codigo)}
                    />
                  </div>
                )}
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}