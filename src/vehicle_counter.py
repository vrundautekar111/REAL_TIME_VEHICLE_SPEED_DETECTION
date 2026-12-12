
class VehicleCounter:

    def __init__(self):

        self.vehicle_ids = set()
        self.pedestrian_ids = set()

        self.class_counts = {
            "Car": 0,
            "Motorcycle": 0,
            "Bus": 0,
            "Truck": 0
        }

        self.counted_classes = {}

    def update(self, detections):

        for detection in detections:

            track_id = detection.get("id")

            if track_id is None:
                continue

            track_id = int(track_id)
            class_id = detection["class_id"]

            if class_id == 0:

                self.pedestrian_ids.add(track_id)

            elif class_id in [2, 3, 5, 7]:

                vehicle_type = {
                    2: "Car",
                    3: "Motorcycle",
                    5: "Bus",
                    7: "Truck"
                }[class_id]

                if track_id not in self.vehicle_ids:

                    self.vehicle_ids.add(track_id)

                    self.class_counts[vehicle_type] += 1

        return self.get_counts()

    def get_counts(self):

        return {
            "total_vehicles": len(self.vehicle_ids),
            "pedestrians": len(self.pedestrian_ids),
            "cars": self.class_counts["Car"],
            "motorcycles": self.class_counts["Motorcycle"],
            "buses": self.class_counts["Bus"],
            "trucks": self.class_counts["Truck"]
        }

    def reset(self):

        self.vehicle_ids.clear()
        self.pedestrian_ids.clear()

        for key in self.class_counts:
            self.class_counts[key] = 0
