import os
from datetime import datetime, timezone

from sqlalchemy import ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///audit.db"))
Session = sessionmaker(engine, expire_on_commit=False)


def now():
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Alert(Base):
    __tablename__ = "alerts"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=now)
    equipment: Mapped[str]
    title: Mapped[str]
    sensor: Mapped[str]
    severity: Mapped[str]
    value: Mapped[float]
    message: Mapped[str]


class QueryLog(Base):
    __tablename__ = "queries"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=now)
    alert_id: Mapped[int] = mapped_column(ForeignKey("alerts.id"))
    operator: Mapped[str]
    question: Mapped[str]
    citations: Mapped[str]


class SignOff(Base):
    __tablename__ = "signoffs"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=now)
    alert_id: Mapped[int] = mapped_column(ForeignKey("alerts.id"))
    operator: Mapped[str]
    action: Mapped[str]
    comment: Mapped[str]


Base.metadata.create_all(engine)