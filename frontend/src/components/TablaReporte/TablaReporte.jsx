import "./TablaReporte.css";

export default function TablaReporte({ ventas }) {
  return (
    <table className="tabla tabla-reporte">
      <thead>
        <tr>
          <th className="columna-id">ID</th>
          <th>CÓDIGO</th>
          <th>PRODUCTOS VENDIDOS</th>
          <th>TOTAL VENDIDO</th>
          <th>FECHA</th>
        </tr>
      </thead>
      <tbody>
        {ventas.map((venta) => (
          <tr key={venta.codigo}>
            <td className="columna-id">{venta.id}</td>
            <td>{venta.codigo}</td>
            <td>{venta.productos}</td>
            <td>$ {venta.total}</td>
            <td>{venta.fecha}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
