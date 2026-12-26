"""
Minecraft — Rich Python 3D Survival & Crafting Edition
=====================================================
Полностью автономный 3D-клон Minecraft на Python (Ursina + Pillow).
Внешние текстуры и файлы НЕ нужны — все 16×16 пиксель-арт текстуры
генерируются процедурно прямо при запуске!

Установка:
    pip install ursina

Запуск:
    python minecraft.py

Управление:
    WASD            — ходьба
    Пробел          — прыжок (вверх в режиме полёта)
    Shift           — спринт
    ЛКМ             — ломать блок / атаковать моба
    ПКМ             — ставить блок / поджечь TNT / съесть еду
    Колёсико / 1–9  — выбор слота хотбара
    E               — инвентарь и крафт
    G               — переключить Выживание / Творчество
    F               — полёт (в Творчестве)
    T               — перемотать время (День / Закат / Ночь)
    F3              — отладочная информация (координаты, биом, мобы)
    ESC             — освободить / захватить мышь (Q — выход)
"""

import math
import random
from ursina import time as utime
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw
from ursina import (
    AmbientLight,
    Button,
    Color,
    DirectionalLight,
    Entity,
    Text,
    Texture,
    Vec2,
    Vec3,
    application,
    camera,
    color,
    destroy,
    held_keys,
    invoke,
    mouse,
    raycast,
    scene,
    window,
    Ursina,
)
from ursina.prefabs.first_person_controller import FirstPersonController


# =====================================================================
# 1. КОНФИГУРАЦИЯ МИРА И ПРЕДМЕТОВ
# =====================================================================
WORLD_SIZE = 32         # Размер мира (WORLD_SIZE × WORLD_SIZE)
WATER_LEVEL = 4         # Уровень воды
MAX_HEIGHT = 18         # Максимальная высота рельефа
NIGHT_MOB_LIMIT = 5     # Макс. количество враждебных мобов
DAY_MOB_LIMIT = 4       # Макс. количество мирных мобов
DAY_LENGTH_SEC = 180.0  # Длительность полных суток (сек)

# Типы предметов / блоков
BLOCKS = {
    "grass":       {"name": "Трава",          "solid": True,  "hardness": 0.45, "drop": "dirt",      "color": (94, 163, 55)},
    "dirt":        {"name": "Земля",          "solid": True,  "hardness": 0.40, "drop": "dirt",      "color": (134, 96, 67)},
    "stone":       {"name": "Камень",         "solid": True,  "hardness": 1.00, "drop": "cobble",    "color": (128, 128, 128)},
    "cobble":      {"name": "Булыжник",       "solid": True,  "hardness": 1.10, "drop": "cobble",    "color": (118, 118, 118)},
    "sand":        {"name": "Песок",          "solid": True,  "hardness": 0.35, "drop": "sand",      "color": (220, 209, 152)},
    "snow":        {"name": "Снег",           "solid": True,  "hardness": 0.35, "drop": "snow",      "color": (240, 246, 255)},
    "oak_log":     {"name": "Дубовое бревно", "solid": True,  "hardness": 0.75, "drop": "oak_log",   "color": (106, 78, 46)},
    "birch_log":   {"name": "Берёза",         "solid": True,  "hardness": 0.75, "drop": "oak_log",   "color": (220, 216, 206)},
    "planks":      {"name": "Доски",          "solid": True,  "hardness": 0.65, "drop": "planks",    "color": (168, 132, 76)},
    "leaves":      {"name": "Листва",         "solid": True,  "hardness": 0.20, "drop": "apple",     "color": (66, 138, 40)},
    "coal_ore":    {"name": "Угольная руда",  "solid": True,  "hardness": 1.25, "drop": "coal",      "color": (72, 72, 72)},
    "iron_ore":    {"name": "Железная руда",  "solid": True,  "hardness": 1.45, "drop": "iron",      "color": (165, 145, 128)},
    "gold_ore":    {"name": "Золотая руда",   "solid": True,  "hardness": 1.55, "drop": "gold",      "color": (215, 185, 65)},
    "diamond_ore": {"name": "Алмазная руда",  "solid": True,  "hardness": 1.85, "drop": "diamond",   "color": (72, 208, 208)},
    "glass":       {"name": "Стекло",         "solid": True,  "hardness": 0.25, "drop": "glass",     "color": (200, 236, 255)},
    "bricks":      {"name": "Кирпичи",        "solid": True,  "hardness": 1.20, "drop": "bricks",    "color": (158, 72, 58)},
    "tnt":         {"name": "Динамит (TNT)",  "solid": True,  "hardness": 0.30, "drop": "tnt",       "color": (212, 56, 38)},
    "glowstone":   {"name": "Светокамень",    "solid": True,  "hardness": 0.35, "drop": "glowstone", "color": (235, 205, 92)},
    "water":       {"name": "Вода",           "solid": False, "hardness": 99.0, "drop": None,        "color": (42, 108, 218)},
    "bedrock":     {"name": "Бедрок",         "solid": True,  "hardness": 999., "drop": None,        "color": (46, 46, 46)},
}

# Не-блочные предметы (инструменты, ресурсы, еда)
ITEMS = {
    "stick":           {"name": "Палки",              "type": "mat",  "color": (138, 102, 58)},
    "coal":            {"name": "Уголь",              "type": "mat",  "color": (38, 38, 38)},
    "iron":            {"name": "Железный слиток",    "type": "mat",  "color": (210, 210, 216)},
    "gold":            {"name": "Золотой слиток",     "type": "mat",  "color": (245, 205, 65)},
    "diamond":         {"name": "Алмаз",              "type": "mat",  "color": (72, 238, 238)},
    "apple":           {"name": "Яблоко",             "type": "food", "hunger": 5, "heal": 3, "color": (220, 42, 42)},
    "meat":            {"name": "Мясо (стейк)",       "type": "food", "hunger": 8, "heal": 6, "color": (175, 78, 56)},
    "wood_pickaxe":    {"name": "Деревянная кирка",   "type": "tool", "mine_mult": 1.8, "damage": 3,  "color": (168, 132, 76)},
    "stone_pickaxe":   {"name": "Каменная кирка",     "type": "tool", "mine_mult": 2.8, "damage": 4,  "color": (150, 150, 150)},
    "iron_pickaxe":    {"name": "Железная кирка",     "type": "tool", "mine_mult": 4.2, "damage": 5,  "color": (215, 220, 230)},
    "diamond_sword":   {"name": "Алмазный меч",       "type": "tool", "mine_mult": 2.2, "damage": 12, "color": (72, 238, 238)},
}

