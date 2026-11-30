import { FaTrash } from "react-icons/fa";
import "./TablaCompra.css";

export default function TablaCompra({
  productos,
  onCambiar = () => {},
  onEliminar = () => {},
}) {
  return (
    <table className="tabla tabla-compra">
      <thead>
        <tr>
          <th className="columna-id">ID</th>
          <th>PRODUCTO</th>
          <th>STOCK ACTUAL</th>
          <th>CANTIDAD COMPRADA</th>
          <th>PRECIO MAYOREO $</th>
          <th>PRECIO ACTUAL $</th>
          <th>PRECIO NUEVO $</th>
          <th>SUBTOTAL</th>
          <th>QUITAR</th>
        </tr>
      </thead>
      <tbody>
        {productos.map((producto) => (
          <tr key={producto.id}>
            <td className="columna-id">{producto.id}</td>
            <td>{producto.nombre}</td>
            <td>{producto.stock}</td>
            <td>
              <input
                className="tabla-compra__campo"
                type="number"
                min="1"
                step="1"
                value={producto.cantidad}
                onChange={(e) => onCambiar(producto.id, "cantidad", e.target.value)}
              />
            </td>
            <td>
              <input
                className="tabla-compra__campo"
                type="number"
                min="0"
                step="0.01"
                value={producto.costo}
                onChange={(e) => onCambiar(producto.id, "costo", e.target.value)}
              />
            </td>
            <td>{producto.precioActual}</td>
            <td>
              <input
                className="tabla-compra__campo"
                type="number"
                min="0"
                step="0.01"
                value={producto.precioNuevo}
                onChange={(e) => onCambiar(producto.id, "precioNuevo", e.target.value)}
              />
            </td>
            <td>{Number((Number(producto.cantidad) * Number(producto.costo)).toFixed(2))}</td>
            <td>
              <button
                type="button"
                className="tabla__eliminar"
                aria-label="Quitar producto"
                onClick={() => onEliminar(producto.id)}
              >
                <FaTrash />
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}