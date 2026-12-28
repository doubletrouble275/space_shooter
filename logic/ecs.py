"""A small ECS-style component registry used by the game world.

Game objects remain convenient Python objects, while their data components can
also be queried independently by entity id. This is intentionally a lightweight
ECS rather than a full entity-framework dependency.
"""
from collections import defaultdict
from typing import Any


class ComponentStore:
    """Stores components by type and entity id, with helpers for game objects."""

    COMPONENT_ATTRIBUTES = ("position", "velocity", "collider", "health")

    def __init__(self) -> None:
        self._next_id = 1
        self._components: dict[type, dict[int, Any]] = defaultdict(dict)
        self._object_ids: dict[int, int] = {}

    def create_entity(self, *components: object) -> int:
        entity_id = self._next_id
        self._next_id += 1
        for component in components:
            self.add(entity_id, component)
        return entity_id

    def attach(self, game_object: object) -> int:
        """Register the standard components exposed by a GameObject-like value."""
        identity = id(game_object)
        if identity in self._object_ids:
            return self._object_ids[identity]
        components = [
            getattr(game_object, name)
            for name in self.COMPONENT_ATTRIBUTES
            if getattr(game_object, name, None) is not None
        ]
        entity_id = self.create_entity(*components)
        self._object_ids[identity] = entity_id
        return entity_id

    def add(self, entity_id: int, component: object) -> None:
        if entity_id <= 0:
            raise ValueError("entity_id должен быть положительным")
        self._components[type(component)][entity_id] = component

    def get(self, entity_id: int, component_type: type) -> Any | None:
        return self._components.get(component_type, {}).get(entity_id)

    def query(self, *component_types: type) -> list[tuple[int, ...]]:
        """Return rows ``(entity_id, component_1, ...)`` matching all types."""
        if not component_types:
            return []
        stores = [self._components.get(kind, {}) for kind in component_types]
        common_ids = set(stores[0])
        for store in stores[1:]:
            common_ids.intersection_update(store)
        return [
            (entity_id, *(store[entity_id] for store in stores))
            for entity_id in sorted(common_ids)
        ]

    def entity_id(self, game_object: object) -> int | None:
        return self._object_ids.get(id(game_object))

    def detach(self, game_object: object) -> None:
        entity_id = self._object_ids.pop(id(game_object), None)
        if entity_id is not None:
            self.remove_entity(entity_id)

    def remove_entity(self, entity_id: int) -> None:
        for store in self._components.values():
            store.pop(entity_id, None)
        for identity, registered_id in list(self._object_ids.items()):
            if registered_id == entity_id:
                self._object_ids.pop(identity, None)

    def count(self, component_type: type) -> int:
        return len(self._components.get(component_type, {}))

    def clear(self) -> None:
        self._components.clear()
        self._object_ids.clear()