# Рецепты крафта: (выход, кол-во, словарь ингредиентов, описание)
RECIPES: List[Tuple[str, int, Dict[str, int], str]] = [
    ("planks",        4, {"oak_log": 1},                "1 бревно -> 4 доски"),
    ("stick",         4, {"planks": 2},                 "2 доски -> 4 палки"),
    ("wood_pickaxe",  1, {"planks": 3, "stick": 2},     "3 доски + 2 палки"),
    ("stone_pickaxe", 1, {"cobble": 3, "stick": 2},     "3 булыжн. + 2 палки"),
    ("iron_pickaxe",  1, {"iron": 3, "stick": 2},       "3 железа + 2 палки"),
    ("diamond_sword", 1, {"diamond": 2, "stick": 1},    "2 алмаза + 1 палка"),
    ("tnt",           1, {"sand": 2, "coal": 2},        "2 песка + 2 угля"),
    ("glass",         2, {"sand": 2, "coal": 1},        "2 песка + 1 уголь"),
    ("bricks",        4, {"cobble": 2, "dirt": 2},      "2 булыжн. + 2 земли"),
    ("glowstone",     2, {"gold": 1, "glass": 1},       "1 золото + 1 стекло"),
]


def item_name(key: str) -> str:
    if key in BLOCKS:
        return BLOCKS[key]["name"]
    if key in ITEMS:
        return ITEMS[key]["name"]
    return key


def item_rgb(key: str) -> Tuple[int, int, int]:
    if key in BLOCKS:
        return BLOCKS[key]["color"]
    if key in ITEMS:
        return ITEMS[key]["color"]
    return (200, 200, 200)


# =====================================================================
# 2. ГЕНЕРАТОР ПРОЦЕДУРНЫХ 16×16 ПИКСЕЛЬ-АРТ ТЕКСТУР
# =====================================================================
def _clamp(v: float) -> int:
    return max(0, min(255, int(v)))


def _make_noise_img(rgb: Tuple[int, int, int], spread: int = 24, seed: int = 1) -> Image.Image:
    rng = random.Random(seed)
    img = Image.new("RGBA", (16, 16))
    px = img.load()
    r0, g0, b0 = rgb
    for y in range(16):
        for x in range(16):
            d = rng.randint(-spread, spread)
            px[x, y] = (_clamp(r0 + d), _clamp(g0 + d), _clamp(b0 + d), 255)
    return img


def generate_textures() -> Dict[str, Texture]:
    tex: Dict[str, Texture] = {}

    for idx, (bid, info) in enumerate(BLOCKS.items()):
        seed = 100 + idx * 31
        rng = random.Random(seed)
        img = _make_noise_img(info["color"], spread=20, seed=seed)
        draw = ImageDraw.Draw(img)

        if bid == "grass":
            # Сверху зелень, ниже край травы поверх земли
            for y in range(16):
                for x in range(16):
                    if y < 6 + rng.randint(0, 2):
                        d = rng.randint(-18, 20)
                        img.putpixel((x, y), (_clamp(92 + d), _clamp(168 + d), _clamp(54 + d), 255))
                    else:
                        d = rng.randint(-16, 16)
                        img.putpixel((x, y), (_clamp(134 + d), _clamp(96 + d), _clamp(67 + d), 255))
        elif bid == "planks":
            for row in range(0, 16, 4):
                draw.line([(0, row + 3), (15, row + 3)], fill=(115, 84, 44, 255))
                seam_x = (row * 2 + 5) % 16
                draw.line([(seam_x, row), (seam_x, row + 3)], fill=(115, 84, 44, 255))
        elif bid == "cobble":
            draw.rectangle([0, 0, 15, 15], outline=(72, 72, 72, 255))
            for rect in [(1, 1, 7, 5), (8, 1, 14, 5), (1, 6, 5, 10), (6, 6, 11, 10), (1, 11, 8, 14), (9, 11, 14, 14)]:
                c = rng.randint(112, 146)
                draw.rectangle(rect, fill=(c, c, c, 255), outline=(72, 72, 72, 255))
        elif bid == "oak_log":
            for x in range(0, 16, 3):
                draw.line([(x, 0), (x, 15)], fill=(76, 54, 30, 255))
        elif bid == "birch_log":
            for kx, ky, kw in [(2, 3, 4), (9, 6, 3), (4, 10, 5), (11, 13, 3)]:
                draw.line([(kx, ky), (kx + kw, ky)], fill=(58, 54, 50, 255))
        elif bid in ("coal_ore", "iron_ore", "gold_ore", "diamond_ore"):
            img = _make_noise_img((128, 128, 128), spread=18, seed=seed)
            ore_col = {
                "coal_ore": (30, 30, 30, 255),
                "iron_ore": (212, 178, 148, 255),
                "gold_ore": (245, 212, 52, 255),
                "diamond_ore": (56, 232, 232, 255),
            }[bid]
            for ox, oy in [(2, 3), (9, 2), (5, 8), (12, 7), (3, 12), (10, 12)]:
                img.putpixel((ox, oy), ore_col)
                img.putpixel((ox + 1, oy), ore_col)
        elif bid == "tnt":
            draw.rectangle([0, 5, 15, 10], fill=(238, 238, 238, 255))
            # Пиксельные буквы TNT
            for bx, by in [(2, 6), (3, 6), (4, 6), (3, 7), (3, 8), (3, 9),
                           (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (8, 8), (9, 6), (9, 7), (9, 8), (9, 9),
                           (11, 6), (12, 6), (13, 6), (12, 7), (12, 8), (12, 9)]:
                img.putpixel((bx, by), (25, 25, 25, 255))
        elif bid == "bricks":
            draw.rectangle([0, 0, 15, 15], fill=(185, 180, 172, 255))
            for r in range(4):
                y0 = r * 4
                off = (r % 2) * 4
                for x in range(16):
                    if (x + off) % 8 == 7:
                        continue
                    for yy in range(y0, y0 + 3):
                        d = rng.randint(-14, 14)
                        img.putpixel((x, yy), (_clamp(158 + d), _clamp(72 + d), _clamp(58 + d), 255))
        elif bid == "glass":
            img = Image.new("RGBA", (16, 16), (195, 235, 255, 85))
            draw = ImageDraw.Draw(img)
            draw.rectangle([0, 0, 15, 15], outline=(255, 255, 255, 240))
            draw.line([(3, 3), (5, 3)], fill=(255, 255, 255, 255))
            draw.line([(10, 12), (12, 12)], fill=(255, 255, 255, 255))
        elif bid == "leaves":
            for y in range(16):
                for x in range(16):
                    if rng.random() < 0.22:
                        img.putpixel((x, y), (0, 0, 0, 0))
        elif bid == "water":
            img = _make_noise_img((38, 108, 224), spread=18, seed=seed)
            img.putalpha(175)

        t = Texture(img)
        t.filtering = None  # Чёткие пиксели без размытия!
        tex[bid] = t

    return tex


# =====================================================================
# 3. ШУМ ДЛЯ ГЕНЕРАЦИИ РЕЛЬЕФА И БИОМОВ
# =====================================================================
def hash2(x: int, z: int, seed: int) -> float:
    n = x * 374761393 + z * 668265263 + seed * 1442695041
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFFFFFF) / 4294967295.0


