
import cv2
import easyocr
import sys

from datetime import datetime
from config import (
    CAMERA_URL,
    CAMERA_SOURCE,
    CAMERA_DEVICE_INDEX,
    MODEL_DIR,
    OUTPUT_DIR,
    OCR_LANGUAGES,
    OCR_GPU,
    OCR_BATCH_SIZE,
    OCR_WORKERS,
    IMAGE_JPEG_QUALITY,
    CAMERA_READ_FAILURE_LIMIT,
    CAMERA_ROTATION
)

from processing.image_processor import (
    process_document
)

from document_generator import (
    generate_searchable_pdf,
    generate_txt,
    generate_braille_json
)

from text2braile import (
    text_to_braille_cells
)


# ==================================================
# DIRECTORY INITIALIZATION
# ==================================================

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==================================================
# INITIALIZE OCR
# ==================================================

def initialize_ocr():

    if hasattr(sys.stdout, "reconfigure"):

        sys.stdout.reconfigure(
            encoding="utf-8",
            errors="replace"
        )

    print("\nInitializing EasyOCR...")

    reader = easyocr.Reader(
        OCR_LANGUAGES,
        gpu=OCR_GPU,
        model_storage_directory=str(MODEL_DIR),
        download_enabled=True
    )

    print("EasyOCR initialized successfully.")

    return reader


# ==================================================
# CAMERA CAPTURE
# ==================================================

def ensure_camera_window_support():

    has_no_gui = any(
        line.strip().startswith("GUI:")
        and line.strip().endswith("NONE")
        for line in cv2.getBuildInformation().splitlines()
    )

    if has_no_gui:

        raise RuntimeError(
            "This OpenCV installation has no GUI support, so the camera "
            "preview cannot open. Run: "
            "python -m pip uninstall -y opencv-python-headless; "
            "python -m pip install --force-reinstall opencv-python"
        )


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


def capture_pages(session_dir):

    original_dir = session_dir / "original_pages"

    original_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\nConnecting to Camera...")

    ensure_camera_window_support()

    if CAMERA_SOURCE == "url":

        camera_source = CAMERA_URL

    elif CAMERA_SOURCE == "device":

        camera_source = CAMERA_DEVICE_INDEX

    else:

        raise ValueError(
            "Unsupported camera source. Use 'url' or 'device'."
        )

    camera = cv2.VideoCapture(
        camera_source
    )

    if not camera.isOpened():

        raise RuntimeError(
            "Unable to connect to camera."
        )

    print("Camera connected successfully.")

    print("\nCONTROLS")
    print("C = Capture page")
    print("F = Finish scanning")
    print("Q = Cancel session")

    captured_pages = []

    cancelled = False
    read_failures = 0

    try:

        while True:

            success, frame = camera.read()

            if not success or frame is None:

                read_failures += 1

                if read_failures >= CAMERA_READ_FAILURE_LIMIT:

                    raise RuntimeError(
                        "Camera stopped sending frames. "
                        "Check the phone camera app and Wi-Fi connection."
                    )

                continue

            read_failures = 0
            frame = rotate_camera_frame(frame)
            preview = frame.copy()

            message = (
                f"Pages: {len(captured_pages)} | "
                "C: Capture | F: Finish | Q: Cancel"
            )

            cv2.putText(
                preview,
                message,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "TextScanEasyOCR - Live Camera",
                preview
            )

            key = cv2.waitKey(1) & 0xFF

            if key in (ord('c'), ord('C')):

                page_number = len(captured_pages) + 1

                image_path = (
                    original_dir /
                    f"page_{page_number:03d}.jpg"
                )

                saved = cv2.imwrite(
                    str(image_path),
                    frame,
                    [
                        cv2.IMWRITE_JPEG_QUALITY,
                        IMAGE_JPEG_QUALITY
                    ]
                )

                if saved:

                    captured_pages.append(image_path)

                    print(
                        f"Page {page_number} captured: "
                        f"{image_path}"
                    )

                else:

                    print("Image save failed.")

            elif key in (ord('f'), ord('F')):

                break

            elif key in (ord('q'), ord('Q')):

                captured_pages.clear()

                cancelled = True

                break
    finally:

        camera.release()

        try:
            cv2.destroyAllWindows()
        except cv2.error:
            print("Camera window cleanup was unavailable.")

    if cancelled:

        print("Scanning cancelled.")
        return []

    return captured_pages


