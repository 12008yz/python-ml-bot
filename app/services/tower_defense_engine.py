from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Literal, Optional


GridCellType = Literal["empty", "path", "spawn", "base"]
GameStatus = Literal["in_progress", "won", "lost"]


@dataclass
class Position:
    x: int
    y: int


@dataclass
class Tower:
    id: str
    position: Position
    range: int = 2
    damage: int = 10


@dataclass
class Enemy:
    id: str
    path_index: int
    hp: int
    max_hp: int
    is_alive: bool = True


@dataclass
class GameState:
    session_id: str
    width: int
    height: int
    path: List[Position]
    spawn_index: int
    base_index: int
    towers: List[Tower] = field(default_factory=list)
    enemies: List[Enemy] = field(default_factory=list)
    current_wave: int = 1
    total_waves: int = 3
    base_hp: int = 20
    base_max_hp: int = 20
    gold: int = 0
    status: GameStatus = "in_progress"
    waves_completed: int = 0
    enemies_killed: int = 0
    towers_built: int = 0
    # Как в jyp-studio: враги выпускаются по одному с задержкой (campaign), а не все сразу
    reserved_enemies: int = 0

    def to_dict(self) -> Dict:
        def pos_to_dict(p: Position) -> Dict[str, int]:
            return {"x": p.x, "y": p.y}

        return {
            "sessionId": self.session_id,
            "width": self.width,
            "height": self.height,
            "path": [pos_to_dict(p) for p in self.path],
            "spawn": pos_to_dict(self.path[self.spawn_index]),
            "base": pos_to_dict(self.path[self.base_index]),
            "towers": [
                {
                    "id": t.id,
                    "position": pos_to_dict(t.position),
                    "range": t.range,
                    "damage": t.damage,
                }
                for t in self.towers
            ],
            "enemies": [
                {
                    "id": e.id,
                    "pathIndex": e.path_index,
                    "hp": e.hp,
                    "maxHp": e.max_hp,
                    "isAlive": e.is_alive,
                }
                for e in self.enemies
            ],
            "currentWave": self.current_wave,
            "totalWaves": self.total_waves,
            "baseHp": self.base_hp,
            "baseMaxHp": self.base_max_hp,
            "gold": self.gold,
            "status": self.status,
            "wavesCompleted": self.waves_completed,
            "enemiesKilled": self.enemies_killed,
            "towersBuilt": self.towers_built,
            "reservedEnemies": self.reserved_enemies,
        }


class TowerDefenseEngine:
    """
    Простейший движок Tower Defense:
    - Сетка 10x6.
    - Один путь слева направо по середине.
    - На каждом тике враги двигаются на одну клетку вперёд.
    - Башни наносят урон ближайшему врагу в радиусе (по Манхэттену).
    - Весь стейт хранится в памяти процесса.
    """

    def __init__(self) -> None:
        self._sessions: Dict[str, GameState] = {}

    # --- Вспомогательные методы ---

    @staticmethod
    def _build_default_path(width: int, height: int) -> List[Position]:
        y = height // 2
        return [Position(x=i, y=y) for i in range(width)]

    # --- Публичный API движка ---

    def create_session(self) -> GameState:
        session_id = str(uuid.uuid4())
        width, height = 10, 6
        path = self._build_default_path(width, height)

        state = GameState(
            session_id=session_id,
            width=width,
            height=height,
            path=path,
            spawn_index=0,
            base_index=len(path) - 1,
        )

        # Стартовая волна
        self._spawn_wave_enemies(state)

        self._sessions[session_id] = state
        return state

    def get_session(self, session_id: str) -> Optional[GameState]:
        return self._sessions.get(session_id)

    def place_tower(self, session_id: str, x: int, y: int) -> GameState:
        state = self._require_session(session_id)
        if state.status != "in_progress":
            return state

        # Нельзя ставить башни на путь
        for p in state.path:
            if p.x == x and p.y == y:
                return state

        tower = Tower(
            id=str(uuid.uuid4()),
            position=Position(x=x, y=y),
        )
        state.towers.append(tower)
        state.towers_built += 1
        return state

    def advance(self, session_id: str, ticks: int = 1) -> GameState:
        state = self._require_session(session_id)
        if state.status != "in_progress":
            return state

        ticks = max(1, min(ticks, 10))
        for _ in range(ticks):
            if state.status != "in_progress":
                break
            self._tick(state)

        return state

    # --- Внутренняя логика ---

    def _require_session(self, session_id: str) -> GameState:
        state = self._sessions.get(session_id)
        if not state:
            raise KeyError(f"Session {session_id} not found")
        return state

    def _spawn_wave_enemies(self, state: GameState) -> None:
        # Как в jyp-studio (campaign): не спавним всех сразу — выпускаем по одному в _tick
        count = 6 + (state.current_wave - 1) * 3
        state.reserved_enemies = count

    def _tick(self, state: GameState) -> None:
        # Сначала двигаем — потом спавним, чтобы новый враг оставался на левой клетке (0) до следующего тика
        # Башни атакуют
        for tower in state.towers:
            target = self._find_target_for_tower(state, tower)
            if target is not None and target.is_alive:
                target.hp -= tower.damage
                if target.hp <= 0 and target.is_alive:
                    target.is_alive = False
                    state.enemies_killed += 1
                    state.gold += 5

        # Враги двигаются
        for enemy in state.enemies:
            if not enemy.is_alive:
                continue
            enemy.path_index += 1
            if enemy.path_index >= state.base_index:
                enemy.is_alive = False
                state.base_hp -= 1

        # Убираем мёртвых врагов
        state.enemies = [e for e in state.enemies if e.is_alive]

        # Выпускаем по одному врага за тик — после движения, чтобы новый стоял на spawn (левая клетка)
        if state.reserved_enemies > 0:
            max_hp = 25 + (state.current_wave - 1) * 8
            state.enemies.append(
                Enemy(
                    id=str(uuid.uuid4()),
                    path_index=state.spawn_index,
                    hp=max_hp,
                    max_hp=max_hp,
                )
            )
            state.reserved_enemies -= 1

        # Проверяем конец игры / волны (волна закончена, когда на пути никого и резерв пуст)
        if state.base_hp <= 0:
            state.status = "lost"
            return

        if not state.enemies and state.reserved_enemies == 0:
            state.waves_completed += 1
            if state.current_wave >= state.total_waves:
                state.status = "won"
            else:
                state.current_wave += 1
                self._spawn_wave_enemies(state)

    @staticmethod
    def _manhattan(a: Position, b: Position) -> int:
        return abs(a.x - b.x) + abs(a.y - b.y)

    def _find_target_for_tower(self, state: GameState, tower: Tower) -> Optional[Enemy]:
        # Берём ближайшего по пути врага в радиусе
        in_range: List[Enemy] = []
        for enemy in state.enemies:
            if not enemy.is_alive:
                continue
            enemy_pos = state.path[min(max(enemy.path_index, 0), state.base_index)]
            if self._manhattan(tower.position, enemy_pos) <= tower.range:
                in_range.append(enemy)

        if not in_range:
            return None

        # Целимся в того, кто ближе к базе (с большим path_index)
        in_range.sort(key=lambda e: e.path_index, reverse=True)
        return in_range[0]


engine = TowerDefenseEngine()

