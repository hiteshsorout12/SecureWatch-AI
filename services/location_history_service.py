from sqlalchemy.orm import sessionmaker

from database.connection import engine

from models.location_history import (
    LocationHistory
)

Session = sessionmaker(
    bind=engine
)


def save_location_history(
        device_name,
        latitude,
        longitude):

    session = Session()

    try:

        location = LocationHistory(
            device_name=device_name,
            latitude=latitude,
            longitude=longitude
        )

        session.add(location)

        session.commit()

        print("Location Saved")

    finally:

        session.close()