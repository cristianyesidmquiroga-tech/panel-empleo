from app.modulos.postulaciones.duplicados import clave


def test_clave_ignora_tildes_sufijos_y_pais():
    assert clave("Compañía Inventada S.A.S.") == clave("compania inventada")
    assert clave("Inventada Colombia LTDA") == clave("Inventada")
    assert clave("Mercado Inventado (Bogotá)") == clave("MercadoInventado")


def test_misma_oferta_por_cargo_se_bloquea(cliente, crear):
    original = crear(empresa="Gamma Inventada SAS", cargo="Desarrollador Junior", estado="enviada")
    respuesta = cliente.post(
        "/api/postulaciones",
        json={"empresa": "gamma inventada", "cargo": "desarrollador junior", "canal": "portal"},
    )
    assert respuesta.status_code == 409
    assert respuesta.json["coincidencias"][0] | {"fecha_envio": None} == {
        "id": original["id"],
        "empresa": "Gamma Inventada SAS",
        "cargo": "Desarrollador Junior",
        "estado": "enviada",
        "fecha_envio": None,
        "motivo": "misma_oferta",
    }


def test_misma_oferta_por_enlace_se_bloquea(cliente, crear):
    crear(empresa="Delta Inventada", enlace_oferta="https://empleos.test/oferta/1")
    respuesta = cliente.post(
        "/api/postulaciones",
        json={"empresa": "Otra Inventada", "enlace_oferta": "https://empleos.test/oferta/1/"},
    )
    assert respuesta.status_code == 409
    assert respuesta.json["coincidencias"][0]["motivo"] == "misma_oferta"


def test_mismo_correo_se_avisa(cliente, crear):
    crear(empresa="Epsilon Inventada", destino="talento@epsilon.test")
    respuesta = cliente.post(
        "/api/postulaciones", json={"empresa": "Zeta Inventada", "destino": "TALENTO@epsilon.test"}
    )
    assert respuesta.status_code == 409
    assert respuesta.json["coincidencias"][0]["motivo"] == "mismo_correo"


def test_misma_empresa_otro_cargo_se_puede_forzar(cliente, crear):
    crear(empresa="Eta Inventada Colombia", cargo="Backend")
    cuerpo = {"empresa": "Eta Inventada", "cargo": "Frontend"}
    primera = cliente.post("/api/postulaciones", json=cuerpo)
    assert (primera.status_code, primera.json["coincidencias"][0]["motivo"]) == (409, "misma_empresa")
    segunda = cliente.post("/api/postulaciones", json=cuerpo | {"forzar": True})
    assert segunda.status_code == 201
    assert segunda.json["empresa"] == "Eta Inventada Colombia"


def test_consultar_repetidas_antes_de_postular(cliente, crear):
    crear(empresa="Theta Inventada", cargo="Aprendiz SENA")
    datos = cliente.get("/api/repetidas?empresa=THETA%20INVENTADA%20S.A.S.&cargo=aprendiz%20sena").json
    assert [c["motivo"] for c in datos] == ["misma_oferta"]
    assert cliente.get("/api/repetidas?empresa=Nadie%20Inventado").json == []


def test_editar_cargo_y_enlace(cliente, crear):
    pid = crear()["id"]
    datos = cliente.patch(
        f"/api/postulaciones/{pid}", json={"cargo": "Aprendiz", "enlace_oferta": "https://x.test"}
    ).json
    assert (datos["cargo"], datos["enlace_oferta"]) == ("Aprendiz", "https://x.test")
