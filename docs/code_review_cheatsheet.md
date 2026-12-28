# Шпаргалка к код-ревью — Space Shooter

## Что показать в первую очередь

1. Запуск: `python main.py`.
2. Старт игры — `ENTER`; движение — `WASD` или стрелки; стрельба — `SPACE`.
3. Пауза — `P`; отмена последнего движения — `Z`; бонусы и разные типы врагов видны в игровом процессе.
4. Рекорд сохраняется в `highscore.json`.
5. Автотесты: `pytest -q`.

## Где искать реализацию

| Тема | Файл / класс |
|---|---|
| Fixed timestep / Game Loop | `core/game_loop.py` — `FixedStepLoop` |
| Состояния экранов | `core/states.py`, `presentation/scenes.py`, `entities/ai_states.py` |
| OOP / ABC / Protocol | `entities/base.py` — `GameObject`, `Drawable`, `Movable`, `Collidable` |
| Dataclasses / компоненты | `entities/components.py` — `Position`, `Velocity`, `Health`, `Collider` |
| Физика столкновений | `domain/physics.py`, `application/world.py` |
| ECS-lite | `domain/ecs.py` — `ComponentStore` |
| Strategy | `entities/strategies.py`, `entities/weapon.py` |
| Command + undo | `application/commands.py`, клавиша `Z` в `presentation/scenes.py` |
| Observer | `core/event_bus.py`, `domain/events.py` |
| Factory | `entities/factory.py` — `EnemyFactory`, `EnemySpec` |
| Singleton | `core/config.py`, `core/audio.py` |
| Async / threading | `infrastructure/async_assets.py`, `infrastructure/assets.py` |
| Тесты | `tests/` |

## Ответы на вероятные вопросы

**Почему fixed timestep?** Чтобы скорость объектов и результаты столкновений были стабильными при разных FPS. Долгий кадр ограничивается `max_frame`, а маленький epsilon устраняет погрешность float при сравнении времени.

**Зачем EventBus?** `World` не должен знать, кто обновит счёт, создаст частицы или проиграет звук. Он публикует событие, а независимые обработчики подписываются на него.

**Почему ECS-lite, а не полный ECS?** Учебная цель — продемонстрировать композицию и query компонентных данных, не переписывая компактный прототип в data-oriented движок. Поведение всё ещё находится в ООП-сущностях.

**Где FSM врага?** `entities/ai_states.py`: вооружённый враг переключается между `ApproachState` и `AttackState`; стратегия движения при этом остаётся отдельной.

**Как расширить фабрику?** Добавить `EnemySpec` с новой стратегией движения и опциональным оружием, зарегистрировать спецификацию. Код спавнера не нужно менять.

**Почему потоки используются только для чтения байтов?** Работа с файловой системой может быть вынесена в worker. Создание/конвертация Pygame Surface остаётся в главном потоке, чтобы не смешивать фоновые задачи с SDL-видеоподсистемой.

**Где SOLID?** SRP — раздельные классы ввода, отрисовки, физики и хранения; OCP — регистрации `EnemySpec`; ISP — узкие Protocol; DIP — `GameContext` и EventBus.

## Команды перед сдачей

```bash
python -m pip install -r requirements.txt
python -m compileall -q .
pytest -q
python main.py
```

## Честные границы прототипа

- Сохраняется только лучший счёт, а не весь прогресс забега.
- Полноценного сетевого режима нет.
- ECS registry облегчённый и работает совместно с классическими ООП-сущностями.
- Фоновая загрузка применяется к опциональным изображениям; игровая логика выполняется в основном потоке.
