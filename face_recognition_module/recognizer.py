import pickle
import cv2
import face_recognition


# ----------------------------------------
# Load Owner Encoding Once (robust absolute paths)
# ----------------------------------------

from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _THIS_DIR.parent

owner_pkl = _PROJECT_ROOT / "face_recognition_module" / "encodings" / "owner.pkl"

with open(
    owner_pkl,
    "rb"
) as file:

    OWNER_ENCODINGS = pickle.load(file)


# ----------------------------------------
# Recognize From Image File
# ----------------------------------------

def recognize_face(image_path):

    image = face_recognition.load_image_file(
        image_path
    )

    encodings = face_recognition.face_encodings(
        image
    )

    if len(encodings) == 0:

        return {

            "owner": False,

            "confidence": 0,

            "distance": 1.0

        }

    distances = face_recognition.face_distance(

        OWNER_ENCODINGS,

        encodings[0]

    )

    distance = min(distances)

    confidence = max(

        0,

        min(

            100,

            int((1 - distance) * 100)

        )

    )

    owner = distance < 0.55

    return {

        "owner": owner,

        "confidence": confidence,

        "distance": round(distance, 3)

    }


# ----------------------------------------
# Recognize From OpenCV Frame
# ----------------------------------------

def recognize_frame(frame):

    rgb = cv2.cvtColor(

        frame,

        cv2.COLOR_BGR2RGB

    )

    # ----------------------------------------
    # Detect Faces
    # ----------------------------------------

    locations = face_recognition.face_locations(
        rgb
    )

    # No face OR multiple faces
    if len(locations) != 1:

        return {

            "owner": False,

            "confidence": 0,

            "distance": 1.0

        }

    # ----------------------------------------
    # Encode Face
    # ----------------------------------------

    encodings = face_recognition.face_encodings(

        rgb,

        locations

    )

    if len(encodings) == 0:

        return {

            "owner": False,

            "confidence": 0,

            "distance": 1.0

        }

    # ----------------------------------------
    # Compare With Owner
    # ----------------------------------------

    distances = face_recognition.face_distance(

        OWNER_ENCODINGS,

        encodings[0]

    )

    distance = min(distances)

    confidence = max(

        0,

        min(

            100,

            int((1 - distance) * 100)

        )

    )

    owner = distance <=0.55

    return {

        "owner": owner,

        "confidence": confidence,

        "distance": round(distance, 3)

    }