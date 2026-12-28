"""Pure geometry helpers for collision detection."""


class Physics:
    """Collision calculations separated from world orchestration."""

    @staticmethod
    def circles_overlap(a, b) -> bool:
        dx = a.position.x - b.position.x
        dy = a.position.y - b.position.y
        reach = a.radius + b.radius
        return dx * dx + dy * dy <= reach * reach
