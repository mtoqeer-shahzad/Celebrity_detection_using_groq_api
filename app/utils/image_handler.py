import cv2
from io import BytesIO
import numpy as np


async def process_image(image_file):  # ✅ async banana zaroori hai
    
    # Step 1 — FastAPI UploadFile se bytes paro
    image_byte = await image_file.read()  # ✅ Fix — .save() nahi, .read()

    # Step 2 — Numpy → Image
    nparray = np.frombuffer(image_byte, np.uint8)
    img = cv2.imdecode(nparray, cv2.IMREAD_COLOR)

    if img is None:  # ✅ Add — corrupt image check
        return image_byte, None

    # Step 3 — Grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Step 4 — Face Detector
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    # Step 5 — Detect
    faces = face_cascade.detectMultiScale(gray, 1.1, 5)

    # Step 6 — No face?
    if len(faces) == 0:
        return image_byte, None

    # Step 7 — Biggest face
    max_face = max(faces, key=lambda r: r[2] * r[3])

    # Step 8 — Rectangle draw karo
    (x, y, w, h) = max_face
    cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 3)

    # Step 9 — Save
    is_success, buffer = cv2.imencode(".jpg", img)
    return buffer.tobytes(), max_face