from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database.database import get_db
from models.user import User
from models.patient import Patient
from schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from auth.jwt import get_current_user

router = APIRouter(prefix="/patient", tags=["Patient Management"])

@router.post("/create", response_model=PatientResponse)
def create_patient(
    patient: PatientCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing_patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if existing_patient:
        raise HTTPException(status_code=400, detail="Patient profile already exists for this user")
    
    new_patient = Patient(**patient.model_dump(), user_id=current_user.id)
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    return new_patient

@router.get("/me", response_model=PatientResponse)
def get_my_patient_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")
    return patient

@router.put("/update", response_model=PatientResponse)
def update_patient_profile(
    patient_update: PatientUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")
    
    update_data = patient_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(patient, key, value)
    
    db.commit()
    db.refresh(patient)
    return patient

@router.delete("/delete")
def delete_patient_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")
    
    db.delete(patient)
    db.commit()
    return {"message": "Patient profile successfully deleted"}
