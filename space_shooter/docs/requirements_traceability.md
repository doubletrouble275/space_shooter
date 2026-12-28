# Соответствие итогового проекта требованиям курса

| Требование / модуль | Реализация в проекте | Чем подтвердить на защите |
|---|---|---|
| ООП как основная парадигма | `entities/base.py`, `entities/ship.py`, `entities/player.py`, `entities/enemy.py` | Показать `GameObject`, наследование `Ship` и композицию компонентов. |
| Не менее 5 паттернов | State, Strategy, Command, Observer, Factory, Singleton, Game Loop, Update Method, Component, ECS-lite | Таблица паттернов в корневом `README.md`; примеры по путям в `code_review_cheatsheet.md`. |
| Модуль 1: UML 5–7 классов и структура | `docs/architecture.puml`, `docs/architecture.md`, пакеты проекта | UML содержит 7 классов; показать дерево пакетов. |
| Модуль 2: ABC, Protocol, dataclasses, mixin | `entities/base.py`, `entities/components.py`, `entities/logging.py`, `entities/enemy.py` | `GameObject`, `Drawable` / `Movable` / `Collidable`, `Position` / `Health`, `LoggingMixin`, `EnemySpec`. |
| Модуль 3: SOLID и разделение ответственности | `presentation/input.py`, `presentation/renderer.py`, `domain/physics.py`, `core/states.py`, `game/context.py` | Показать InputHandler, Renderer, Physics, GameState и внедрение зависимостей через контекст. |
| Модуль 4: Game Loop, Update Method, Component | `core/game_loop.py`, `entities/*`, `entities/components.py` | Fixed timestep и `update(dt)`; `F3` показывает FPS. Процедура замера описана отдельно. |
| Модуль 5: State, Strategy, Command + undo | `core/states.py`, `presentation/scenes.py`, `entities/ai_states.py`, `entities/strategies.py`, `application/commands.py` | Показать переходы экранов, FSM Approach/Attack, разные стратегии, `Z` для отмены перемещения. |
| Модуль 6: Observer, Factory, Singleton | `core/event_bus.py`, `domain/events.py`, `entities/factory.py`, `core/config.py`, `core/audio.py` | Показать публикацию событий, регистрацию `EnemySpec`, потокобезопасное создание Singleton. |
| Модуль 7: ECS, слои, async/threading | `domain/ecs.py`, `domain/`, `application/`, `infrastructure/`, `presentation/`, `infrastructure/async_assets.py` | Показать `ComponentStore.query()` и фоновое чтение PNG с декодированием в главном потоке. |
| Модуль 8: тесты, README, ADR, защита | `tests/`, `README.md`, `docs/adr/`, `docs/Space_Shooter_Защита.pptx`, `docs/defense_script.md` | `pytest -q`, затем презентация и демонстрация игры. |

## Что ещё нужно проверить на целевом компьютере

- Запустить Pygame-окно командой `python main.py` после установки зависимостей.
- Включить `F3` и записать фактический FPS в разных сценариях по `performance_check.md`.
- Проверить загрузку пользовательского PNG, если ассеты будут добавлены в `assets/images/`.

Сборочная среда не имела установленного Pygame, поэтому автоматические тесты игровой логики прошли, а ручной тест SDL-окна здесь не выполнялся. Это ограничение явно отмечено в `test_report.md`.
