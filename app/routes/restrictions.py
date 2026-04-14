from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db
from app.models import AppRestriction, User
from app.schemas import RestrictionOut, RestrictionPatch, RestrictionSyncRequest

router = APIRouter(prefix="/restrictions", tags=["restrictions"])


@router.get("", response_model=list[RestrictionOut])
def list_restrictions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    restrictions = db.scalars(
        select(AppRestriction)
        .where(AppRestriction.user_id == current_user.id)
        .order_by(AppRestriction.app_name.asc())
    ).all()
    return restrictions


@router.put("", response_model=list[RestrictionOut])
def sync_restrictions(
    payload: RestrictionSyncRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.scalars(select(AppRestriction).where(AppRestriction.user_id == current_user.id)).all()
    existing_by_key = {item.app_key: item for item in existing}
    incoming_keys = {item.app_key for item in payload.restrictions}

    for key, item in existing_by_key.items():
        if key not in incoming_keys:
            db.delete(item)

    for item in payload.restrictions:
        if item.app_key in existing_by_key:
            current = existing_by_key[item.app_key]
            current.app_name = item.app_name
            current.platform = item.platform
            current.minutes_limit = item.minutes_limit
            current.started_at = item.started_at
        else:
            db.add(
                AppRestriction(
                    user_id=current_user.id,
                    app_key=item.app_key,
                    app_name=item.app_name,
                    platform=item.platform,
                    minutes_limit=item.minutes_limit,
                    started_at=item.started_at,
                )
            )

    db.commit()
    return db.scalars(
        select(AppRestriction)
        .where(AppRestriction.user_id == current_user.id)
        .order_by(AppRestriction.app_name.asc())
    ).all()


@router.patch("/{app_key}", response_model=RestrictionOut)
def update_restriction(
    app_key: str,
    payload: RestrictionPatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    restriction = db.scalar(
        select(AppRestriction).where(
            AppRestriction.user_id == current_user.id,
            AppRestriction.app_key == app_key,
        )
    )
    if restriction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restriction not found")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(restriction, key, value)

    db.commit()
    db.refresh(restriction)
    return restriction


@router.delete("/{app_key}", status_code=status.HTTP_204_NO_CONTENT)
def delete_restriction(
    app_key: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    restriction = db.scalar(
        select(AppRestriction).where(
            AppRestriction.user_id == current_user.id,
            AppRestriction.app_key == app_key,
        )
    )
    if restriction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restriction not found")

    db.delete(restriction)
    db.commit()
