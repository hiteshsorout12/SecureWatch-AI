from sqlalchemy.orm import sessionmaker

from database.connection import engine
from models.evidence import Evidence

Session = sessionmaker(bind=engine)


def create_evidence(
        event_id,
        photo_path,
        video_path,
        audio_path):

    session = Session()

    try:

        evidence = Evidence(
            event_id=event_id,
            photo_path=photo_path,
            video_path=video_path,
            audio_path=audio_path
        )

        session.add(evidence)
        session.commit()

        print("Evidence Saved")

    finally:

        session.close()

def update_evidence(
        event_id,
        video_path=None,
        audio_path=None):

    session = Session()

    try:

        evidence = session.query(Evidence).filter_by(
            event_id=event_id
        ).first()

        if evidence is None:

            return False

        if video_path is not None:

            evidence.video_path = video_path

        if audio_path is not None:

            evidence.audio_path = audio_path

        session.commit()

        print("Evidence Updated")

        return True

    finally:

        session.close()