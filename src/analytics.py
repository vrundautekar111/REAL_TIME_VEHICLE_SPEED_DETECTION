
import pandas as pd
from datetime import datetime


class TrafficAnalytics:

    def __init__(self):

        self.vehicle_records = []
        self.violations = []
        self.speed_history = []

        self.recorded_ids = set()

    def add_vehicle(
        self,
        track_id,
        vehicle_type,
        speed,
        speed_limit
    ):

        if track_id in self.recorded_ids:
            return

        self.recorded_ids.add(track_id)

        record = {
            "id": track_id,
            "vehicle": vehicle_type,
            "speed": float(speed),
            "limit": speed_limit,
            "time": datetime.now().strftime(
                "%H:%M:%S"
            ),
            "status": (
                "OVERSPEED"
                if speed > speed_limit
                else "NORMAL"
            )
        }

        self.vehicle_records.append(record)

        self.speed_history.append({
            "time": record["time"],
            "speed": float(speed)
        })

        if speed > speed_limit:

            self.violations.append(record.copy())

    def get_statistics(self):

        speeds = [
            item["speed"]
            for item in self.vehicle_records
        ]

        return {
            "average_speed": (
                round(sum(speeds) / len(speeds), 1)
                if speeds else 0
            ),
            "max_speed": (
                max(speeds)
                if speeds else 0
            ),
            "violations": len(self.violations)
        }

    def get_speed_distribution(self):

        speeds = [
            item["speed"]
            for item in self.vehicle_records
        ]

        return {
            "0-20 km/h": sum(
                0 <= s < 20 for s in speeds
            ),
            "20-40 km/h": sum(
                20 <= s < 40 for s in speeds
            ),
            "40-60 km/h": sum(
                40 <= s < 60 for s in speeds
            ),
            "60+ km/h": sum(
                s >= 60 for s in speeds
            )
        }

    def get_top_violations(self, limit=5):

        return sorted(
            self.violations,
            key=lambda item: item["speed"],
            reverse=True
        )[:limit]

    def get_vehicle_dataframe(self):

        return pd.DataFrame(
            self.vehicle_records
        )

    def get_violation_dataframe(self):

        return pd.DataFrame(
            self.violations
        )

    def export_csv(self):

        self.get_vehicle_dataframe().to_csv(
            "reports/traffic_report.csv",
            index=False
        )

        self.get_violation_dataframe().to_csv(
            "reports/violation_report.csv",
            index=False
        )

    def reset(self):

        self.vehicle_records.clear()
        self.violations.clear()
        self.speed_history.clear()
        self.recorded_ids.clear()
