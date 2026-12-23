from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.user import StudentProfile, User
from backend.app.schemas.auth import ProfileUpdateRequest, UserResponse

router = APIRouter(prefix="/api/profile", tags=["Profile"])


@router.get("", response_model=UserResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user.profile:
        current_user.profile = StudentProfile(user_id=current_user.id)
        db.commit()
        db.refresh(current_user)
    return UserResponse.model_validate(current_user)


@router.put("", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user.profile:
        current_user.profile = StudentProfile(user_id=current_user.id)
        db.flush()

    update_data = payload.model_dump(exclude_unset=True)
    full_name = update_data.pop("full_name", None)
    if full_name is not None:
        current_user.full_name = full_name.strip()

    for field, value in update_data.items():
        setattr(current_user.profile, field, value)

    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)
