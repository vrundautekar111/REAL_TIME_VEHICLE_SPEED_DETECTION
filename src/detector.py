
from pathlib import Path
from ultralytics import YOLO

from config.settings import (
    MODEL_PATH,
    CONFIDENCE_THRESHOLD,
    IMAGE_SIZE,
    DEVICE
)


class ObjectDetector:

    def __init__(self):

        if not Path(MODEL_PATH).exists():
            raise FileNotFoundError(
                f"YOLO model not found: {MODEL_PATH}"
            )

        self.model = YOLO(str(MODEL_PATH))

    def detect(self, frame):

        results = self.model.track(
            source=frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=CONFIDENCE_THRESHOLD,
            imgsz=IMAGE_SIZE,
            device=DEVICE,
            verbose=False
        )

        detections = []

        if not results:
            return detections

        result = results[0]

        if result.boxes is None:
            return detections

        boxes = result.boxes

        for index in range(len(boxes)):

            box = boxes[index]

            coordinates = (
                box.xyxy[0].cpu().numpy().tolist()
            )

            class_id = int(
                box.cls[0].item()
            )

            confidence = float(
                box.conf[0].item()
            )

            track_id = None

            if boxes.id is not None:

                track_id = int(
                    boxes.id[index].item()
                )

            detections.append({
                "id": track_id,
                "class_id": class_id,
                "confidence": confidence,
                "bbox": coordinates
            })

        return detections
