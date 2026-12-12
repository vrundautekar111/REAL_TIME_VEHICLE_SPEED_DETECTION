
class ObjectTracker:

    def __init__(self):

        self.objects = {}

    def update(self, detections, timestamp):

        current_objects = {}

        for detection in detections:

            track_id = detection.get("id")

            if track_id is None:
                continue

            track_id = int(track_id)

            x1, y1, x2, y2 = detection["bbox"]

            center = (
                (x1 + x2) / 2,
                (y1 + y2) / 2
            )

            obj = {
                **detection,
                "id": track_id,
                "center": center,
                "timestamp": timestamp
            }

            current_objects[track_id] = obj

        self.objects = current_objects

        return current_objects
