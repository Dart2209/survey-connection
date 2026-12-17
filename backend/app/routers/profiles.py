from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import require_roles
from app.models import SurveyorProfile, SurveyorService, SurveyorLocation, ClientProfile, SurveyorDocument
from app.schemas import AssociationRequest, ClientProfileUpdate, SurveyorProfileUpdate

router = APIRouter(prefix="/api/v1", tags=["Profiles"])


@router.get("/surveyors/me")
def get_my_surveyor_profile(db: Session = Depends(get_db), user=Depends(require_roles("SURVEYOR"))):
    profile = db.query(SurveyorProfile).filter(SurveyorProfile.user_id == user.id).one()
    return {"id": profile.id, "organization_name": profile.organization_name, "bio": profile.bio, "years_experience": profile.years_experience, "verification_status": profile.verification_status}


@router.patch("/surveyors/me")
def update_my_surveyor_profile(payload: SurveyorProfileUpdate, db: Session = Depends(get_db), user=Depends(require_roles("SURVEYOR"))):
    profile = db.query(SurveyorProfile).filter(SurveyorProfile.user_id == user.id).one()
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return {"id": profile.id, "organization_name": profile.organization_name, "bio": profile.bio, "years_experience": profile.years_experience, "verification_status": profile.verification_status}


@router.post("/surveyors/me/services", status_code=201)
def add_surveyor_service(payload: AssociationRequest, db: Session = Depends(get_db), user=Depends(require_roles("SURVEYOR"))):
    profile = db.query(SurveyorProfile).filter(SurveyorProfile.user_id == user.id).one()
    if db.query(SurveyorService).filter_by(surveyor_profile_id=profile.id, service_id=payload.id).first():
        raise HTTPException(status_code=409, detail="Service is already associated")
    db.add(SurveyorService(surveyor_profile_id=profile.id, service_id=payload.id))
    db.commit()
    return {"message": "Service added"}


@router.delete("/surveyors/me/services/{service_id}", status_code=204)
def remove_surveyor_service(service_id: int, db: Session = Depends(get_db), user=Depends(require_roles("SURVEYOR"))):
    profile = db.query(SurveyorProfile).filter(SurveyorProfile.user_id == user.id).one()
    association = db.query(SurveyorService).filter_by(surveyor_profile_id=profile.id, service_id=service_id).first()
    if not association:
        raise HTTPException(status_code=404, detail="Service association not found")
    db.delete(association)
    db.commit()


@router.post("/surveyors/me/locations", status_code=201)
def add_surveyor_location(payload: AssociationRequest, db: Session = Depends(get_db), user=Depends(require_roles("SURVEYOR"))):
    profile = db.query(SurveyorProfile).filter(SurveyorProfile.user_id == user.id).one()
    if db.query(SurveyorLocation).filter_by(surveyor_profile_id=profile.id, location_id=payload.id).first():
        raise HTTPException(status_code=409, detail="Location is already associated")
    db.add(SurveyorLocation(surveyor_profile_id=profile.id, location_id=payload.id))
    db.commit()
    return {"message": "Location added"}


@router.get("/clients/me")
def get_my_client_profile(db: Session = Depends(get_db), user=Depends(require_roles("CLIENT"))):
    profile = db.query(ClientProfile).filter(ClientProfile.user_id == user.id).one()
    return {"id": profile.id, "address": profile.address}


@router.patch("/clients/me")
def update_my_client_profile(payload: ClientProfileUpdate, db: Session = Depends(get_db), user=Depends(require_roles("CLIENT"))):
    profile = db.query(ClientProfile).filter(ClientProfile.user_id == user.id).one()
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return {"id": profile.id, "address": profile.address}
