const API_URL = import.meta.env.VITE_API_URL;

export async function api(ruta,{ method = 'GET', body } = {}) {
    const token = localStorage.getItem('token');
    const res = await fetch(`${API_URL}${ruta}`, {
        method,
        headers: {
            ...(body && { 'Content-Type': 'application/json' }),
            ...(token && { 'Authorization': `Bearer ${token}` }),
        },
        body: body ? JSON.stringify(body) : undefined, //objeto a json
    });
    // fetch no lanza error con un 401 o 500 , hay que revisarlo     
    if (!res.ok) {
        if (res.status === 401 && ruta !=="api/auth/login") {
            localStorage.removeItem('token');
            localStorage.removeItem('usuario');
            window.location.href = '/login';
        }
        const error = await res.json().catch(() => ({}));
        const mensaje = Array.isArray(error.details) // error 422
            ? error.details.map((e) => e.msg).join('. ')
            : error.detail;
        throw new Error(mensaje || `Error en la petición ${res.status}`);
    }
    //Aqui React recibe el json. Un 204 viene vacio
    return res.status === 204 ? null : res.json();
}
