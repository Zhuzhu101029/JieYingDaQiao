"""Keyboard gait for the JYBridge character. Distances in cm, times in seconds."""
WALK = 160.0
RUN = 270.0
TAP_WINDOW = 0.28
OPPOSITE = {'W': 'S', 'S': 'W', 'A': 'D', 'D': 'A'}


class Gait:
    def __init__(self):
        self.reset()

    def reset(self):
        self.held = set()
        self.pending = self.running = None
        self.deadline = 0.0
        self.last = self.yaw = None
        self.cap = WALK
        self.turn = 0.0

    def update(self, keys, now, yaw, pressed=()):
        # Use edges, never OS key repeats. A short press can end within one frame.
        dt = now - self.last if self.last is not None else 0.0
        if dt > 0.4 or dt < 0:
            self.reset()
            self.held = set(keys)
            dt = 0.0
        edges = (set(keys) | set(pressed)) - self.held
        self.held = set(keys)
        if now > self.deadline:
            self.pending = None
        if self.running not in self.held:
            self.running = None
        if any(OPPOSITE[k] in keys for k in keys) or len(edges) > 1:
            self.running = self.pending = None
        elif edges and not self.running:
            k = next(iter(edges))
            if k == self.pending:
                self.running = k if k in keys else None
                self.pending = None
            else:
                self.pending, self.deadline = k, now + TAP_WINDOW

        # Shortest arc across the +/-180 seam. Ease off while turning sharply.
        if self.yaw is not None and dt > 0:
            rate = abs((yaw - self.yaw + 180) % 360 - 180) / dt
            self.turn += (min(360.0, rate) - self.turn) * min(1.0, dt / 0.065)
        self.last, self.yaw = now, yaw
        if self.running:
            straight = max(0.0, min(1.0, (185.0 - self.turn) / 100.0))
            self.cap = min(WALK + (RUN - WALK) * straight, self.cap + 420.0 * dt)
        else:
            self.cap = WALK
        return self.cap
