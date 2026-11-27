import uuid
from datetime import datetime

from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Float
from sqlalchemy import String

from database.base import Base


class DeviceStatus(Base):

    __tablename__ = "device_status"

    id = Column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    # ---------------------------------
    # Device Information
    # ---------------------------------

    device_name = Column(
        String(100),
        unique=True,
        nullable=False
    )

    status = Column(
        String(50),
        default="ONLINE"
    )

    # ---------------------------------
    # Network
    # ---------------------------------

    ip_address = Column(
        String(100)
    )

    wifi_name = Column(
        String(200)
    )

    # ---------------------------------
    # Location
    # ---------------------------------

    city = Column(
        String(100)
    )

    country = Column(
        String(100)
    )

    latitude = Column(
        String(100)
    )

    longitude = Column(
        String(100)
    )

    provider = Column(
        String(100),
        default="Windows Location"
    )

    accuracy = Column(
        Float,
        nullable=True
    )

    # ---------------------------------
    # Device Health
    # ---------------------------------

    battery_percent = Column(
        String(50)
    )

    # ---------------------------------
    # Tracking
    # ---------------------------------

    last_seen = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )