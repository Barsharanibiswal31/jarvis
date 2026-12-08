import base64
import time
import cv2
import eel


def _push_ui_frame(frame, label="Scanning...", confidence_pct=0, status="scanning"):
    """Encode a BGR frame as base64 JPEG and send it to the Eel UI if active."""
    try:
        _, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
        b64 = base64.b64encode(buffer).decode('ascii')
        eel.updateFaceFrame(f"data:image/jpeg;base64,{b64}", label, confidence_pct, status)
    except Exception:
        pass


def AuthenticateFace(timeout_seconds=30):
    """Run live LBPH face recognition and stream preview frames to the UI."""
    flag = 0
    recognized_name = "Unknown"
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read('engine\\auth\\trainer\\trainer.yml')
    cascade_path = "engine\\auth\\haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)

    font = cv2.FONT_HERSHEY_SIMPLEX
    names = ['', 'Barsha']

    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cam.isOpened():
        cam = cv2.VideoCapture(0)

    if not cam.isOpened():
        try:
            eel.updateFaceFrame("", "Camera unavailable", 0, "error")
        except Exception:
            pass
        return 0

    cam.set(3, 640)
    cam.set(4, 480)

    min_w = int(0.05 * cam.get(3))
    min_h = int(0.05 * cam.get(4))

    start_time = time.time()
    matched_frames = 0
    required_frames = 6  # brief confirmation so the user sees the recognized face & name

    try:
        while time.time() - start_time < timeout_seconds:
            ret, img = cam.read()
            if not ret or img is None:
                time.sleep(0.05)
                continue

            img = cv2.flip(img, 1)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.2,
                minNeighbors=5,
                minSize=(min_w, min_h),
            )

            frame_label = "Looking for face..."
            frame_conf = 0
            frame_status = "scanning"

            for (x, y, w, h) in faces:
                pred_id, distance = recognizer.predict(gray[y:y + h, x:x + w])
                conf_pct = max(0, min(100, round(100 - distance)))

                if distance < 100 and 0 < pred_id < len(names) and names[pred_id]:
                    person_name = names[pred_id]
                    recognized_name = person_name
                    frame_label = person_name
                    frame_conf = conf_pct
                    frame_status = "matched"
                    box_color = (46, 229, 157)  # emerald green
                    matched_frames += 1
                else:
                    person_name = "Unknown"
                    frame_label = "Unknown face"
                    frame_conf = conf_pct
                    frame_status = "unknown"
                    box_color = (82, 82, 255)  # coral red
                    matched_frames = max(0, matched_frames - 1)

                cv2.rectangle(img, (x, y), (x + w, y + h), box_color, 2)
                cv2.putText(img, f"{person_name} ({conf_pct}%)", (x + 5, max(25, y - 10)),
                            font, 0.75, (255, 255, 255), 2)

            _push_ui_frame(img, frame_label, frame_conf, frame_status)

            if matched_frames >= required_frames:
                flag = 1
                _push_ui_frame(img, recognized_name, frame_conf, "verified")
                time.sleep(0.8)
                break

            time.sleep(0.03)
    finally:
        cam.release()
        cv2.destroyAllWindows()

    return flag
