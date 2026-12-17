from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import require_roles
from app.models import AuditLog, Notification, RequestStatus, ServiceRequest, SurveyorProfile, User, VerificationStatus
from app.schemas import DashboardResponse, VerificationAction

router = APIRouter(prefix="/api/v1/admin", tags=["Administration"], dependencies=[Depends(require_roles("SUPER_ADMIN"))])


@router.get("/users")
def list_users(db: Session = Depends(get_db), role: str | None = None):
    stmt = select(User)
    if role:
        stmt = stmt.where(User.role == role.upper())
    users = db.scalars(stmt.order_by(User.id)).all()
    return [{"id": u.id, "email": u.email, "full_name": u.full_name, "role": u.role, "account_status": u.account_status} for u in users]


@router.patch("/users/{user_id}/status")
def update_user_status(user_id: int, account_status: str, db: Session = Depends(get_db), actor=Depends(require_roles("SUPER_ADMIN"))):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if account_status.upper() not in {"ACTIVE", "INACTIVE"}:
        raise HTTPException(status_code=400, detail="Status must be ACTIVE or INACTIVE")
    user.account_status = account_status.upper()
    db.add(AuditLog(actor_user_id=actor.id, action="UPDATE_USER_STATUS", entity_type="User", entity_id=user.id, details=f"status={user.account_status}"))
    db.commit()
    return {"message": "User status updated", "account_status": user.account_status}


@router.post("/surveyors/{surveyor_profile_id}/approve")
def approve_surveyor(surveyor_profile_id: int, db: Session = Depends(get_db), actor=Depends(require_roles("SUPER_ADMIN"))):
    profile = db.get(SurveyorProfile, surveyor_profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Surveyor profile not found")
    profile.verification_status = VerificationStatus.VERIFIED.value
    profile.rejection_reason = None
    db.add(AuditLog(actor_user_id=actor.id, action="APPROVE_SURVEYOR", entity_type="SurveyorProfile", entity_id=profile.id))
    db.add(Notification(user_id=profile.user_id, title="Surveyor approved", message="Your surveyor profile was verified and is now eligible for public search."))
    db.commit()
    return {"message": "Surveyor approved", "verification_status": profile.verification_status}


@router.post("/surveyors/{surveyor_profile_id}/reject")
def reject_surveyor(surveyor_profile_id: int, payload: VerificationAction, db: Session = Depends(get_db), actor=Depends(require_roles("SUPER_ADMIN"))):
    profile = db.get(SurveyorProfile, surveyor_profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Surveyor profile not found")
    profile.verification_status = VerificationStatus.REJECTED.value
    profile.rejection_reason = payload.reason or "Application rejected by administrator"
    db.add(AuditLog(actor_user_id=actor.id, action="REJECT_SURVEYOR", entity_type="SurveyorProfile", entity_id=profile.id, details=profile.rejection_reason))
    db.add(Notification(user_id=profile.user_id, title="Surveyor application rejected", message=profile.rejection_reason))
    db.commit()
    return {"message": "Surveyor rejected", "verification_status": profile.verification_status}


@router.post("/surveyors/{surveyor_profile_id}/suspend")
def suspend_surveyor(surveyor_profile_id: int, payload: VerificationAction, db: Session = Depends(get_db), actor=Depends(require_roles("SUPER_ADMIN"))):
    profile = db.get(SurveyorProfile, surveyor_profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Surveyor profile not found")
    profile.verification_status = VerificationStatus.SUSPENDED.value
    profile.rejection_reason = payload.reason or "Surveyor suspended by administrator"
    db.add(AuditLog(actor_user_id=actor.id, action="SUSPEND_SURVEYOR", entity_type="SurveyorProfile", entity_id=profile.id, details=profile.rejection_reason))
    db.commit()
    return {"message": "Surveyor suspended", "verification_status": profile.verification_status}


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(db: Session = Depends(get_db)):
    return DashboardResponse(
        users=db.scalar(select(func.count(User.id))),
        surveyors=db.scalar(select(func.count(SurveyorProfile.id))),
        pending_surveyors=db.scalar(select(func.count(SurveyorProfile.id)).where(SurveyorProfile.verification_status == VerificationStatus.PENDING_VERIFICATION.value)),
        clients=db.scalar(select(func.count(User.id)).where(User.role == "CLIENT")),
        requests=db.scalar(select(func.count(ServiceRequest.id))),
        completed_requests=db.scalar(select(func.count(ServiceRequest.id)).where(ServiceRequest.status == RequestStatus.COMPLETED.value)),
    )
