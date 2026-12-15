def test_crear_con_salario_y_ciudad(crear):
    datos = crear(salario="1.750.905", ciudad="Ciudad Inventada")
    assert (datos["salario"], datos["ciudad"]) == (1750905, "Ciudad Inventada")
    assert datos["le_queda"] is None


def test_le_queda_resta_el_costo_de_la_ciudad(cliente, crear):
    cliente.put("/api/ciudades", json={"nombre": "Ciudad Inventada", "costo_mensual": 1200000})
    crear(salario=2000000, ciudad="ciudad inventada")
    fila = cliente.get("/api/postulaciones").json[0]
    assert (fila["costo_ciudad"], fila["le_queda"]) == (1200000, 800000)


def test_le_queda_negativo_si_no_alcanza(cliente, crear):
    cliente.put("/api/ciudades", json={"nombre": "Ciudad Cara", "costo_mensual": 2500000})
    crear(salario=1750905, ciudad="Ciudad Cara")
    assert cliente.get("/api/postulaciones").json[0]["le_queda"] == -749095


def test_guardar_ciudad_actualiza_sin_duplicar(cliente):
    cliente.put("/api/ciudades", json={"nombre": "Pueblo Prueba", "costo_mensual": 900000})
    lista = cliente.put("/api/ciudades", json={"nombre": "pueblo prueba", "costo_mensual": 950000}).json
    assert [c for c in lista if c["nombre"].lower() == "pueblo prueba"] == [
        {"nombre": "Pueblo Prueba", "costo_mensual": 950000}
    ]


def test_editar_salario(cliente, crear):
    pid = crear()["id"]
    assert cliente.patch(f"/api/postulaciones/{pid}", json={"salario": 3000000}).json["salario"] == 3000000
    assert cliente.patch(f"/api/postulaciones/{pid}", json={"salario": ""}).json["salario"] is None


def test_salario_no_numerico_es_422(cliente, crear):
    pid = crear()["id"]
    for malo in ("a convenir", -5, 1.5, True, "999999999999"):
        assert cliente.patch(f"/api/postulaciones/{pid}", json={"salario": malo}).status_code == 422


def test_ciudad_sin_nombre_es_422(cliente):
    assert cliente.put("/api/ciudades", json={"nombre": " ", "costo_mensual": 1}).status_code == 422


def test_ciudades_exige_json(cliente):
    assert cliente.put("/api/ciudades", data="nombre=x").status_code in (400, 415, 422)


def test_importar_lleva_salario_y_ciudad(cliente, tmp_path):
    archivo = tmp_path / "correos.json"
    archivo.write_text(
        '[{"gmail_hilo": "hiloprueba01", "empresa": "Empresa Importada Prueba", "cargo": "Aprendiz",'
        ' "canal": "portal", "estado": "enviada", "fecha_envio": "2026-12-01", "evento": "Confirmada",'
        ' "salario": 1750905, "ciudad": "Ciudad Inventada"}]',
        encoding="utf-8",
    )
    from app.modulos.importar import correos

    correos.importar(str(archivo))
    fila = cliente.get("/api/postulaciones?q=Importada").json[0]
    assert (fila["salario"], fila["ciudad"]) == (1750905, "Ciudad Inventada")
