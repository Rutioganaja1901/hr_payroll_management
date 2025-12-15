import os

# Optional: if face_recognition available:
try:
    import face_recognition
    FACE_LIB_AVAILABLE = True
except Exception:
    FACE_LIB_AVAILABLE = False

def get_face_encoding(image_path):
    if not FACE_LIB_AVAILABLE:
        raise RuntimeError("face_recognition not installed")
    image = face_recognition.load_image_file(image_path)
    encs = face_recognition.face_encodings(image)
    if len(encs) == 0:
        return None
    return encs[0]

def compare_encodings(enc1, enc2, tolerance=0.5):
    if not FACE_LIB_AVAILABLE:
        raise RuntimeError("face_recognition not installed")
    return face_recognition.compare_faces([enc1], enc2, tolerance)[0]
