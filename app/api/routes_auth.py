from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.utils.utils_db import get_db
from app.core.services.auth_service import issue_anon_token

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/anon")
def auth_anon(db: Session = Depends(get_db)):
    return issue_anon_token(db)
