import "./BotonAccion.css";

export default function BotonAccion({ texto, variante = "turquesa", activo = false, onClick }) {
  return (
    <button
      type="button"
      className={`boton-accion boton-accion--${variante}${activo ? " boton-accion--activo" : ""}`}
      onClick={onClick}
    >
      {texto}
    </button>
  );
}