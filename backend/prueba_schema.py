from pydantic import ValidationError
from app.schemas.producto import ProductoCreate, ProductoUpdate

base = dict(codigo="LAP-001", nombre="  Lápiz HB  ", precio="12.50", stock=10, stockmin=2)
print("OK  ->", ProductoCreate(**base))

malos = {
    "precio 0": {**base, "precio": "0"},
    "precio negativo": {**base, "precio": "-5"},
    "precio 3 decimales": {**base, "precio": "12.999"},
    "precio texto": {**base, "precio": "gratis"},
    "stock negativo": {**base, "stock": -1},
    "stock decimal": {**base, "stock": 1.5},
    "stock exagerado": {**base, "stock": 99999999},
    "estado inventado": {**base, "estado": "activoo"},
    "codigo con espacio": {**base, "codigo": "LAP 001"},
    "codigo vacío": {**base, "codigo": "   "},
    "codigo de 21 caracteres": {**base, "codigo": "A" * 21},
    "nombre de 101 caracteres": {**base, "nombre": "x" * 101},
    "falta nombre": {k: v for k, v in base.items() if k != "nombre"},
    "id_cat negativo": {**base, "id_cat": -1},
}
for caso, datos in malos.items():
    try:
        ProductoCreate(**datos)
        print(f"FALLO: '{caso}' pasó y no debía")
    except ValidationError as e:
        print(f"OK rechazado -> {caso}: {e.errors()[0]['msg']}")

casos_update = {
    "PATCH vacío": {},
    "precio null": {"precio": None},
    "precio negativo": {"precio": "-1"},
    "estado inventado": {"estado": "baja"},
}
for caso, datos in casos_update.items():
    try:
        ProductoUpdate(**datos)
        print(f"FALLO: update '{caso}' pasó y no debía")
    except ValidationError as e:
        print(f"OK rechazado -> update {caso}: {e.errors()[0]['msg']}")

print("PATCH válido ->", ProductoUpdate(precio="15.00"))
print("PATCH id_cat null (válido) ->", ProductoUpdate(id_cat=None))
print("PATCH estado inactivo (válido) ->", ProductoUpdate(estado="inactivo"))