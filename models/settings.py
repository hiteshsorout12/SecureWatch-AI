from database.base import Base

from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import Boolean
from sqlalchemy import String


class Settings(Base):

    __tablename__ = "settings"

    id = Column(
        Integer,
        primary_key=True
    )

    startup = Column(
        Boolean,
        default=True
    )

    notifications = Column(
        Boolean,
        default=True
    )

    email_alerts = Column(
        Boolean,
        default=True
    )

    alarm_sound = Column(
        Boolean,
        default=True
    )

    email = Column(
        String,
        default="owner@example.com"
    )