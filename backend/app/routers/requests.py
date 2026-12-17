from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import require_roles
from app.models import AuditLog, ClientProfile, Notification, RequestStatus, Review, Service, ServiceRequest, SurveyorProfile, VerificationStatus
from app.schemas import RequestStatusUpdate, ReviewCreate, ServiceRequestCreate, ServiceRequestResponse

router = APIRouter(prefix="/api/v1", tags=["Service Requests"])


ALLOWED_TRANSITIONS = {
    RequestStatus.PENDING.value: {RequestStatus.ACCEPTED.value, RequestStatus.REJECTED.value, RequestStatus.CANCELLED.value},
    RequestStatus.ACCEPTED.value: {RequestStatus.IN_PROGRESS.value, RequestStatus.CANCELLED.value},
    RequestStatus.IN_PROGRESS.value: {RequestStatus.COMPLETED.value},
}


@router.post("/requests", response_model=ServiceRequestResponse, status_code=201, dependencies=[Depends(require_roles("CLIENT"))])
def create_request(payload: ServiceRequestCreate, db: Session = Depends(get_db), user=Depends(require_roles("CLIENT"))):
    client = db.query(ClientProfile).filter(ClientProfile.user_id == user.id).one()
    surveyor = db.get(SurveyorProfile, payload.surveyor_profile_id)
    if not surveyor or surveyor.verification_status != VerificationStatus.VERIFIED.value or surveyor.user.account_status != "ACTIVE":
        raise HTTPException(status_code=404, detail="Selected surveyor is not available")
    service = db.get(Service, payload.service_id)
    if not service or not service.is_active:
        raise HTTPException(status_code=404, detail="Selected service is not available")
    request = ServiceRequest(client_profile_id=client.id, **payload.model_dump(), status=RequestStatus.PENDING.value)
    db.add(request)
    db.flush()
    db.add(Notification(user_id=surveyor.user_id, title="New service request", message=f"A new request was submitted: {request.title}"))
    db.commit()
    db.refresh(request)
    return request


@router.get("/requests/my", response_model=list[ServiceRequestResponse], dependencies=[Depends(require_roles("CLIENT"))])
def list_my_requests(db: Session = Depends(get_db), user=Depends(require_roles("CLIENT"))):
    client = db.query(ClientProfile).filter(ClientProfile.user_id == user.id).one()
    return db.scalars(select(ServiceRequest).where(ServiceRequest.client_profile_id == client.id).order_by(ServiceRequest.id.desc())).all()


@router.get("/requests/{request_id}", response_model=ServiceRequestResponse)
def get_request(request_id: int, db: Session = Depends(get_db), user=Depends(require_roles("CLIENT", "SURVEYOR", "SUPER_ADMIN"))):
    request = db.get(ServiceRequest, request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    if user.role == "CLIENT" and request.client_profile_id != db.query(ClientProfile).filter(ClientProfile.user_id == user.id).one().id:
        raise HTTPException(status_code=403, detail="This request belongs to another client")
    if user.role == "SURVEYOR" and request.surveyor_profile_id != db.query(SurveyorProfile).filter(SurveyorProfile.user_id == user.id).one().id:
        raise HTTPException(status_code=403, detail="This request is assigned to another surveyor")
    return request


@router.patch("/requests/{request_id}/status", response_model=ServiceRequestResponse)
def update_request_status(request_id: int, payload: RequestStatusUpdate, db: Session = Depends(get_db), user=Depends(require_roles("CLIENT", "SURVEYOR", "SUPER_ADMIN"))):
    request = db.get(ServiceRequest, request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    target = payload.status.upper()
    if target not in {RequestStatus.CANCELLED.value, RequestStatus.ACCEPTED.value, RequestStatus.REJECTED.value, RequestStatus.IN_PROGRESS.value, RequestStatus.COMPLETED.value}:
        raise HTTPException(status_code=400, detail="Unknown request status")
    if target not in ALLOWED_TRANSITIONS.get(request.status, set()):
        raise HTTPException(status_code=409, detail=f"Cannot change status from {request.status} to {target}")

    if user.role == "CLIENT":
        client = db.query(ClientProfile).filter(ClientProfile.user_id == user.id).one()
        if request.client_profile_id != client.id or target != RequestStatus.CANCELLED.value:
            raise HTTPException(status_code=403, detail="Clients may only cancel their own requests before work progresses")
    elif user.role == "SURVEYOR":
        surveyor = db.query(SurveyorProfile).filter(SurveyorProfile.user_id == user.id).one()
        if request.surveyor_profile_id != surveyor.id:
            raise HTTPException(status_code=403, detail="This request is assigned to another surveyor")
    if target == RequestStatus.REJECTED.value:
        request.rejection_reason = payload.reason or "Rejected by surveyor"
    request.status = target
    db.add(AuditLog(actor_user_id=user.id, action="UPDATE_REQUEST_STATUS", entity_type="ServiceRequest", entity_id=request.id, details=f"status={target}"))
    db.commit()
    db.refresh(request)
    return request


@router.post("/requests/{request_id}/review")
def create_review(request_id: int, payload: ReviewCreate, db: Session = Depends(get_db), user=Depends(require_roles("CLIENT"))):
    request = db.get(ServiceRequest, request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    client = db.query(ClientProfile).filter(ClientProfile.user_id == user.id).one()
    if request.client_profile_id != client.id:
        raise HTTPException(status_code=403, detail="Only the associated client can review this request")
    if request.status != RequestStatus.COMPLETED.value:
        raise HTTPException(status_code=409, detail="A review requires a completed request")
    if db.query(Review).filter(Review.request_id == request.id).first():
        raise HTTPException(status_code=409, detail="This request already has a review")
    review = Review(request_id=request.id, **payload.model_dump())
    db.add(review)
    db.commit()
    db.refresh(review)
    return {"id": review.id, "request_id": review.request_id, "rating": review.rating, "comment": review.comment, "created_at": review.created_at}
