import os
import pickle
import face_recognition

from pathlib import Path

# Robust absolute paths (fixes service/lock-screen CWD issues)
_THIS_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _THIS_DIR.parent

OWNER_FOLDER = _PROJECT_ROOT / "face_recognition_module" / "owner"

all_encodings = []

for filename in os.listdir(OWNER_FOLDER):

    if not filename.lower().endswith(
        (".jpg", ".jpeg", ".png")
    ):
        continue

    image_path = os.path.join(
        OWNER_FOLDER,
        filename
    )

    print(
        f"Processing: {filename}"
    )

    image = face_recognition.load_image_file(
        image_path
    )

    encodings = face_recognition.face_encodings(
        image
    )

    if len(encodings) == 0:

        print(
            f"❌ No face found in {filename}"
        )

        continue

    all_encodings.append(
        encodings[0]
    )

print(
    f"✅ Total Encodings: {len(all_encodings)}"
)

with open(
    "face_recognition_module/encodings/owner.pkl",
    "wb"
) as file:

    pickle.dump(
        all_encodings,
        file
    )

print(
    "🎉 Owner Registered Successfully"
)