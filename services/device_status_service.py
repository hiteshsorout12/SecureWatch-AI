from datetime import datetime

from sqlalchemy.orm import sessionmaker

from database.connection import engine
from models.device_status import DeviceStatus

Session = sessionmaker(bind=engine)


def update_device_status(
        device_name,
        ip_address=None,
        city=None,
        country=None,
        latitude=None,
        longitude=None,
        wifi_name="",
        battery_percent="",
        provider="Windows Location",
        accuracy=None):

    session = Session()

    try:

        device = (
            session.query(DeviceStatus)
            .filter(
                DeviceStatus.device_name == device_name
            )
            .first()
        )

        # -----------------------------------
        # Create New Device (First Time Only)
        # -----------------------------------

        if device is None:

            device = DeviceStatus(

                device_name=device_name,

                ip_address=ip_address,

                city=city,

                country=country,

                latitude=str(latitude)
                if latitude is not None
                else "",

                longitude=str(longitude)
                if longitude is not None
                else "",

                provider=provider,

                accuracy=accuracy,

                wifi_name=wifi_name,

                battery_percent=battery_percent,

                status="ONLINE"

            )

            session.add(device)

            print("New Device Registered")

        # -----------------------------------
        # Update Existing Device
        # -----------------------------------

        else:

            device.ip_address = ip_address

            device.city = city

            device.country = country

            device.latitude = (
                str(latitude)
                if latitude is not None
                else device.latitude
            )

            device.longitude = (
                str(longitude)
                if longitude is not None
                else device.longitude
            )

            device.wifi_name = wifi_name

            device.battery_percent = battery_percent

            device.status = "ONLINE"

            # Update optional fields only if
            # your model contains them.

            if hasattr(device, "provider"):

                device.provider = provider

            if hasattr(device, "accuracy"):

                device.accuracy = accuracy

            if hasattr(device, "last_seen"):

                device.last_seen = datetime.utcnow()

            print("Device Status Updated")

        session.commit()

        return True

    except Exception:

        session.rollback()

        raise

    finally:

        session.close()