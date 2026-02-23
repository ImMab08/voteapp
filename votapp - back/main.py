from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import engine, Base, get_db
from models import Candidato, Admin
from schemas import AdminCreate, AdminLogin, AdminResponse
from auth import hash_password, verify_password

from router.votes import router as votes_router
from router.students import router as students_router

app = FastAPI()

# Crear tablas
Base.metadata.create_all(bind=engine)

# CORS (Next.js)
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# REGISTRAR ROUTERS (IMPORTANTE)
app.include_router(votes_router)
app.include_router(students_router)


@app.get("/")
def root():
    return {"status": "API funcionando correctamente"}


# AUTENTICACION
@app.post("/auth/register", response_model=AdminResponse)
def register(admin: AdminCreate, db: Session = Depends(get_db)):
    existing = db.query(Admin).filter(Admin.email == admin.email).first()

    if existing:
        raise HTTPException(status_code=400, detail="Email ya registrado")

    new_admin = Admin(
        email=admin.email,
        password=hash_password(admin.password)
    )

    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return new_admin


@app.post("/auth/login")
def login(admin: AdminLogin, db: Session = Depends(get_db)):
    db_admin = db.query(Admin).filter(Admin.email == admin.email).first()

    if not db_admin:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    if not verify_password(admin.password, db_admin.password):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    return {
        "message": "Login exitoso",
        "admin_id": db_admin.id,
        "email": db_admin.email
    }


# CANDIDATOS
@app.post("/candidatos")
def crear_candidato(data: dict, db: Session = Depends(get_db)):
    candidato = Candidato(
        nombre=data["name"],
        curso=data["grade"],
        edad=0,
        rol=data["role"],  # personero o contralor
        propuesta=data["proposal"],
        votos=0
    )

    db.add(candidato)
    db.commit()
    db.refresh(candidato)
    return candidato


@app.get("/candidatos")
def obtener_candidatos(db: Session = Depends(get_db)):
    candidatos = db.query(Candidato).all()

    return [
        {
            "id": c.id,
            "name": c.nombre,
            "grade": c.curso,
            "role": c.rol,
            "proposal": c.propuesta,
            "votes": c.votos,
        }
        for c in candidatos
    ]


@app.put("/candidatos")
def actualizar_candidato(data: dict, db: Session = Depends(get_db)):
    candidato = db.query(Candidato).filter(Candidato.id == int(data["id"])).first()

    if not candidato:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")

    candidato.nombre = data["name"]
    candidato.curso = data["grade"]
    candidato.rol = data["role"]
    candidato.propuesta = data["proposal"]

    db.commit()
    db.refresh(candidato)

    return {"message": "Candidato actualizado"}


@app.delete("/candidatos")
def eliminar_candidato(id: int, db: Session = Depends(get_db)):
    candidato = db.query(Candidato).filter(Candidato.id == id).first()

    if not candidato:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")

    db.delete(candidato)
    db.commit()

    return {"message": "Candidato eliminado"}