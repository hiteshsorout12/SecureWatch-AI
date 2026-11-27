from database.connection import SessionLocal

from models.settings import Settings


def get_settings():

    db = SessionLocal()

    settings = db.query(
        Settings
    ).first()

    if not settings:

        settings = Settings()

        db.add(settings)

        db.commit()

        db.refresh(settings)

    db.close()

    return settings