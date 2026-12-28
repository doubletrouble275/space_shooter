# Архитектура Space Shooter

## Общая схема слоёв

```mermaid
flowchart TB
    P[Presentation\npresentation/scenes · renderer · input · effects]
    A[Application\nWorld · Spawner · ScoreBoard · Drops · Commands]
    D[Domain\nentities · Components · ECS · Events · Physics]
    I[Infrastructure\ncore · Config · Storage · Audio · AsyncAssetLoader]
    P --> A
    A --> D
    A --> I
    P --> I
```

**Направление зависимостей:** слой представления принимает ввод и рисует результат; logic координирует игровой сценарий; logic содержит правила и данные; infrastructure предоставляет внешние ресурсы (файлы, SDL/Pygame audio, изображения). Важное правило: logic не зависит от presentation.

## Поток одного кадра

```mermaid
sequenceDiagram
    participant Loop as FixedStepLoop
    participant App as Game
    participant State as PlayState
    participant World as World
    participant Bus as EventBus
    participant Score as ScoreBoard
    Loop->>App: фиксированный шаг dt
    App->>State: update(dt)
    State->>World: update(dt)
    World->>World: update объектов и физика столкновений
    World->>Bus: EnemyKilled / PlayerHit / ...
    Bus-->>Score: обновить очки и убийства
    State->>State: обновить волны и эффекты
    App->>State: draw(surface)
```

## UML ключевых классов

Диаграмма в формате PlantUML находится в `architecture.puml`. В ней показаны семь ключевых классов: `Game`, `FixedStepLoop`, `StateMachine`, `PlayState`, `World`, `Player` и `EnemyFactory`. `EventBus` отдельно описан в разделе паттерна Observer.

```mermaid
classDiagram
    class Game {
      +run()
      +shutdown()
    }
    class FixedStepLoop {
      +advance(frame_time, update)
    }
    class StateMachine {
      +change(state)
      +push(state)
      +pop()
    }
    class PlayState {
      +update(dt)
      +draw(surface)
    }
    class World {
      +spawn(obj)
      +update(dt)
    }
    class Player {
      +steer(dx, dy)
      +take_damage(amount)
    }
    class EnemyFactory {
      +register(spec)
      +create(kind, x, y)
    }
    Game --> FixedStepLoop
    Game --> StateMachine
    StateMachine o-- PlayState
    PlayState --> World
    PlayState --> Player
    World --> Player
    EnemyFactory ..> World : creates enemies for
```

## FSM игровых экранов

```mermaid
stateDiagram-v2
    [*] --> Menu
    Menu --> Play: ENTER
    Play --> Pause: P / ESC
    Pause --> Play: P / ESC
    Pause --> Menu: Q
    Play --> GameOver: HP = 0
    GameOver --> Play: ENTER
    GameOver --> Menu: ESC
```

## Принятые решения

1. Игровой цикл отделён от логики конкретных сущностей; `update(dt)` вызывается фиксированными порциями времени.
2. Сущности остаются удобными ООП-объектами. `ComponentStore` добавляет возможность query по независимым компонентам без обязательного полного перехода на ECS.
3. События — неизменяемые dataclass-объекты; подписчики подключаются на время игровой сессии и отписываются при выходе из неё.
4. Асинхронный поток читает только файлы. Pygame Surface создаётся в основном потоке.
5. Команда движения хранит memento позиции; `CommandHistory` ограничен по размеру, чтобы история не росла бесконечно.

## Точки расширения

- Новый враг: создать `EnemySpec` с движением и, при необходимости, оружием, затем зарегистрировать его в `EnemyFactory`.
- Новое оружие: реализовать `FiringStrategy` и передать его объект в `Weapon`.
- Новый тип бонуса: добавить обработчик в `entities/powerup.py` и визуальный ключ спрайта.
- Новая реакция на событие: подписать отдельный обработчик на `EventBus`, не изменяя `World`.

## FSM тактического поведения врага

```mermaid
stateDiagram-v2
    [*] --> Approach
    Approach --> Attack: есть игрок и враг вошёл в firing zone
    Attack --> Approach: игрок недоступен или враг покинул firing zone
```

`EnemyAIState` отвечает за тактический режим (можно ли стрелять), а `MovementStrategy` независимо задаёт траекторию. Благодаря этому FSM не дублирует Strategy: состояние решает *когда атаковать*, стратегия — *как двигаться*.
