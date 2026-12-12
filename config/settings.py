
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT_DIR / "models" / "yolov8n.pt"

DATA_DIR = ROOT_DIR / "data"
VIDEO_DIR = DATA_DIR / "videos"
OUTPUT_DIR = DATA_DIR / "output"
REPORT_DIR = ROOT_DIR / "reports"

ASSETS_DIR = ROOT_DIR / "assets"

for folder in [
    VIDEO_DIR,
    OUTPUT_DIR,
    REPORT_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)

# YOLO settings
CONFIDENCE_THRESHOLD = 0.35
IOU_THRESHOLD = 0.45
IMAGE_SIZE = 960

# Vehicle classes in COCO
VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}

PERSON_CLASS = 0

# Speed configuration
SPEED_LIMIT = 60
REAL_DISTANCE_METERS = 10.0

# Reference line positions as image-height ratios
LINE_1_RATIO = 0.45
LINE_2_RATIO = 0.70

# Detection
DEVICE = "cpu"
TRACKER_CONFIG = "bytetrack.yaml"
