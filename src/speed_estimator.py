
class SpeedEstimator:

    def __init__(
        self,
        distance_meters=10.0,
        line1_ratio=0.45,
        line2_ratio=0.70
    ):

        self.distance = float(distance_meters)

        self.line1_ratio = line1_ratio
        self.line2_ratio = line2_ratio

        self.vehicle_times = {}
        self.vehicle_speeds = {}

    def update(
        self,
        track_id,
        center_y,
        frame_height,
        timestamp
    ):

        line1 = frame_height * self.line1_ratio
        line2 = frame_height * self.line2_ratio

        state = self.vehicle_times.setdefault(
            track_id,
            {
                "line1_time": None,
                "line2_time": None,
                "speed": None
            }
        )

        if (
            state["line1_time"] is None
            and center_y >= line1
        ):

            state["line1_time"] = timestamp

        elif (
            state["line1_time"] is not None
            and state["line2_time"] is None
            and center_y >= line2
            and timestamp > state["line1_time"]
        ):

            state["line2_time"] = timestamp

            elapsed = (
                state["line2_time"]
                - state["line1_time"]
            )

            if elapsed > 0:

                speed = (
                    self.distance / elapsed
                ) * 3.6

                state["speed"] = round(speed, 1)

                self.vehicle_speeds[track_id] = (
                    state["speed"]
                )

        return state["speed"]

    def get_speed(self, track_id):

        state = self.vehicle_times.get(track_id, {})

        return state.get("speed")

    def reset(self):

        self.vehicle_times.clear()
        self.vehicle_speeds.clear()
