from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database.connection import SessionLocal
from ..schemas.scheme import SchemeOut
from ..database.models import Scheme

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/schemes", response_model=list[SchemeOut], tags=["Schemes"])
async def list_schemes(db: Session = Depends(get_db)):
    return db.query(Scheme).order_by(Scheme.scheme_name).all()

@router.get("/schemes/{scheme_id}", response_model=SchemeOut, tags=["Schemes"])
async def get_scheme(scheme_id: int, db: Session = Depends(get_db)):
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")
    return scheme
