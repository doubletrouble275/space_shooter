from collections import defaultdict


class EventBus:
    """Шина событий (паттерн Observer).

    Подписываются на тип события, а публикующий код не знает, кто его слушает.
    """

    def __init__(self):
        self._handlers = defaultdict(list)

    def subscribe(self, event_type, handler):
        handlers = self._handlers[event_type]
        if handler not in handlers:
            handlers.append(handler)

    def unsubscribe(self, event_type, handler):
        handlers = self._handlers.get(event_type)
        if handlers and handler in handlers:
            handlers.remove(handler)

    def publish(self, event):
        # идём по копии, чтобы обработчик мог отписаться прямо во время рассылки
        for handler in list(self._handlers.get(type(event), ())):
            handler(event)

    def count(self, event_type):
        return len(self._handlers.get(event_type, ()))

    def clear(self):
        self._handlers.clear()
