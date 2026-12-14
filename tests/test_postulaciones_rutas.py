from datetime import date, timedelta


def test_crear_y_listar(cliente, crear):
    creada = crear(notas="Vacante de prueba")
    lista = cliente.get("/api/postulaciones").json
    assert [p["id"] for p in lista] == [creada["id"]]
    assert creada["estado"] == "preparada"
    assert creada["eventos"][0]["detalle"] == "Creada como preparada"


def test_crear_enviada_pone_fecha_de_hoy(crear):
    assert crear(estado="enviada")["fecha_envio"] == date.today().isoformat()


def test_crear_sin_empresa_es_422(cliente):
    respuesta = cliente.post("/api/postulaciones", json={"empresa": "  "})
    assert respuesta.status_code == 422


def test_empresa_repetida_no_se_duplica(cliente, crear):
    crear()
    crear(empresa="empresa inventada sas", canal="portal", forzar=True)
    assert {p["empresa"] for p in cliente.get("/api/postulaciones").json} == {"Empresa Inventada SAS"}


def test_cambiar_estado_registra_evento(cliente, crear):
    pid = crear()["id"]
    datos = cliente.patch(f"/api/postulaciones/{pid}", json={"estado": "enviada"}).json
    assert datos["estado"] == "enviada"
    assert datos["fecha_envio"] == date.today().isoformat()
    assert datos["eventos"][0]["detalle"] == "preparada → enviada"


def test_editar_notas_y_seguimiento(cliente, crear):
    pid = crear()["id"]
    datos = cliente.patch(
        f"/api/postulaciones/{pid}", json={"notas": "Llamar el lunes", "proximo_seguimiento": "2027-01-04"}
    ).json
    assert (datos["notas"], datos["proximo_seguimiento"]) == ("Llamar el lunes", "2027-01-04")
    assert len(datos["eventos"]) == 1


def test_estado_invalido_es_422(cliente, crear):
    pid = crear()["id"]
    assert cliente.patch(f"/api/postulaciones/{pid}", json={"estado": "contratado"}).status_code == 422


def test_fecha_invalida_es_422(cliente, crear):
    pid = crear()["id"]
    assert cliente.patch(f"/api/postulaciones/{pid}", json={"proximo_seguimiento": "mañana"}).status_code == 422


def test_editar_sin_campos_es_422(cliente, crear):
    pid = crear()["id"]
    assert cliente.patch(f"/api/postulaciones/{pid}", json={"empresa_id": 99}).status_code == 422


def test_texto_que_no_es_cadena_es_422(cliente, crear):
    pid = crear()["id"]
    assert cliente.patch(f"/api/postulaciones/{pid}", json={"notas": ["a"]}).status_code == 422


def test_agregar_evento(cliente, crear):
    pid = crear()["id"]
    respuesta = cliente.post(f"/api/postulaciones/{pid}/eventos", json={"tipo": "llamada", "detalle": "Me llamaron"})
    assert respuesta.status_code == 201
    evento = respuesta.json["eventos"][0]
    assert (evento["tipo"], evento["detalle"]) == ("llamada", "Me llamaron")


def test_evento_sin_detalle_o_tipo_raro_es_422(cliente, crear):
    pid = crear()["id"]
    assert cliente.post(f"/api/postulaciones/{pid}/eventos", json={"detalle": ""}).status_code == 422
    assert cliente.post(f"/api/postulaciones/{pid}/eventos", json={"tipo": "x", "detalle": "a"}).status_code == 422


def test_postulacion_inexistente_es_404(cliente):
    assert cliente.get("/api/postulaciones/999999").status_code == 404
    assert cliente.patch("/api/postulaciones/999999", json={"notas": "a"}).status_code == 404


def test_filtros_por_estado_y_texto(cliente, crear):
    crear(empresa="Alfa Inventada", estado="enviada")
    crear(empresa="Beta Inventada")
    assert [p["empresa"] for p in cliente.get("/api/postulaciones?estado=enviada").json] == ["Alfa Inventada"]
    assert [p["empresa"] for p in cliente.get("/api/postulaciones?q=beta").json] == ["Beta Inventada"]
    assert cliente.get("/api/postulaciones?estado=otro").status_code == 422


def test_resumen_cuenta_seguimientos_vencidos(cliente, crear):
    ayer = (date.today() - timedelta(days=1)).isoformat()
    abierta, cerrada = crear(empresa="Uno Inventada")["id"], crear(empresa="Dos Inventada")["id"]
    cliente.patch(f"/api/postulaciones/{abierta}", json={"proximo_seguimiento": ayer})
    cliente.patch(f"/api/postulaciones/{cerrada}", json={"proximo_seguimiento": ayer, "estado": "rechazada"})
    datos = cliente.get("/api/resumen").json
    assert (datos["total"], datos["seguimientos_hoy"]) == (2, 1)
    assert datos["por_estado"]["rechazada"] == 1


def test_panel_carga(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert b"<h1" in respuesta.data


def test_cerrar_quita_el_seguimiento(cliente, crear):
    pid = crear()["id"]
    cliente.patch(f"/api/postulaciones/{pid}", json={"proximo_seguimiento": "2027-01-04"})
    datos = cliente.patch(f"/api/postulaciones/{pid}", json={"estado": "rechazada"}).json
    assert datos["proximo_seguimiento"] is None
