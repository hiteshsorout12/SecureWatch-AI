import cv2
import mediapipe as mp


# ----------------------------------
# MediaPipe Face Mesh
# ----------------------------------

mp_face_mesh = mp.solutions.face_mesh

face_mesh = mp_face_mesh.FaceMesh(

    max_num_faces=1,

    refine_landmarks=True,

    min_detection_confidence=0.5,

    min_tracking_confidence=0.5

)


# ----------------------------------
# Landmark IDs
# ----------------------------------

NOSE = 1

LEFT_FACE = 234

RIGHT_FACE = 454

FOREHEAD = 10

CHIN = 152


# ----------------------------------
# Detect Head Pose
# ----------------------------------

def detect_head_pose(frame):

    rgb = cv2.cvtColor(

        frame,

        cv2.COLOR_BGR2RGB

    )

    results = face_mesh.process(rgb)

    if not results.multi_face_landmarks:

        return {

            "face": False,

            "direction": "NONE"

        }

    landmarks = results.multi_face_landmarks[0].landmark

    nose = landmarks[NOSE]

    left = landmarks[LEFT_FACE]

    right = landmarks[RIGHT_FACE]

    forehead = landmarks[FOREHEAD]

    chin = landmarks[CHIN]

    # Horizontal Ratio
    left_distance = abs(nose.x - left.x)

    right_distance = abs(right.x - nose.x)

    horizontal_ratio = left_distance / (right_distance + 1e-6)

    # Vertical Ratio
    top_distance = abs(nose.y - forehead.y)

    bottom_distance = abs(chin.y - nose.y)

    vertical_ratio = top_distance / (bottom_distance + 1e-6)

    direction = "CENTER"

    if horizontal_ratio > 1.25:

        direction = "RIGHT"

    elif horizontal_ratio < 0.80:

        direction = "LEFT"

    elif vertical_ratio > 1.20:

        direction = "DOWN"

    elif vertical_ratio < 0.80:

        direction = "UP"

    return {

        "face": True,

        "direction": direction,

        "horizontal_ratio": round(horizontal_ratio, 2),

        "vertical_ratio": round(vertical_ratio, 2)

    }