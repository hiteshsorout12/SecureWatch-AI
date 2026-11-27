from flask import Blueprint
from sqlalchemy import desc
from sqlalchemy.orm import sessionmaker

from database.connection import engine

from models.location_history import (
    LocationHistory
)

from models.device_status import (
    DeviceStatus
)

location_bp = Blueprint(
    "location",
    __name__
)

Session = sessionmaker(
    bind=engine
)


@location_bp.route(
    "/api/location",
    methods=["GET"]
)
def get_current_location():

    session = Session()

    try:

        # -----------------------------
        # Latest GPS Location
        # -----------------------------

        location = (
            session.query(LocationHistory)
            .order_by(
                desc(LocationHistory.timestamp)
            )
            .first()
        )

        if not location:

            return {

                "success": False,

                "message":
                    "Location not available."

            }, 404

        # -----------------------------
        # Current Device Status
        # -----------------------------

        device = (
            session.query(DeviceStatus)
            .filter(
                DeviceStatus.device_name
                == location.device_name
            )
            .first()
        )

        city = ""
        country = ""
        provider = "Windows Location"
        accuracy = None
        ip = ""

        if device:

            # City/country/provider come from DeviceStatus.
            # Since the tracker now maintains stability, this prevents UI oscillation.
            city = device.city or ""

            country = device.country or ""

            ip = device.ip_address or ""

            if hasattr(device, "provider"):

                provider = (

                    device.provider

                    or provider

                )

            if hasattr(device, "accuracy"):

                accuracy = (

                    device.accuracy

                )

        # Important: prevent UI oscillation between LocationHistory (lat/lon)
        # and DeviceStatus (city/provider). Use DeviceStatus city/country only
        # as a fallback; prefer provider label from DeviceStatus when available.
        # If DeviceStatus city is empty/missing, keep last known values blank.
        return {

            "success": True,

            "device_name":
                location.device_name,

            "latitude":
                float(location.latitude),

            "longitude":
                float(location.longitude),

            "city":
                city,

            "country":
                country,

            "provider":
                provider,

            "accuracy":
                accuracy,

            "ip":
                ip,

            "timestamp":
                str(location.timestamp)

        }

    except Exception as e:

        return {

            "success": False,

            "message": str(e)

        }, 500

    finally:

        session.close()