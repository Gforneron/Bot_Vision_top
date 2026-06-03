class EnemyTracker:
    def __init__(self, min_frames=3, max_misses=2):
        """
        min_frames: frames consecutivos necesarios para confirmar enemigo
        max_misses: frames permitidos sin verlo antes de resetear
        """
        self.min_frames = min_frames
        self.max_misses = max_misses

        self.seen_frames = 0
        self.missed_frames = 0
        self.last_result = None

    def update(self, detection):
        """
        detection: resultado de detect_enemy(frame)
        """

        if detection["detected"]:
            self.seen_frames += 1
            self.missed_frames = 0
            self.last_result = detection
        else:
            self.missed_frames += 1
            if self.missed_frames > self.max_misses:
                self.seen_frames = 0
                self.last_result = None

        confirmed = self.seen_frames >= self.min_frames

        return {
            "confirmed": confirmed,
            "visible": detection["detected"],
            "alive": detection["alive"] if detection["detected"] else False,
            "center": self.last_result["center"] if confirmed else None,
            "bbox": self.last_result["bbox"] if confirmed else None
        }