
import cv2

from config import CAMERA_URL, CAMERA_ROTATION, CAPTURE_DIR


def rotate_camera_frame(frame):

    if CAMERA_ROTATION == "clockwise":

        return cv2.rotate(
            frame,
            cv2.ROTATE_90_CLOCKWISE
        )

    if CAMERA_ROTATION == "counterclockwise":

        return cv2.rotate(
            frame,
            cv2.ROTATE_90_COUNTERCLOCKWISE
        )

    if CAMERA_ROTATION == "180":

        return cv2.rotate(
            frame,
            cv2.ROTATE_180
        )

    if CAMERA_ROTATION == "none":

        return frame

    raise ValueError(
        f"Unsupported camera rotation: {CAMERA_ROTATION}"
    )


def main():

    CAPTURE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("=" * 50)
    print("       PHONE CAMERA TEST")
    print("=" * 50)

    print("Camera URL:", CAMERA_URL)

    camera = cv2.VideoCapture(CAMERA_URL)

    if not camera.isOpened():

        print("\nERROR: Cannot connect to camera.")
        print("Check the phone IP and Wi-Fi connection.")

        return

    print("\nCamera connected successfully.")

    print("Press C = Capture image")
    print("Press Q = Quit")

    try:

        while True:

            success, frame = camera.read()

            if not success or frame is None:
                print("Frame reception failed.")
                break

            frame = rotate_camera_frame(frame)
            preview = frame.copy()

            cv2.putText(
                preview,
                "C: Capture | Q: Quit",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "Phone Camera",
                preview
            )

            key = cv2.waitKey(1) & 0xFF

            if key in (ord('c'), ord('C')):

                image_path = CAPTURE_DIR / "test_capture.jpg"

                saved = cv2.imwrite(
                    str(image_path),
                    frame,
                    [cv2.IMWRITE_JPEG_QUALITY, 98]
                )

                if saved:
                    print("Image saved:", image_path)
                else:
                    print("Image save failed.")

            elif key in (ord('q'), ord('Q')):
                break
    finally:

        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