# ==================================================
# PROCESS DOCUMENT PAGES
# ==================================================

def process_pages(reader, captured_pages, session_dir):

    processed_dir = (
        session_dir / "processed_pages"
    )

    processed_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    pages = []

    for index, image_path in enumerate(
        captured_pages,
        start=1
    ):

        print("\n" + "=" * 45)

        print(
            f"PROCESSING PAGE {index}/{len(captured_pages)}"
        )

        original = cv2.imread(
            str(image_path)
        )

        if original is None:

            print("Unable to load captured image.")
            continue

        # Image preprocessing
        corrected, enhanced = process_document(
            original
        )

        colour_path = (
            processed_dir /
            f"page_{index:03d}.jpg"
        )

        enhanced_path = (
            processed_dir /
            f"page_{index:03d}_ocr.jpg"
        )

        cv2.imwrite(
            str(colour_path),
            corrected,
            [cv2.IMWRITE_JPEG_QUALITY, 98]
        )

        cv2.imwrite(
            str(enhanced_path),
            enhanced,
            [cv2.IMWRITE_JPEG_QUALITY, 98]
        )

        # OCR recognition
        print("Running EasyOCR...")

        results = reader.readtext(
            enhanced,
            detail=1,
            paragraph=False,
            batch_size=OCR_BATCH_SIZE,
            workers=OCR_WORKERS,
            decoder="greedy"
        )

        formatted_results = []

        for bbox, text, confidence in results:

            braille_cells = text_to_braille_cells(
                text
            )

            formatted_results.append({
                "bbox": bbox,
                "text": text,
                "confidence": float(confidence),
                "braille_cells": braille_cells
            })

        print(
            "Text regions detected:",
            len(formatted_results)
        )

        pages.append({
            "image": colour_path,
            "results": formatted_results
        })

    return pages


# ==================================================
# MAIN APPLICATION
# ==================================================

def main():

    print("=" * 55)

    print("         TEXTSCAN - EASYOCR DOCUMENT SCANNER")

    print("=" * 55)

    # Generate session directory
    session_name = datetime.now().strftime(
        "session_%Y%m%d_%H%M%S"
    )

    session_dir = OUTPUT_DIR / session_name

    session_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # Initialize OCR once
    reader = initialize_ocr()

    # Capture document pages
    captured_pages = capture_pages(
        session_dir
    )

    if not captured_pages:

        print("\nNo pages captured.")
        return

    print(
        f"\nTotal captured pages: {len(captured_pages)}"
    )

    # Process captured pages
    pages = process_pages(
        reader,
        captured_pages,
        session_dir
    )

    if not pages:

        print("\nNo pages processed successfully.")
        return

    # Output paths
    pdf_path = session_dir / "document.pdf"

    txt_path = session_dir / "document.txt"

    braille_path = session_dir / "braille.json"

    # Generate searchable PDF
    generate_searchable_pdf(
        pages,
        pdf_path
    )

    # Generate TXT
    generate_txt(
        pages,
        txt_path
    )

    generate_braille_json(
        pages,
        braille_path
    )

    print("\n" + "=" * 55)

    print("          SCANNING COMPLETED")

    print("=" * 55)

    print("\nPDF:", pdf_path)

    print("TXT:", txt_path)

    print("Braille:", braille_path)

    print("\nProcessed pages:", len(pages))


if __name__ == "__main__":

    main()
