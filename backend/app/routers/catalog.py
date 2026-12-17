from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import require_roles
from app.models import Location, Service, SurveyorLocation, SurveyorProfile, SurveyorService, User, VerificationStatus
from app.schemas import LocationCreate, LocationResponse, LocationUpdate, ServiceCreate, ServiceResponse, ServiceUpdate, SurveyorPublic

router = APIRouter(prefix="/api/v1", tags=["Catalog and Discovery"])


@router.get("/services", response_model=list[ServiceResponse], summary="List active public services")
def list_services(db: Session = Depends(get_db)):
    return db.scalars(select(Service).where(Service.is_active == True).order_by(Service.name)).all()


@router.post("/services", response_model=ServiceResponse, status_code=201, dependencies=[Depends(require_roles("SUPER_ADMIN"))], summary="Create a service")
def create_service(payload: ServiceCreate, db: Session = Depends(get_db)):
    if db.scalar(select(Service).where(Service.name == payload.name)):
        raise HTTPException(status_code=409, detail="A service with this name already exists")
    service = Service(**payload.model_dump())
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@router.patch("/services/{service_id}", response_model=ServiceResponse, dependencies=[Depends(require_roles("SUPER_ADMIN"))])
def update_service(service_id: int, payload: ServiceUpdate, db: Session = Depends(get_db)):
    service = db.get(Service, service_id)
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(service, field, value)
    db.commit()
    db.refresh(service)
    return service


@router.get("/locations", response_model=list[LocationResponse], summary="List locations")
def list_locations(db: Session = Depends(get_db), level: str | None = None):
    stmt = select(Location).where(Location.is_active == True)
    if level:
        stmt = stmt.where(Location.level == level.upper())
    return db.scalars(stmt.order_by(Location.level, Location.name)).all()


@router.post("/locations", response_model=LocationResponse, status_code=201, dependencies=[Depends(require_roles("SUPER_ADMIN"))])
def create_location(payload: LocationCreate, db: Session = Depends(get_db)):
    if payload.parent_id:
        parent = db.get(Location, payload.parent_id)
        if not parent:
            raise HTTPException(status_code=404, detail="Parent location not found")
    location = Location(**payload.model_dump())
    db.add(location)
    db.commit()
    db.refresh(location)
    return location


@router.patch("/locations/{location_id}", response_model=LocationResponse, dependencies=[Depends(require_roles("SUPER_ADMIN"))])
def update_location(location_id: int, payload: LocationUpdate, db: Session = Depends(get_db)):
    location = db.get(Location, location_id)
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(location, field, value)
    db.commit()
    db.refresh(location)
    return location


@router.get("/surveyors/search", response_model=list[SurveyorPublic], summary="Search approved and active surveyors")
def search_surveyors(
    service_id: int | None = None,
    location_id: int | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    stmt = select(SurveyorProfile).join(User, SurveyorProfile.user_id == User.id).where(
        SurveyorProfile.verification_status == VerificationStatus.VERIFIED.value,
        User.account_status == "ACTIVE",
    )
    if service_id:
        stmt = stmt.join(SurveyorService, SurveyorService.surveyor_profile_id == SurveyorProfile.id).where(SurveyorService.service_id == service_id)
    if location_id:
        stmt = stmt.join(SurveyorLocation, SurveyorLocation.surveyor_profile_id == SurveyorProfile.id).where(SurveyorLocation.location_id == location_id)
    profiles = db.scalars(stmt.offset((page - 1) * size).limit(size).order_by(SurveyorProfile.id)).all()
    return [SurveyorPublic(id=p.id, full_name=p.user.full_name, organization_name=p.organization_name, bio=p.bio, years_experience=p.years_experience) for p in profiles]


@router.get("/surveyors/{surveyor_profile_id}", response_model=SurveyorPublic, summary="Get a public surveyor profile")
def get_surveyor(surveyor_profile_id: int, db: Session = Depends(get_db)):
    profile = db.get(SurveyorProfile, surveyor_profile_id)
    if not profile or profile.verification_status != VerificationStatus.VERIFIED.value or profile.user.account_status != "ACTIVE":
        raise HTTPException(status_code=404, detail="Surveyor not found")
    return SurveyorPublic(id=profile.id, full_name=profile.user.full_name, organization_name=profile.organization_name, bio=profile.bio, years_experience=profile.years_experience)