def smooth_noise(x: float, z: float, seed: int) -> float:
    ix, iz = math.floor(x), math.floor(z)
    fx, fz = x - ix, z - iz
    fx = fx * fx * (3 - 2 * fx)
    fz = fz * fz * (3 - 2 * fz)
    a = hash2(ix, iz, seed)
    b = hash2(ix + 1, iz, seed)
    c = hash2(ix, iz + 1, seed)
    d = hash2(ix + 1, iz + 1, seed)
    return a + (b - a) * fx + (c - a) * fz + (a - b - c + d) * fx * fz


def fbm(x: float, z: float, seed: int, octaves: int = 3) -> float:
    val, amp, freq, norm = 0.0, 0.5, 1.0, 0.0
    for i in range(octaves):
        val += smooth_noise(x * freq, z * freq, seed + i * 71) * amp
        norm += amp
        amp *= 0.5
        freq *= 2.0
    return val / norm


# =====================================================================
# 4. СУЩНОСТИ ИГРЫ: ВОКСЕЛИ, МОБЫ, TNT, ЧАСТИЦЫ
# =====================================================================
class Voxel(Button):
    def __init__(self, pos: Tuple[int, int, int], block_id: str, textures: Dict[str, Texture]):
        info = BLOCKS[block_id]
        super().__init__(
            parent=scene,
            position=Vec3(*pos),
            model="cube",
            origin_y=0.5,
            texture=textures[block_id],
            color=color.white,
            highlight_color=color.rgb(235, 235, 235),
            collider="box" if info["solid"] else None,
        )
        self.block_id = block_id
        self.grid_pos = pos
        if block_id in ("glass", "water"):
            self.alpha = 0.78 if block_id == "glass" else 0.65
        if block_id == "glowstone":
            self.unlit = True


class Mob(Entity):
    """Простой пиксельный моб: 'pig' (мирный, даёт мясо) или 'zombie' (агрессивный ночью)."""
    def __init__(self, kind: str, pos: Vec3):
        super().__init__(parent=scene, position=pos)
        self.kind = kind
        self.hp = 10 if kind == "pig" else 16
        self.max_hp = self.hp
        self.dir = Vec3(random.uniform(-1, 1), 0, random.uniform(-1, 1)).normalized()
        self.turn_timer = random.uniform(1.5, 4.0)
        self.attack_cd = 0.0
        self.flash_timer = 0.0

        if kind == "pig":
            self.body = Entity(parent=self, model="cube", scale=(0.7, 0.55, 1.0), y=0.55, color=color.rgb(235, 165, 175), collider="box")
            self.head = Entity(parent=self, model="cube", scale=(0.5, 0.45, 0.5), position=(0, 0.72, 0.6), color=color.rgb(245, 178, 188))
            Entity(parent=self.head, model="cube", scale=(0.45, 0.25, 0.2), position=(0, -0.1, 0.52), color=color.rgb(215, 125, 138))
            for lx in (-0.22, 0.22):
                for lz in (-0.32, 0.32):
                    Entity(parent=self, model="cube", scale=(0.18, 0.3, 0.18), position=(lx, 0.15, lz), color=color.rgb(220, 148, 158))
        else:  # zombie
            self.body = Entity(parent=self, model="cube", scale=(0.55, 0.85, 0.32), y=1.12, color=color.rgb(42, 118, 132), collider="box")
            self.head = Entity(parent=self, model="cube", scale=(0.48, 0.48, 0.48), position=(0, 1.78, 0), color=color.rgb(92, 146, 68))
            Entity(parent=self.head, model="cube", scale=(0.15, 0.09, 0.06), position=(-0.22, 0.05, 0.51), color=color.black)
            Entity(parent=self.head, model="cube", scale=(0.15, 0.09, 0.06), position=(0.22, 0.05, 0.51), color=color.black)
            for ax in (-0.42, 0.42):
                Entity(parent=self, model="cube", scale=(0.2, 0.2, 0.62), position=(ax, 1.32, 0.28), color=color.rgb(92, 146, 68))
            for lx in (-0.15, 0.15):
                Entity(parent=self, model="cube", scale=(0.22, 0.72, 0.22), position=(lx, 0.36, 0), color=color.rgb(52, 68, 118))

        self.body.mob_ref = self

    def take_damage(self, dmg: int, knock_dir: Vec3):
        self.hp -= dmg
        self.flash_timer = 0.18
        self.body.color = color.red
        self.head.color = color.red
        self.position += Vec3(knock_dir.x * 0.7, 0.15, knock_dir.z * 0.7)

    def reset_color(self):
        if self.kind == "pig":
            self.body.color = color.rgb(235, 165, 175)
            self.head.color = color.rgb(245, 178, 188)
        else:
            self.body.color = color.rgb(42, 118, 132)
            self.head.color = color.rgb(92, 146, 68)


