from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db
from app.models import AppRestriction, User
from app.schemas import WeeklyStatItem, WeeklyStatsOut

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/weekly", response_model=WeeklyStatsOut)
def weekly_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = db.execute(
        select(
            AppRestriction.app_key,
            AppRestriction.app_name,
            func.coalesce(func.sum(AppRestriction.minutes_limit), 0).label("total_minutes"),
        ).where(
            AppRestriction.user_id == current_user.id,
        )
        .group_by(AppRestriction.app_key, AppRestriction.app_name)
        .order_by(AppRestriction.app_name.asc())
    ).all()

    total_minutes = sum(int(row.total_minutes or 0) for row in rows)
    if total_minutes == 0:
        return WeeklyStatsOut(week_total_minutes=0, items=[])

    items = []
    for row in rows:
        minutes = int(row.total_minutes or 0)
        percentage = round((minutes / total_minutes) * 100, 2)
        items.append(
            WeeklyStatItem(
                app_key=row.app_key,
                app_name=row.app_name,
                total_minutes=minutes,
                percentage=percentage,
            )
        )

    return WeeklyStatsOut(week_total_minutes=total_minutes, items=items)
