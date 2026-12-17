from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class Message(BaseModel):
    message: str


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    phone: str | None = Field(default=None, max_length=50)
    password: str = Field(min_length=10, max_length=128)
    role: str = Field(pattern="^(CLIENT|SURVEYOR)$")


class LoginRequest(BaseModel):
    email: str = Field(min_length=1, max_length=255)
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=10, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    phone: str | None
    role: str
    account_status: str

    model_config = {"from_attributes": True}


class SurveyorProfileCreate(BaseModel):
    organization_name: str | None = Field(default=None, max_length=255)
    bio: str | None = Field(default=None, max_length=3000)
    years_experience: int = Field(default=0, ge=0, le=70)


class SurveyorProfileUpdate(SurveyorProfileCreate):
    pass


class SurveyorPublic(BaseModel):
    id: int
    full_name: str
    organization_name: str | None
    bio: str | None
    years_experience: int


class ClientProfileUpdate(BaseModel):
    address: str | None = Field(default=None, max_length=255)


class ServiceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=2000)


class ServiceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    is_active: bool | None = None


class ServiceResponse(BaseModel):
    id: int
    name: str
    description: str | None
    is_active: bool


class LocationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    level: str = Field(pattern="^(PROVINCE|DISTRICT|SECTOR|CELL|VILLAGE)$")
    parent_id: int | None = None


class LocationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    level: str | None = Field(default=None, pattern="^(PROVINCE|DISTRICT|SECTOR|CELL|VILLAGE)$")
    parent_id: int | None = None
    is_active: bool | None = None


class LocationResponse(BaseModel):
    id: int
    name: str
    level: str
    parent_id: int | None
    is_active: bool


class AssociationRequest(BaseModel):
    id: int


class VerificationAction(BaseModel):
    reason: str | None = Field(default=None, max_length=2000)


class ServiceRequestCreate(BaseModel):
    surveyor_profile_id: int
    service_id: int
    location_id: int | None = None
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=10, max_length=5000)


class RequestStatusUpdate(BaseModel):
    status: str
    reason: str | None = Field(default=None, max_length=2000)


class ServiceRequestResponse(BaseModel):
    id: int
    client_profile_id: int
    surveyor_profile_id: int
    service_id: int
    location_id: int | None
    title: str
    description: str
    status: str
    rejection_reason: str | None
    created_at: datetime


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=3000)


class ReviewResponse(BaseModel):
    id: int
    request_id: int
    rating: int
    comment: str | None
    created_at: datetime


class NotificationResponse(BaseModel):
    id: int
    title: str
    message: str
    is_read: bool
    created_at: datetime


class DashboardResponse(BaseModel):
    users: int
    surveyors: int
    pending_surveyors: int
    clients: int
    requests: int
    completed_requests: int
