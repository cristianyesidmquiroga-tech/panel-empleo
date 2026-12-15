from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensiones import Base

ESTADOS = ("preparada", "enviada", "vista", "respuesta", "entrevista", "rechazada", "oferta", "descartada")
CANALES = ("correo", "portal", "linkedin", "otro")


class Empresa(Base):
    __tablename__ = "empresas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(200), unique=True)
    pais: Mapped[str | None] = mapped_column(String(120))
    dedica: Mapped[str | None] = mapped_column(Text)
    portal: Mapped[str | None] = mapped_column(String(500))
    notas: Mapped[str | None] = mapped_column(Text)

    contactos: Mapped[list["Contacto"]] = relationship(back_populates="empresa", order_by="Contacto.id")


class Contacto(Base):
    __tablename__ = "contactos"

    id: Mapped[int] = mapped_column(primary_key=True)
    empresa_id: Mapped[int] = mapped_column(ForeignKey("empresas.id"))
    nombre: Mapped[str] = mapped_column(String(200))
    cargo: Mapped[str | None] = mapped_column(String(200))
    perfil: Mapped[str | None] = mapped_column(String(500))

    empresa: Mapped[Empresa] = relationship(back_populates="contactos")


class Postulacion(Base):
    __tablename__ = "postulaciones"
    __table_args__ = (
        CheckConstraint(f"estado IN {ESTADOS}", name="estado_valido"),
        CheckConstraint(f"canal IN {CANALES}", name="canal_valido"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    empresa_id: Mapped[int] = mapped_column(ForeignKey("empresas.id"))
    canal: Mapped[str] = mapped_column(String(20))
    destino: Mapped[str | None] = mapped_column(String(500))
    cargo: Mapped[str | None] = mapped_column(String(300))
    enlace_oferta: Mapped[str | None] = mapped_column(String(500))
    gmail_hilo: Mapped[str | None] = mapped_column(String(40), index=True, unique=True)
    salario: Mapped[int | None] = mapped_column(Integer)
    ciudad: Mapped[str | None] = mapped_column(String(120))
    estado: Mapped[str] = mapped_column(String(20), default="preparada")
    fecha_envio: Mapped[date | None] = mapped_column(Date)
    proximo_seguimiento: Mapped[date | None] = mapped_column(Date)
    notas: Mapped[str | None] = mapped_column(Text)
    creado: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, server_default=func.current_timestamp())

    empresa: Mapped[Empresa] = relationship()
    eventos: Mapped[list["Evento"]] = relationship(
        back_populates="postulacion", order_by="Evento.fecha.desc(), Evento.id.desc()"
    )


class Evento(Base):
    __tablename__ = "eventos"

    id: Mapped[int] = mapped_column(primary_key=True)
    postulacion_id: Mapped[int] = mapped_column(ForeignKey("postulaciones.id"))
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, server_default=func.current_timestamp())
    tipo: Mapped[str] = mapped_column(String(40))
    detalle: Mapped[str] = mapped_column(Text, default="")
    gmail_hilo: Mapped[str | None] = mapped_column(String(40), index=True)

    postulacion: Mapped[Postulacion] = relationship(back_populates="eventos")


class Ciudad(Base):
    __tablename__ = "ciudades"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), unique=True)
    costo_mensual: Mapped[int | None] = mapped_column(Integer)
