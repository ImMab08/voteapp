from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Student
from pydantic import BaseModel

router = APIRouter(prefix="/students", tags=["Students"])


class StudentCreate(BaseModel):
    nombre: str
    curso: str


@router.post("/")
def crear_estudiante(data: StudentCreate, db: Session = Depends(get_db)):
    estudiante = Student(
        nombre=data.nombre,
        curso=data.curso
    )
    db.add(estudiante)
    db.commit()
    db.refresh(estudiante)
    return estudiante


@router.get("/")
def listar_estudiantes(db: Session = Depends(get_db)):
    return db.query(Student).all()