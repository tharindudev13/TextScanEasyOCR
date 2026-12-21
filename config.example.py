import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent

MODEL_DIR = ROOT_DIR / "models" / "easyocr"
CAPTURE_DIR = ROOT_DIR / "captures"
OUTPUT_DIR = ROOT_DIR / "output"
LOG_DIR = ROOT_DIR / "logs"

PHONE_IP = os.getenv(
    "TEXTSCAN_PHONE_IP",
    "192.168.8.179"
)

CAMERA_PORT = int(
    os.getenv(
        "TEXTSCAN_CAMERA_PORT",
        "4747"
    )
)

CAMERA_URL = os.getenv(
    "TEXTSCAN_CAMERA_URL",
    f"http://{PHONE_IP}:{CAMERA_PORT}/video"
)

CAMERA_SOURCE = os.getenv(
    "TEXTSCAN_CAMERA_SOURCE",
    "url"
)

CAMERA_DEVICE_INDEX = int(
    os.getenv(
        "TEXTSCAN_CAMERA_DEVICE_INDEX",
        "0"
    )
)

CAMERA_ROTATION = os.getenv(
    "TEXTSCAN_CAMERA_ROTATION",
    "clockwise"
)

CAMERA_READ_FAILURE_LIMIT = 10

OCR_LANGUAGES = ['en']
OCR_GPU = False
OCR_BATCH_SIZE = 1
OCR_WORKERS = 0
OCR_CONFIDENCE_WARNING = 0.50

IMAGE_JPEG_QUALITY = 98
DOCUMENT_DETECTION_ENABLED = True
PDF_PAGE_WIDTH = 595.276

for directory in [
    MODEL_DIR,
    CAPTURE_DIR,
    OUTPUT_DIR,
    LOG_DIR
]:
    directory.mkdir(
        parents=True,
        exist_ok=True
    )
