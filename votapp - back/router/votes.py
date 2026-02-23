from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models import Student, Candidato

router = APIRouter(prefix="/votes", tags=["Votes"])


class VoteRequest(BaseModel):
    student_id: int
    personero_id: int
    contralor_id: int


# Obtener estudiantes (para el frontend)
@router.get("/estudiantes")
def get_estudiantes(db: Session = Depends(get_db)):
    estudiantes = db.query(Student).all()

    return [
        {
            "id": e.id,
            "nombre": e.nombre,
            "curso": e.curso,
            "has_voted": e.has_voted,
        }
        for e in estudiantes
    ]


# Registrar voto
@router.post("/votar")
def votar(data: VoteRequest, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == data.student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")

    if student.has_voted:
        raise HTTPException(status_code=400, detail="Este estudiante ya votó")

    personero = db.query(Candidato).filter(Candidato.id == data.personero_id).first()
    contralor = db.query(Candidato).filter(Candidato.id == data.contralor_id).first()

    if not personero or not contralor:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")

    if personero.rol != "personero":
        raise HTTPException(status_code=400, detail="El candidato no es personero")

    if contralor.rol != "contralor":
        raise HTTPException(status_code=400, detail="El candidato no es contralor")

    # Sumar votos
    personero.votos += 1
    contralor.votos += 1

    # Marcar voto del estudiante
    student.has_voted = True
    student.voto_personero_id = data.personero_id
    student.voto_contralor_id = data.contralor_id

    db.commit()

    return {"message": "Voto registrado correctamente"}