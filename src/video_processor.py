
import cv2

from src.detector import ObjectDetector
from src.tracker import ObjectTracker
from src.speed_estimator import SpeedEstimator
from src.vehicle_counter import VehicleCounter
from src.analytics import TrafficAnalytics

from config.settings import (
    VEHICLE_CLASSES,
    PERSON_CLASS,
    LINE_1_RATIO,
    LINE_2_RATIO
)


class VideoProcessor:

    def __init__(
        self,
        speed_limit=60,
        distance=10.0
    ):

        self.detector = ObjectDetector()

        self.tracker = ObjectTracker()

        self.speed_estimator = SpeedEstimator(
            distance_meters=distance,
            line1_ratio=LINE_1_RATIO,
            line2_ratio=LINE_2_RATIO
        )

        self.counter = VehicleCounter()

        self.analytics = TrafficAnalytics()

        self.speed_limit = speed_limit

        self.last_objects = {}

        self.registered_ids = set()

    def process_frame(
        self,
        frame,
        timestamp=None
    ):

        if timestamp is None:
            import time
            timestamp = time.monotonic()

        height, width = frame.shape[:2]

        detections = self.detector.detect(frame)

        objects = self.tracker.update(
            detections,
            timestamp
        )

        self.counter.update(detections)

        # Reference lines
        line1 = int(height * LINE_1_RATIO)
        line2 = int(height * LINE_2_RATIO)

        cv2.line(
            frame,
            (0, line1),
            (width, line1),
            (255, 180, 30),
            2
        )

        cv2.line(
            frame,
            (0, line2),
            (width, line2),
            (30, 220, 100),
            2
        )

        cv2.putText(
            frame,
            "LINE 1",
            (width - 110, line1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 180, 30),
            2
        )

        cv2.putText(
            frame,
            "LINE 2",
            (width - 110, line2 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (30, 220, 100),
            2
        )

        for track_id, obj in objects.items():

            class_id = obj["class_id"]

            if class_id == PERSON_CLASS:

                label = "Person"

                color = (190, 100, 255)

            elif class_id in VEHICLE_CLASSES:

                label = VEHICLE_CLASSES[class_id]

                color = (50, 210, 100)

            else:

                continue

            x1, y1, x2, y2 = map(
                int,
                obj["bbox"]
            )

            center_x, center_y = obj["center"]

            speed = None

            if class_id in VEHICLE_CLASSES:

                speed = self.speed_estimator.update(
                    track_id,
                    center_y,
                    height,
                    timestamp
                )

            # Register each completed speed measurement once
            if (
                class_id in VEHICLE_CLASSES
                and speed is not None
                and track_id not in self.registered_ids
            ):

                self.registered_ids.add(track_id)

                self.analytics.add_vehicle(
                    track_id=track_id,
                    vehicle_type=label,
                    speed=speed,
                    speed_limit=self.speed_limit
                )

            # Individual vehicle color
            if speed is not None and speed > self.speed_limit:

                color = (40, 40, 255)

            # Bounding box
            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                color,
                2
            )

            # Label
            if class_id in VEHICLE_CLASSES:

                if speed is None:

                    speed_text = "MEASURING"

                else:

                    speed_text = f"{speed:.1f} km/h"

                label_text = (
                    f"ID {track_id} | "
                    f"{label} | {speed_text}"
                )

            else:

                label_text = f"ID {track_id} | {label}"

            (text_width, text_height), _ = (
                cv2.getTextSize(
                    label_text,
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    2
                )
            )

            label_y = max(22, y1 - 8)

            cv2.rectangle(
                frame,
                (x1, label_y - text_height - 10),
                (x1 + text_width + 8, label_y + 2),
                color,
                -1
            )

            cv2.putText(
                frame,
                label_text,
                (x1 + 4, label_y - 4),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2
            )

        self.last_objects = objects

        counts = self.counter.get_counts()

        analytics_stats = self.analytics.get_statistics()

        stats = {
            **counts,
            **analytics_stats,
            "active_objects": len(objects)
        }

        # Overlay live system information
        cv2.rectangle(
            frame,
            (10, 10),
            (285, 82),
            (10, 20, 35),
            -1
        )

        cv2.putText(
            frame,
            f"VEHICLES: {counts['total_vehicles']}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"VIOLATIONS: {analytics_stats['violations']}",
            (20, 62),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (50, 50, 255),
            2
        )

        return frame, stats
