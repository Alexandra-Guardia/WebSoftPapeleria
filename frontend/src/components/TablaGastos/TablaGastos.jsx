import "./TablaGastos.css";

export default function TablaGastos({ gastos }) {
  return (
    <table className="tabla tabla-gastos">
      <thead>
        <tr>
          <th className="columna-id">ID</th>
          <th>EN QUÉ SE GASTÓ</th>
          <th>FECHA</th>
          <th>MONTO</th>
        </tr>
      </thead>
      <tbody>
        {gastos.map((gasto) => (
          <tr key={gasto.id}>
            <td className="columna-id">{gasto.id}</td>
            <td>{gasto.concepto}</td>
            <td>{gasto.fecha}</td>
            <td>$ {gasto.monto}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}