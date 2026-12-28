class FixedStepLoop:
    """Игровой цикл с фиксированным шагом логики.

    Реальное время копится в accumulator, а логика считается строго
    шагами по step секунд. max_frame обрезает слишком долгий кадр
    (например, после перетаскивания окна), чтобы не было "спирали смерти":
    когда на догоняющие шаги уходит больше времени, чем они покрывают.
    """

    def __init__(self, step=1 / 60, max_frame=0.25):
        if step <= 0:
            raise ValueError("step должен быть положительным")
        if max_frame <= 0:
            raise ValueError("max_frame должен быть положительным")
        self.step = step
        self.max_frame = max_frame
        self._accumulator = 0.0

    @property
    def alpha(self):
        """Какую долю шага мы "недожили" (пригодится для интерполяции)."""
        return self._accumulator / self.step

    def advance(self, frame_time, update):
        """Делает столько шагов update(step), сколько набралось времени. Возвращает их число."""
        if frame_time < 0:
            raise ValueError("frame_time не может быть отрицательным")
        self._accumulator += min(frame_time, self.max_frame)
        steps = 0
        # Tiny epsilon compensates for binary floating-point representation
        # (for example, 0.1 + 0.1 + 0.1 may be 0.30000000000000004).
        epsilon = self.step * 1e-10
        while self._accumulator + epsilon >= self.step:
            update(self.step)
            self._accumulator = max(0.0, self._accumulator - self.step)
            steps += 1
        return steps
