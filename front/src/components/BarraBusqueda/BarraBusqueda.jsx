import { FaSearch } from "react-icons/fa";
import BotonAccion from "../BotonAccion";
import "./BarraBusqueda.css";

export default function BarraBusqueda({
  valor,
  placeholder = "Buscar por nombre o código",
  onCambiar,
  onAgregar,
  onBuscar,
}) {
  const accionEnter = onBuscar || onAgregar;

  return (
    <div className="barra-busqueda">
      <label className="barra-busqueda__campo">
        <span className="barra-busqueda__etiqueta">
          <FaSearch /> Producto:
        </span>
        <input
          className="barra-busqueda__input"
          type="text"
          placeholder={placeholder}
          maxLength={100}
          value={valor}
          onChange={(e) => onCambiar(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && accionEnter) {
              e.preventDefault();
              accionEnter();
            }
          }}
        />
      </label>
      {onAgregar && (
        <BotonAccion texto="Agregar" variante="turquesa" onClick={onAgregar} />
      )}
      {onBuscar && (
        <BotonAccion texto="Buscar" variante="azul" onClick={onBuscar} />
      )}
    </div>
  );
}