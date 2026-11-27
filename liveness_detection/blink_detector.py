import cv2
import mediapipe as mp
import math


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
# Eye Landmark Indices
# ----------------------------------

LEFT_EYE = [33, 160, 158, 133, 153, 144]

RIGHT_EYE = [362, 385, 387, 263, 373, 380]


# ----------------------------------
# Distance
# ----------------------------------

def distance(p1, p2):

    return math.sqrt(

        (p1.x - p2.x) ** 2 +

        (p1.y - p2.y) ** 2

    )


# ----------------------------------
# Eye Aspect Ratio
# ----------------------------------

def eye_aspect_ratio(landmarks, eye):

    p1 = landmarks[eye[0]]
    p2 = landmarks[eye[1]]
    p3 = landmarks[eye[2]]
    p4 = landmarks[eye[3]]
    p5 = landmarks[eye[4]]
    p6 = landmarks[eye[5]]

    vertical = (

        distance(p2, p6)

        +

        distance(p3, p5)

    ) / 2

    horizontal = distance(p1, p4)

    if horizontal == 0:

        return 0

    return vertical / horizontal


# ----------------------------------
# Detect Blink
# ----------------------------------

def detect_blink(frame):

    rgb = cv2.cvtColor(

        frame,

        cv2.COLOR_BGR2RGB

    )

    results = face_mesh.process(rgb)

    if not results.multi_face_landmarks:

        return {

            "face": False,

            "blink": False,

            "ear": 0

        }

    landmarks = results.multi_face_landmarks[0].landmark

    left_ear = eye_aspect_ratio(

        landmarks,

        LEFT_EYE

    )

    right_ear = eye_aspect_ratio(

        landmarks,

        RIGHT_EYE

    )

    ear = (

        left_ear +

        right_ear

    ) / 2

    if not hasattr(

        detect_blink,

        "eyes_closed"

    ):

        detect_blink.eyes_closed = False

        detect_blink.blinks = 0

    blink = False

    if ear < 0.20:

        detect_blink.eyes_closed = True

    else:

        if detect_blink.eyes_closed:

            detect_blink.blinks += 1

            blink = True

        detect_blink.eyes_closed = False

    return {

        "face": True,

        "blink": blink,

        "ear": round(ear, 3),

        "total_blinks": detect_blink.blinks

    }