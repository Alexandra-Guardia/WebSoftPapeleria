import { useState } from "react";
import { FaEye, FaEyeSlash } from "react-icons/fa";
import "./CampoLogin.css";

export default function CampoLogin({
  icono,
  nombre,
  tipo = "text",
  valor,
  placeholder,
  prefijo,
  maxLength,
  autoComplete,
  mostrable = false,
  onCambio,
}) {
  const [visible, setVisible] = useState(false);
  const Icono = icono;
  const IconoOjo = visible ? FaEyeSlash : FaEye;

  return (
    <label className="campo-login">
      <Icono className="campo-login__icono" />
      <input
        className="campo-login__input"
        name={nombre}
        type={mostrable && visible ? "text" : tipo}
        placeholder={placeholder}
        aria-label={placeholder}
        maxLength={maxLength}
        autoComplete={autoComplete}
        value={valor}
        onChange={onCambio}
      />
      {prefijo && <span className="campo-login__prefijo">{prefijo}</span>}
      {mostrable && (
        <button
          type="button"
          className="campo-login__ojo"
          aria-label={visible ? "Ocultar contraseña" : "Mostrar contraseña"}
          onClick={() => setVisible(!visible)}
        >
          <IconoOjo />
        </button>
      )}
    </label>
  );
}