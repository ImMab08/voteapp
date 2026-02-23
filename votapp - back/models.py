from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from database import Base
import enum


class RolEnum(str, enum.Enum):
    personero = "personero"
    contralor = "contralor"


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)


class Candidato(Base):
    __tablename__ = "candidatos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    curso = Column(String, nullable=False)
    edad = Column(Integer, default=0)
    rol = Column(String, nullable=False)  # personero o contralor
    propuesta = Column(String, nullable=False)
    votos = Column(Integer, default=0)


class Student(Base):
    __tablename__ = "estudiantes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    curso = Column(String, nullable=False)
    has_voted = Column(Boolean, default=False)

    # Relación con candidatos
    voto_personero_id = Column(Integer, ForeignKey("candidatos.id"), nullable=True)
    voto_contralor_id = Column(Integer, ForeignKey("candidatos.id"), nullable=True)