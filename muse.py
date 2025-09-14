import cv2
import os

# --- Load face cascade ---
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

# --- Overlay function ---
def overlay_image(background, overlay, x, y, scale=1):
    if overlay is None:
        return background

    if overlay.shape[2] == 3:  # no alpha channel
        overlay = cv2.cvtColor(overlay, cv2.COLOR_BGR2BGRA)

    overlay = cv2.resize(overlay, (0, 0), fx=scale, fy=scale)
    h, w, _ = overlay.shape

    if y + h > background.shape[0] or x + w > background.shape[1] or x < 0 or y < 0:
        return background

    alpha = overlay[:, :, 3] / 255.0
    for c in range(3):
        background[y:y+h, x:x+w, c] = (
            alpha * overlay[:, :, c] +
            (1 - alpha) * background[y:y+h, x:x+w, c]
        )
    return background

# --- Load clothing/accessories ---
def load_image(folder, filename):
    path = os.path.join("images", folder, filename)
    if not os.path.isfile(path):
        print(f"❌ Could not load {filename} from {folder}")
        return None
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    print(f"✅ Loaded {filename} from {folder}")
    return img

# --- Main AR loop ---
def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Cannot access camera")
        return

    style, gender = "casual", "men"
    clothing = load_image(os.path.join(style, gender), "shirt.png") if gender=="men" else load_image(os.path.join(style, gender), "top.png")

    print("Press keys to switch clothing:")
    print("'c' then 'm/w' = casual men/women")
    print("'f' then 'm/w' = festive men/women")
    print("'q' = quit")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)

            for (x, y, w, h) in faces:
                # Draw face box
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

                # Clothing overlay
                if clothing is not None:
                    shw = int(w * 2)
                    scale = shw / clothing.shape[1]
                    frame = overlay_image(frame, clothing, x - int(0.5 * w), y + h, scale)

            cv2.imshow("AR Smart Mirror", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('c'):  # casual
                print("Press 'm' for men or 'w' for women (casual)")
                next_key = cv2.waitKey(0) & 0xFF
                gender = "men" if next_key==ord('m') else "women"
                style = "casual"
                clothing = load_image(os.path.join(style, gender), "shirt.png") if gender=="men" else load_image(os.path.join(style, gender), "top.png")
            elif key == ord('f'):  # festive
                print("Press 'm' for men or 'w' for women (festive)")
                next_key = cv2.waitKey(0) & 0xFF
                gender = "men" if next_key==ord('m') else "women"
                style = "festive"
                clothing = load_image(os.path.join(style, gender), "shirt.png") if gender=="men" else load_image(os.path.join(style, gender), "top.png")

    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("Camera released safely!")

if __name__ == "__main__":
    main()
