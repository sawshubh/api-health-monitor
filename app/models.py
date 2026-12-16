import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class APICheckResult(Base):

    __tablename__ = 'api_check_results'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    endpoint: Mapped[str] = mapped_column(String(1000), nullable=False)
    response_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    response_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    response_time_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_healthy: Mapped[bool] = mapped_column(Boolean)
    error: Mapped[str | None] = mapped_column(Text)
    uuid: Mapped[UUID] = mapped_column(UUID, nullable=False)


    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class CheckRuns(Base):

    __tablename__ = 'check_runs'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    run_uuid: Mapped[UUID] = mapped_column(UUID, nullable=False)
    total_apis: Mapped[int | None] = mapped_column(Integer, nullable=True)
    healthy_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    unhealthy_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_ms: Mapped[float | None] = mapped_column(Float, nullable=True)

    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