@dataclass
class PrimedTNT:
    entity: Entity
    pos: Tuple[int, int, int]
    fuse: float = 2.6


# =====================================================================
# 5. ОСНОВНОЙ КЛАСС ИГРЫ
# =====================================================================
class MinecraftGame:
    def __init__(self):
        self.app = Ursina(title="Minecraft — Python Survival Edition", borderless=False)
        window.fps_counter.enabled = False
        window.exit_button.visible = False

        self.textures = generate_textures()
        self.seed = random.randint(1, 99999)
        self.world: Dict[Tuple[int, int, int], Voxel] = {}
        self.mobs: List[Mob] = []
        self.tnts: List[PrimedTNT] = []

        # Режим и состояние игрока
        self.creative = False
        self.flying = False
        self.health = 20
        self.hunger = 20.0
        self.day_time = 0.20  # 0..1 (0.25 = полдень, 0.75 = полночь)
        self.fall_start_y: Optional[float] = None
        self.inventory_open = False
        self.show_f3 = False

        # Добыча (удержание ЛКМ)
        self.mine_target: Optional[Voxel] = None
        self.mine_progress = 0.0
        self.swing_timer = 0.0

        # Инвентарь и хотбар
        self.inv: Dict[str, int] = defaultdict(int)
        self.inv["oak_log"] = 4
        self.inv["planks"] = 12
        self.inv["cobble"] = 12
        self.inv["glass"] = 6
        self.inv["tnt"] = 3
        self.inv["apple"] = 3
        self.inv["wood_pickaxe"] = 1
        self.inv["dirt"] = 16
        self.inv["bricks"] = 8

        self.hotbar: List[str] = [
            "wood_pickaxe", "cobble", "planks", "dirt", "glass",
            "bricks", "tnt", "apple", "oak_log",
        ]
        self.selected_slot = 0

        # Свет и небо
        self.ambient = AmbientLight(color=color.rgba(255, 255, 255, 165))
        self.sun = DirectionalLight(shadows=False, y=20, x=15, z=10, color=color.rgb(255, 245, 220))

        # Игрок
        self.player = FirstPersonController(speed=5.5, jump_height=1.25, gravity=0.95)
        self.player.cursor.color = color.white
        self.player.cursor.scale = 0.012
        self.player.position = Vec3(WORLD_SIZE // 2, 16, WORLD_SIZE // 2)

        # Рука с предметом
        self.hand = Entity(
            parent=camera.ui,
            model="cube",
            scale=(0.14, 0.14, 0.14),
            position=(0.68, -0.58),
            rotation=(20, -35, 10),
            color=color.rgb(168, 132, 76),
        )

        # Генерация мира
        self.generate_world()
        self.spawn_initial_mobs()
        self.setup_ui()
        self.update_hand_visual()

        # Привязка глобальных коллбэков Ursina
        import __main__
        __main__.update = self.update
        __main__.input = self.handle_input

        self.toast("Добро пожаловать! [E] Крафт и инвентарь · [G] Режим · [T] Время", 4.5)
        self.app.run()

    # -----------------------------------------------------------------
    # МИР И БИОМЫ
    # -----------------------------------------------------------------
    def surface_height(self, x: int, z: int) -> int:
        n = fbm(x * 0.085, z * 0.085, self.seed, 3)
        return max(2, min(MAX_HEIGHT, int(2 + n * 10)))

    def biome_at(self, x: int, z: int) -> str:
        t = fbm(x * 0.055, z * 0.055, self.seed + 505, 2)
        h = self.surface_height(x, z)
        if h >= 10:
            return "Горы / Снег"
        if t > 0.60:
            return "Пустыня"
        if t < 0.36:
            return "Берёзовый лес"
        return "Равнина"

    def add_block(self, x: int, y: int, z: int, block_id: str):
        pos = (x, y, z)
        if pos in self.world:
            return
        self.world[pos] = Voxel(pos, block_id, self.textures)

    def remove_block(self, x: int, y: int, z: int):
        pos = (x, y, z)
        v = self.world.pop(pos, None)
        if v:
            destroy(v)

    def generate_world(self):
        rng = random.Random(self.seed)
        heights = {}
        for x in range(WORLD_SIZE):
            for z in range(WORLD_SIZE):
                h = self.surface_height(x, z)
                heights[(x, z)] = h
                biome = self.biome_at(x, z)

                # Бедрок внизу
                self.add_block(x, 0, z, "bedrock")

                # Заполняем видимый слой (верхние 3 блока + дно под водой) для отличного FPS
                for y in range(max(1, h - 2), h + 1):
                    if y == h:
                        if h <= WATER_LEVEL:
                            bid = "sand"
                        elif biome == "Горы / Снег":
                            bid = "snow"
                        elif biome == "Пустыня":
                            bid = "sand"
                        else:
                            bid = "grass"
                    elif y == h - 1:
                        bid = "sand" if (biome == "Пустыня" or h <= WATER_LEVEL) else "dirt"
                    else:
                        r = rng.random()
                        if r < 0.07:
                            bid = "diamond_ore"
                        elif r < 0.14:
                            bid = "gold_ore"
                        elif r < 0.24:
                            bid = "iron_ore"
                        elif r < 0.36:
                            bid = "coal_ore"
                        else:
                            bid = "stone"
                    self.add_block(x, y, z, bid)

                # Вода в низинах
                if h < WATER_LEVEL:
                    for wy in range(h + 1, WATER_LEVEL + 1):
                        self.add_block(x, wy, z, "water")

        # Деревья (дуб и берёза)
        for x in range(2, WORLD_SIZE - 2, 3):
            for z in range(2, WORLD_SIZE - 2, 3):
                h = heights[(x, z)]
                biome = self.biome_at(x, z)
                if h <= WATER_LEVEL or biome in ("Пустыня", "Горы / Снег"):
                    continue
                if rng.random() > 0.32:
                    continue
                trunk = "birch_log" if biome == "Берёзовый лес" else "oak_log"
                th = rng.randint(3, 4)
                for ty in range(1, th + 1):
                    self.add_block(x, h + ty, z, trunk)
                for lx in range(-1, 2):
                    for lz in range(-1, 2):
                        for ly in (th, th + 1):
                            if abs(lx) == 1 and abs(lz) == 1 and ly == th + 1:
                                continue
                            self.add_block(x + lx, h + ly, z + lz, "leaves")

        # Безопасная точка спавна игрока
        cx, cz = WORLD_SIZE // 2, WORLD_SIZE // 2
        spawn_y = max(heights[(cx, cz)] + 2, WATER_LEVEL + 2)
        self.player.position = Vec3(cx, spawn_y, cz)

    # -----------------------------------------------------------------
    # МОБЫ
    # -----------------------------------------------------------------
    def spawn_initial_mobs(self):
        for _ in range(DAY_MOB_LIMIT):
            self.spawn_mob("pig")

    def spawn_mob(self, kind: str):
        for _ in range(12):
            x = random.randint(3, WORLD_SIZE - 4)
            z = random.randint(3, WORLD_SIZE - 4)
            h = self.surface_height(x, z)
            if h <= WATER_LEVEL:
                continue
            pos = Vec3(x, h + 1.0, z)
            if (pos - self.player.position).length() < 6 and kind == "zombie":
                continue
            mob = Mob(kind, pos)
            self.mobs.append(mob)
            return

    def update_mobs(self, dt: float):
        is_night = math.sin(self.day_time * math.pi * 2) < -0.05
        zombies = sum(1 for m in self.mobs if m.kind == "zombie")
        pigs = sum(1 for m in self.mobs if m.kind == "pig")

        if is_night and zombies < NIGHT_MOB_LIMIT and random.random() < dt * 0.25:
            self.spawn_mob("zombie")
        if not is_night and pigs < DAY_MOB_LIMIT and random.random() < dt * 0.12:
            self.spawn_mob("pig")

        for mob in self.mobs[:]:
            if mob.flash_timer > 0:
                mob.flash_timer -= dt
                if mob.flash_timer <= 0:
                    mob.reset_color()

            if mob.hp <= 0:
                self.spawn_particles(mob.position + Vec3(0, 0.8, 0), (220, 50, 50), 10)
                if mob.kind == "pig":
                    self.inv["meat"] += 1
                    self.toast("+1 Мясо! Нажмите ПКМ с едой, чтобы поесть.")
                else:
                    reward = random.choice(["coal", "iron", "gold"])
                    self.inv[reward] += 1
                    self.toast(f"Побеждён зомби! +1 {item_name(reward)}")
                destroy(mob)
                self.mobs.remove(mob)
                continue

            to_player = self.player.position - mob.position
            dist = Vec3(to_player.x, 0, to_player.z).length()

            if mob.kind == "zombie" and dist < 14 and not self.creative:
                mob.dir = Vec3(to_player.x, 0, to_player.z).normalized()
                spd = 2.6
                mob.attack_cd -= dt
                if dist < 1.55 and mob.attack_cd <= 0:
                    mob.attack_cd = 1.15
                    self.damage_player(3, "Удар зомби!")
            else:
                mob.turn_timer -= dt
                if mob.turn_timer <= 0:
                    mob.dir = Vec3(random.uniform(-1, 1), 0, random.uniform(-1, 1)).normalized()
                    mob.turn_timer = random.uniform(2.0, 5.0)
                spd = 1.1

            nx = max(1.5, min(WORLD_SIZE - 2.5, mob.x + mob.dir.x * spd * dt))
            nz = max(1.5, min(WORLD_SIZE - 2.5, mob.z + mob.dir.z * spd * dt))
            ground_h = self.surface_height(int(round(nx)), int(round(nz)))
            mob.position = Vec3(nx, max(ground_h + 1.0, WATER_LEVEL + 0.6), nz)
            if mob.dir.length() > 0.01:
                mob.rotation_y = math.degrees(math.atan2(mob.dir.x, mob.dir.z))

    # -----------------------------------------------------------------
    # ВЗРЫВЫ TNT И ЧАСТИЦЫ
    # -----------------------------------------------------------------
    def spawn_particles(self, pos: Vec3, rgb: Tuple[int, int, int], count: int = 7):
        col = color.rgb(*rgb)
        for _ in range(count):
            p = Entity(
                parent=scene,
                model="cube",
                scale=random.uniform(0.08, 0.16),
                position=pos + Vec3(random.uniform(-0.3, 0.3), random.uniform(-0.2, 0.3), random.uniform(-0.3, 0.3)),
                color=col,
            )
            vel = Vec3(random.uniform(-2.5, 2.5), random.uniform(1.5, 3.8), random.uniform(-2.5, 2.5))
            p.animate_position(p.position + vel * 0.45, duration=0.45)
            p.animate_scale(0, duration=0.48)
            destroy(p, delay=0.5)

    def ignite_tnt(self, voxel: Voxel):
        pos = voxel.grid_pos
        self.tnts.append(PrimedTNT(entity=voxel, pos=pos, fuse=2.4))
        self.toast("TNT подожжён! Отойди!", 2.0)

    def update_tnts(self, dt: float):
        for t in self.tnts[:]:
            t.fuse -= dt
            # Мигание белым / красным перед взрывом
            t.entity.color = color.white if int(t.fuse * 10) % 2 == 0 else color.red
            if t.fuse <= 0:
                cx, cy, cz = t.pos
                self.world.pop(t.pos, None)
                destroy(t.entity)
                self.tnts.remove(t)
                self.explode_at(cx, cy, cz, radius=2.6)

    def explode_at(self, cx: int, cy: int, cz: int, radius: float = 2.6):
        self.spawn_particles(Vec3(cx, cy, cz), (255, 160, 40), 22)
        self.spawn_particles(Vec3(cx, cy, cz), (235, 235, 235), 14)
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                for dz in range(-3, 4):
                    if dx * dx + dy * dy + dz * dz <= radius * radius:
                        p = (cx + dx, cy + dy, cz + dz)
                        v = self.world.get(p)
                        if v and v.block_id != "bedrock":
                            if v.block_id == "tnt":
                                self.tnts.append(PrimedTNT(entity=v, pos=p, fuse=0.45))
                            else:
                                self.remove_block(*p)
        # Урон игроку и мобам рядом
        dist_p = (self.player.position - Vec3(cx, cy, cz)).length()
        if dist_p < radius + 1.5 and not self.creative:
            self.damage_player(int((radius + 1.5 - dist_p) * 3.5), "Взрыв TNT!")
        for mob in self.mobs:
            dm = (mob.position - Vec3(cx, cy, cz)).length()
            if dm < radius + 2.0:
                mob.take_damage(16, (mob.position - Vec3(cx, cy, cz)).normalized())

    # -----------------------------------------------------------------
    # ИНТЕРФЕЙС (HUD, КРАФТ, F3)
    # -----------------------------------------------------------------
    def setup_ui(self):
        self.stats_text = Text(
            text="",
            position=(-0.86, 0.46),
            scale=1.1,
            color=color.white,
            background=True,
        )
        self.toast_text = Text(
            text="",
            position=(0, -0.28),
            origin=(0, 0),
            scale=1.05,
            color=color.yellow,
        )
        self.toast_timer = 0.0

        self.f3_text = Text(
            text="",
            position=(-0.86, 0.36),
            scale=0.82,
            color=color.white,
            background=True,
            enabled=False,
        )

        self.hotbar_btns: List[Button] = []
        self.hotbar_labels: List[Text] = []
        start_x = -0.36
        for i in range(9):
            b = Button(
                parent=camera.ui,
                position=(start_x + i * 0.09, -0.43),
                scale=(0.082, 0.082),
                color=color.rgba(90, 90, 90, 210),
                text="",
            )
            lbl = Text(parent=b, text="", origin=(0, 0), scale=6.0, color=color.white, z=-0.1)
            self.hotbar_btns.append(b)
            self.hotbar_labels.append(lbl)

        self.mine_bar_bg = Entity(
            parent=camera.ui, model="quad", scale=(0.24, 0.022),
            position=(0, -0.06), color=color.rgba(0, 0, 0, 170), enabled=False
        )
        self.mine_bar_fill = Entity(
            parent=camera.ui, model="quad", scale=(0.0, 0.015),
            position=(0, -0.06), color=color.lime, enabled=False
        )

        # Панель инвентаря и крафта
        self.inv_panel = Entity(
            parent=camera.ui, model="quad", scale=(1.15, 0.72),
            color=color.rgba(38, 38, 44, 240), enabled=False
        )
        Text(parent=self.inv_panel, text="КРАФТ И ИНВЕНТАРЬ  [E — закрыть]",
             position=(0, 0.43), origin=(0, 0), scale=(1.15, 1.8), color=color.yellow)
        self.inv_list_text = Text(
            parent=self.inv_panel, text="", position=(-0.46, 0.34),
            scale=(0.78, 1.25), color=color.white
        )
        self.craft_buttons: List[Button] = []
        for idx, (out_id, out_qty, reqs, desc) in enumerate(RECIPES):
            col_i = idx // 5
            row_i = idx % 5
            btn = Button(
                parent=self.inv_panel,
                position=(0.06 + col_i * 0.24, 0.24 - row_i * 0.14),
                scale=(0.22, 0.11),
                color=color.rgba(80, 92, 128, 235),
                text=f"{item_name(out_id)} x{out_qty}\n({desc})",
                text_color=color.white,
            )
            btn.text_entity.scale = (0.52, 0.85)
            btn.on_click = lambda oid=out_id, oq=out_qty, rq=reqs: self.try_craft(oid, oq, rq)
            self.craft_buttons.append(btn)

        self.refresh_hud()

    def toast(self, msg: str, dur: float = 2.6):
        self.toast_text.text = msg
        self.toast_timer = dur

    def refresh_hud(self):
        mode = "ТВОРЧЕСКИЙ" if self.creative else "ВЫЖИВАНИЕ"
        hearts = int(round(self.health / 2))
        food = int(round(self.hunger / 2))
        h_str = "|" * hearts + "." * (10 - hearts)
        f_str = "|" * food + "." * (10 - food)
        self.stats_text.text = f"[{mode}]  HP: [{h_str}] {self.health}/20   Еда: [{f_str}] {int(self.hunger)}/20"

        for i, key in enumerate(self.hotbar):
            b = self.hotbar_btns[i]
            rgb = item_rgb(key)
            if i == self.selected_slot:
                b.color = color.rgb(*rgb)
                b.scale = (0.092, 0.092)
            else:
                b.color = color.rgba(rgb[0], rgb[1], rgb[2], 185)
                b.scale = (0.078, 0.078)
            qty = "∞" if self.creative else str(self.inv.get(key, 0))
            short = item_name(key)[:5]
            self.hotbar_labels[i].text = f"{i+1}\n{short}\n{qty}"

        if self.inventory_open:
            lines = ["Твои ресурсы:"]
            for k, v in sorted(self.inv.items()):
                if v > 0:
                    lines.append(f"• {item_name(k)}: {v}")
            self.inv_list_text.text = "\n".join(lines[:18])

    def update_hand_visual(self):
        key = self.hotbar[self.selected_slot]
        self.hand.color = color.rgb(*item_rgb(key))
        if key in ITEMS and ITEMS[key]["type"] == "tool":
            self.hand.scale = (0.06, 0.24, 0.06)
            self.hand.rotation = (15, -20, 32)
        else:
            self.hand.scale = (0.14, 0.14, 0.14)
            self.hand.rotation = (20, -35, 10)

    def try_craft(self, out_id: str, out_qty: int, reqs: Dict[str, int]):
        for req_id, req_qty in reqs.items():
            if self.inv.get(req_id, 0) < req_qty:
                self.toast(f"Не хватает: {item_name(req_id)} ({self.inv.get(req_id, 0)}/{req_qty})")
                return
        for req_id, req_qty in reqs.items():
            self.inv[req_id] -= req_qty
        self.inv[out_id] += out_qty
        if out_id not in self.hotbar:
            self.hotbar[self.selected_slot] = out_id
            self.update_hand_visual()
        self.toast(f"Скрафчено: {item_name(out_id)} x{out_qty}!")
        self.refresh_hud()

    def damage_player(self, dmg: int, reason: str = ""):
        if self.creative:
            return
        self.health = max(0, self.health - dmg)
        camera.shake(duration=0.18, magnitude=0.06)
        if reason:
            self.toast(f"{reason} (-{dmg} HP)", 1.8)
        if self.health <= 0:
            self.health = 20
            self.hunger = 20.0
            cx, cz = WORLD_SIZE // 2, WORLD_SIZE // 2
            self.player.position = Vec3(cx, self.surface_height(cx, cz) + 3, cz)
            self.toast("Вы погибли и возродились на спавне!", 3.2)
        self.refresh_hud()

    def toggle_inventory(self):
        self.inventory_open = not self.inventory_open
        self.inv_panel.enabled = self.inventory_open
        mouse.locked = not self.inventory_open
        self.player.enabled = not self.inventory_open
        self.refresh_hud()

    # -----------------------------------------------------------------
    # ВВОД И ВЗАИМОДЕЙСТВИЕ
    # -----------------------------------------------------------------
    def handle_input(self, key: str):
        if key == "q":
            application.quit()
        elif key == "e":
            self.toggle_inventory()
            return
        elif key == "escape":
            mouse.locked = not mouse.locked
            return
        elif key == "g":
            self.creative = not self.creative
            if not self.creative:
                self.flying = False
                self.player.gravity = 0.95
            self.toast(f"Режим: {'Творческий' if self.creative else 'Выживание'}")
            self.refresh_hud()
            return
        elif key == "f" and self.creative:
            self.flying = not self.flying
            self.player.gravity = 0.0 if self.flying else 0.95
            self.toast(f"Полёт: {'ВКЛ' if self.flying else 'ВЫКЛ'}")
            return
        elif key == "t":
            self.day_time = (self.day_time + 0.34) % 1.0
            self.toast("Время суток перемотано!")
            return
        elif key == "f3":
            self.show_f3 = not self.show_f3
            self.f3_text.enabled = self.show_f3
            return

        if self.inventory_open:
            return

        if key in "123456789" and len(key) == 1:
            self.selected_slot = int(key) - 1
            self.update_hand_visual()
            self.refresh_hud()
            return
        elif key == "scroll up":
            self.selected_slot = (self.selected_slot - 1) % 9
            self.update_hand_visual()
            self.refresh_hud()
            return
        elif key == "scroll down":
            self.selected_slot = (self.selected_slot + 1) % 9
            self.update_hand_visual()
            self.refresh_hud()
            return

        # ЛКМ — атака моба или мгновенная ломка в творчестве
        if key == "left mouse down":
            self.swing_timer = 0.22
            hit = raycast(camera.world_position, camera.forward, distance=5.5, ignore=(self.player,))
            if hit.hit and hasattr(hit.entity, "mob_ref"):
                mob: Mob = hit.entity.mob_ref
                held = self.hotbar[self.selected_slot]
                dmg = ITEMS[held]["damage"] if (held in ITEMS and ITEMS[held]["type"] == "tool") else 2
                mob.take_damage(dmg, camera.forward.normalized())
                self.toast(f"Удар! -{dmg} HP (у моба {max(0, mob.hp)}/{mob.max_hp})", 1.2)
                return
            if self.creative and hit.hit and isinstance(hit.entity, Voxel):
                self.break_voxel(hit.entity)

        # ПКМ — еда, поджог TNT или установка блока
        elif key == "right mouse down":
            self.swing_timer = 0.2
            held = self.hotbar[self.selected_slot]
            # Есть еду?
            if held in ITEMS and ITEMS[held]["type"] == "food" and (self.creative or self.inv.get(held, 0) > 0):
                if not self.creative:
                    self.inv[held] -= 1
                self.hunger = min(20.0, self.hunger + ITEMS[held]["hunger"])
                self.health = min(20, self.health + ITEMS[held]["heal"])
                self.toast(f"Съедено: {item_name(held)}!")
                self.refresh_hud()
                return

            hit = raycast(camera.world_position, camera.forward, distance=5.5, ignore=(self.player,))
            if hit.hit and isinstance(hit.entity, Voxel):
                # Поджечь TNT при клике ПКМ?
                if hit.entity.block_id == "tnt":
                    self.ignite_tnt(hit.entity)
                    return
                if held in BLOCKS and (self.creative or self.inv.get(held, 0) > 0):
                    place_pos = hit.entity.grid_pos
                    nx, ny, nz = int(round(hit.normal.x)), int(round(hit.normal.y)), int(round(hit.normal.z))
                    target = (place_pos[0] + nx, place_pos[1] + ny, place_pos[2] + nz)
                    if target not in self.world:
                        self.add_block(*target, held)
                        if not self.creative:
                            self.inv[held] -= 1
                        self.refresh_hud()

    def break_voxel(self, v: Voxel):
        info = BLOCKS[v.block_id]
        if v.block_id == "bedrock" and not self.creative:
            return
        self.spawn_particles(Vec3(*v.grid_pos) + Vec3(0, 0.5, 0), info["color"], 8)
        drop = info["drop"]
        if drop and not self.creative:
            # С листвы яблоки падают с шансом 25%
            if v.block_id != "leaves" or random.random() < 0.25:
                self.inv[drop] += 1
        self.remove_block(*v.grid_pos)
        self.refresh_hud()

    # -----------------------------------------------------------------
    # ГЛАВНЫЙ ЦИКЛ (update)
    # -----------------------------------------------------------------
    def update(self):
        dt = min(0.05, max(0.001, utime.dt))
        if self.inventory_open:
            return

        # Тост
        if self.toast_timer > 0:
            self.toast_timer -= dt
            if self.toast_timer <= 0:
                self.toast_text.text = ""

        # Спринт и полёт
        if self.flying:
            self.player.speed = 11.0 if held_keys["shift"] else 7.5
            if held_keys["space"]:
                self.player.y += 6.5 * dt
            if held_keys["control"]:
                self.player.y -= 6.5 * dt
        else:
            self.player.speed = 7.6 if held_keys["shift"] else 5.2

        # Урон от падения
        if not self.creative and not self.flying:
            if not self.player.grounded and self.fall_start_y is None:
                self.fall_start_y = self.player.y
            elif self.player.grounded and self.fall_start_y is not None:
                fell = self.fall_start_y - self.player.y
                if fell > 4.2:
                    self.damage_player(int((fell - 3.5) * 2.0), "Падение!")
                self.fall_start_y = None

        # Падение за пределы мира
        if self.player.y < -6:
            cx, cz = WORLD_SIZE // 2, WORLD_SIZE // 2
            self.player.position = Vec3(cx, self.surface_height(cx, cz) + 3, cz)

        # Голод и регенерация
        if not self.creative:
            drain = 0.09 if held_keys["shift"] else 0.03
            if held_keys["w"] or held_keys["a"] or held_keys["s"] or held_keys["d"]:
                self.hunger = max(0.0, self.hunger - drain * dt)
            if self.hunger >= 17 and self.health < 20 and random.random() < dt * 0.45:
                self.health = min(20, self.health + 1)
                self.refresh_hud()

        # Анимация взмаха руки
        if self.swing_timer > 0:
            self.swing_timer = max(0.0, self.swing_timer - dt)
            sw = math.sin(self.swing_timer * math.pi * 4.5) * 0.09
            self.hand.position = (0.68 - sw, -0.58 + abs(sw))
        else:
            self.hand.position = (0.68, -0.58)

        # Прогрессивное разрушение блоков в Выживании (удержание ЛКМ)
        if held_keys["left mouse"] and not self.creative:
            hit = raycast(camera.world_position, camera.forward, distance=5.5, ignore=(self.player,))
            if hit.hit and isinstance(hit.entity, Voxel) and hit.entity.block_id != "bedrock":
                if hit.entity is not self.mine_target:
                    self.mine_target = hit.entity
                    self.mine_progress = 0.0
                held = self.hotbar[self.selected_slot]
                mult = ITEMS[held]["mine_mult"] if (held in ITEMS and ITEMS[held]["type"] == "tool") else 1.0
                hardness = BLOCKS[hit.entity.block_id]["hardness"]
                self.mine_progress += (dt * mult) / hardness
                self.swing_timer = max(self.swing_timer, 0.08)
                self.mine_bar_bg.enabled = True
                self.mine_bar_fill.enabled = True
                self.mine_bar_fill.scale_x = min(0.23, 0.23 * self.mine_progress)
                if self.mine_progress >= 1.0:
                    self.break_voxel(hit.entity)
                    self.mine_progress = 0.0
                    self.mine_target = None
            else:
                self.mine_progress = 0.0
                self.mine_bar_bg.enabled = False
                self.mine_bar_fill.enabled = False
        else:
            self.mine_progress = 0.0
            self.mine_bar_bg.enabled = False
            self.mine_bar_fill.enabled = False

        # Цикл дня и ночи
        self.day_time = (self.day_time + dt / DAY_LENGTH_SEC) % 1.0
        sun_y = math.sin(self.day_time * math.pi * 2)
        if sun_y > 0.2:
            window.color = color.rgb(142, 198, 255)
            self.ambient.color = color.rgba(255, 255, 255, 175)
            self.sun.color = color.rgb(255, 246, 220)
        elif sun_y > -0.15:
            window.color = color.rgb(228, 138, 86)
            self.ambient.color = color.rgba(255, 200, 175, 140)
            self.sun.color = color.rgb(255, 160, 100)
        else:
            window.color = color.rgb(16, 22, 48)
            self.ambient.color = color.rgba(105, 120, 175, 125)
            self.sun.color = color.rgb(90, 110, 165)

        self.update_mobs(dt)
        self.update_tnts(dt)

        # F3 Отладка
        if self.show_f3:
            p = self.player.position
            self.f3_text.text = (
                f"XYZ: {p.x:.1f} / {p.y:.1f} / {p.z:.1f}\n"
                f"Биом: {self.biome_at(int(p.x), int(p.z))}\n"
                f"Время: {'День' if sun_y > 0 else 'Ночь'} ({self.day_time:.2f})\n"
                f"Мобы: {len(self.mobs)}  ·  Блоков: {len(self.world)}"
            )


if __name__ == "__main__":
    MinecraftGame()