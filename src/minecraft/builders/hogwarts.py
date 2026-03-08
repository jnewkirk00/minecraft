"""
Hogwarts-Style Castle Builder for Minecraft Java Edition
Rooms & features:
- Great Hall with dining tables, chandeliers, fireplaces, banners
- Kitchen off Great Hall — furnaces, cauldrons, counters, chest storage
- Crafting Room off Great Hall — crafting tables, anvils, enchanting, smelting
- Library — bookshelf walls, reading tables, enchanting corner
- 4 Classrooms — one per Hogwarts house, desks, cauldrons, rugs
- Dungeon — iron cells, cauldrons, soul sand
- 4 Corner Towers + Astronomy Tower with observation deck
- Corridors connecting all wings
- Courtyard with fountain
- Food Garden — wheat, carrots, potatoes, melons, pumpkins, irrigation
- Flower Garden — patterned beds, fountain, rose hedges, trees, benches

Usage:
    python hogwarts_castle.py                    # build around yourself
    python hogwarts_castle.py Steve              # build around Steve
    python hogwarts_castle.py Steve 192.168.1.42 # remote server
"""

import sys
from mcpi.minecraft import Minecraft

# ─────────────────────────────────────────────
# CONNECTION
# ─────────────────────────────────────────────
_server_ip   = sys.argv[2] if len(sys.argv) > 2 else "localhost"
_target_name = sys.argv[1] if len(sys.argv) > 1 else None

mc = Minecraft.create(_server_ip)

# ─────────────────────────────────────────────
# BLOCK IDs  — all confirmed supported by mcpi
# ─────────────────────────────────────────────
AIR                = 0
STONE              = 1
GRASS              = 2
DIRT               = 3
COBBLESTONE        = 4
WOOD_PLANK         = 5    # data 0=oak, 5=dark oak
WATER              = 8
GLASS              = 20   # solid glass — supported
GLASS_PANE         = 102  # glass pane — supported
WOOL               = 35   # data 0-15 colours
STONE_SLAB         = 44   # data 0=stone, 5=stone brick
BOOKSHELF          = 47
MOSSY_COBBLE       = 48
OBSIDIAN           = 49
TORCH              = 50   # data: 1=S-wall 2=N-wall 3=E-wall 4=W-wall 5=floor
FIRE               = 51
DOOR_WOOD          = 64   # data 0=bottom, 8=top
LADDER             = 65
FENCE              = 85
SOUL_SAND          = 88
GLOWSTONE          = 89
IRON_BARS          = 101
STONE_BRICK        = 98
STAIRS_STONE_BRICK = 109
CARPET             = 171  # data colours: 0=white,3=light_blue,4=yellow,
                          # 11=blue,13=green,14=red
CAULDRON           = 118
ENCHANT_TABLE      = 116
CRAFTING_TABLE     = 58
RED_FLOWER         = 38       # rose / poppy
YELLOW_FLOWER      = 37       # dandelion
FARMLAND           = 60       # tilled soil
CROPS_WHEAT        = 59       # data 7 = fully grown wheat
CROPS_CARROT       = 141      # data 7 = fully grown carrots
CROPS_POTATO       = 142      # data 7 = fully grown potatoes
MELON_BLOCK        = 103      # full melon block
PUMPKIN            = 86       # pumpkin
TALL_GRASS         = 31       # data 1=tall grass, 2=fern
FURNACE_LIT        = 62       # lit furnace
CHEST              = 54       # chest for storage
ANVIL              = 145      # anvil
DOUBLE_SLAB        = 43       # solid stone double slab (counter top)
FENCE_GATE         = 107      # wooden fence gate
LEAVES             = 18       # oak leaves (data 0)
LOG                = 17       # oak log (data 0)
WOOD_STAIR         = 53       # oak wood stairs
GRAVEL             = 13       # gravel paths
LILY_PAD           = 111      # lily pad on water

# ─────────────────────────────────────────────
# CORE HELPERS
# ─────────────────────────────────────────────

def fill(x1, y1, z1, x2, y2, z2, blk, data=0):
    mc.setBlocks(x1, y1, z1, x2, y2, z2, blk, data)

def place(x, y, z, blk, data=0):
    mc.setBlock(x, y, z, blk, data)

def hollow_box(x1, y1, z1, x2, y2, z2, blk, data=0):
    fill(x1, y1, z1, x2, y1, z2, blk, data)   # floor
    fill(x1, y2, z1, x2, y2, z2, blk, data)   # ceiling
    fill(x1, y1, z1, x1, y2, z2, blk, data)   # west
    fill(x2, y1, z1, x2, y2, z2, blk, data)   # east
    fill(x1, y1, z1, x2, y2, z1, blk, data)   # north
    fill(x1, y1, z2, x2, y2, z2, blk, data)   # south

def clear_interior(x1, y1, z1, x2, y2, z2):
    fill(x1+1, y1+1, z1+1, x2-1, y2-1, z2-1, AIR)

def open_doorway(x, y, z, width=2, height=3):
    """Carve an air archway through a wall."""
    fill(x, y, z, x+width-1, y+height-1, z, AIR)

def wooden_door(x, y, z):
    """Place a two-block wooden door."""
    place(x, y,   z, DOOR_WOOD, 0)
    place(x, y+1, z, DOOR_WOOD, 8)

def say(msg):
    mc.postToChat(msg)
    print(msg)

# ─────────────────────────────────────────────
# LIGHTING
# Torches give light level 14, dropping 1 per block.
# Light level must stay above 7 to prevent mob spawning.
# Safe radius = ~6 blocks. We space every 5 to be safe.
# ─────────────────────────────────────────────

def light_room(x1, y1, z1, x2, y2, z2):
    """
    Dense wall torches on all four interior walls every 5 blocks,
    plus floor torches in the centre of wide rooms.
    Guarantees no spawn-safe dark spots anywhere inside.
    """
    ty = y1 + 3   # torch height
    # West wall (torch faces east, data=2)
    z = z1 + 2
    while z <= z2 - 1:
        place(x1+1, ty, z, TORCH, 2)
        z += 5
    # East wall (torch faces west, data=1)
    z = z1 + 2
    while z <= z2 - 1:
        place(x2-1, ty, z, TORCH, 1)
        z += 5
    # North wall (torch faces south, data=4)
    x = x1 + 2
    while x <= x2 - 1:
        place(x, ty, z1+1, TORCH, 4)
        x += 5
    # South wall (torch faces north, data=3)
    x = x1 + 2
    while x <= x2 - 1:
        place(x, ty, z2-1, TORCH, 3)
        x += 5
    # Centre floor torch for wide/long rooms
    if (x2-x1) > 12 or (z2-z1) > 12:
        cx = (x1 + x2) // 2
        cz = (z1 + z2) // 2
        place(cx, y1+2, cz, TORCH, 5)
        # Four quadrant floor torches for very large rooms
        if (x2-x1) > 20 or (z2-z1) > 20:
            place((x1+cx)//2, y1+2, (z1+cz)//2, TORCH, 5)
            place((x2+cx)//2, y1+2, (z1+cz)//2, TORCH, 5)
            place((x1+cx)//2, y1+2, (z2+cz)//2, TORCH, 5)
            place((x2+cx)//2, y1+2, (z2+cz)//2, TORCH, 5)

# ─────────────────────────────────────────────
# WINDOWS
# ─────────────────────────────────────────────

def windows_on_xwall(wall_x, y_base, z_start, z_end, step=5):
    """Glass pane windows with iron bar frames along a wall parallel to Z."""
    z = z_start + 2
    while z <= z_end - 2:
        place(wall_x, y_base,   z, IRON_BARS)
        place(wall_x, y_base+1, z, GLASS_PANE)
        place(wall_x, y_base+2, z, GLASS_PANE)
        place(wall_x, y_base+3, z, IRON_BARS)
        z += step

def windows_on_zwall(wall_z, y_base, x_start, x_end, step=5):
    """Glass pane windows along a wall parallel to X."""
    x = x_start + 2
    while x <= x_end - 2:
        place(x, y_base,   wall_z, IRON_BARS)
        place(x, y_base+1, wall_z, GLASS_PANE)
        place(x, y_base+2, wall_z, GLASS_PANE)
        place(x, y_base+3, wall_z, IRON_BARS)
        x += step

# ─────────────────────────────────────────────
# STAIRCASES — properly clears floor & ceiling openings
# ─────────────────────────────────────────────

def staircase_run(x, y, z, direction='x'):
    """
    8-step stone brick staircase rising 8 blocks.
    Clears 2-block headroom above every step.
    Punches through the ceiling at the top and floor at the bottom.
    """
    for step in range(8):
        sx = x + step if direction == 'x' else x
        sz = z         if direction == 'x' else z + step
        sy = y + step
        # Step block (2 wide for comfort)
        place(sx, sy,   sz,   STAIRS_STONE_BRICK, 0 if direction == 'x' else 2)
        place(sx, sy,   sz+1, STAIRS_STONE_BRICK, 0 if direction == 'x' else 2)
        # Clear headroom
        fill(sx, sy+1, sz, sx, sy+2, sz+1, AIR)

    # Punch exit hole in ceiling at top of staircase
    top_x = x+7 if direction == 'x' else x
    top_z = z   if direction == 'x' else z+7
    top_y = y+7
    fill(top_x, top_y+1, top_z, top_x, top_y+2, top_z+1, AIR)

    # Punch entry hole in floor at bottom
    fill(x, y, z, x, y, z+1, AIR)

def tower_ladders(tx, ty, tz, height):
    """Ladder column up inside a tower, with floor hatches every 4 blocks."""
    for level in range(0, height, 4):
        ly = ty + level
        # Hatch opening in floor
        place(tx, ly,   tz, AIR)
        place(tx, ly+1, tz, AIR)
        # Ladder on north interior wall
        for r in range(ly, ly+5):
            place(tx, r, tz-2, LADDER, 4)

# ─────────────────────────────────────────────
# CHANDELIER
# ─────────────────────────────────────────────

def chandelier(x, y, z):
    """Glowstone chandelier on fence chain, hanging from ceiling y."""
    place(x, y,   z, FENCE)
    place(x, y-1, z, FENCE)
    place(x,   y-2, z,   GLOWSTONE)
    place(x+1, y-2, z,   GLOWSTONE)
    place(x-1, y-2, z,   GLOWSTONE)
    place(x,   y-2, z+1, GLOWSTONE)
    place(x,   y-2, z-1, GLOWSTONE)
    place(x+2, y-3, z,   GLOWSTONE)
    place(x-2, y-3, z,   GLOWSTONE)
    place(x,   y-3, z+2, GLOWSTONE)
    place(x,   y-3, z-2, GLOWSTONE)

# ─────────────────────────────────────────────
# FIREPLACE
# ─────────────────────────────────────────────

def fireplace(x, y, z, facing='z'):
    if facing == 'z':
        fill(x-1, y, z, x+1, y+3, z+1, STONE_BRICK)
        fill(x, y, z, x, y+2, z, AIR)       # firebox
        place(x, y, z, FIRE)
        fill(x-1, y+3, z-1, x+1, y+3, z+1, STONE_SLAB, 5)  # mantle
        fill(x,   y+4, z,   x,   y+7, z,   STONE_BRICK)     # chimney
        place(x, y+4, z, AIR)
    else:
        fill(x, y, z-1, x+1, y+3, z+1, STONE_BRICK)
        fill(x, y, z,   x,   y+2, z,   AIR)
        place(x, y, z, FIRE)
        fill(x-1, y+3, z-1, x+1, y+3, z+1, STONE_SLAB, 5)
        fill(x,   y+4, z,   x,   y+7, z,   STONE_BRICK)

# ─────────────────────────────────────────────
# CARPET  — always a solid rectangle, no gaps
# ─────────────────────────────────────────────

def rug(x, y, z, length, width, colour):
    """Solid carpet rectangle. length=X span, width=Z span."""
    if length > 0 and width > 0:
        fill(x, y, z, x+length-1, y, z+width-1, CARPET, colour)

# ─────────────────────────────────────────────
# FURNITURE
# ─────────────────────────────────────────────

def long_table(x, y, z, length):
    fill(x, y+1, z, x+length-1, y+1, z, WOOD_PLANK, 5)  # dark oak top
    for i in range(0, length, 2):
        place(x+i, y, z, FENCE)

def bench(x, y, z, length):
    if length > 0:
        fill(x, y, z, x+length-1, y, z, STONE_SLAB, 0)

def bookshelf_wall(x, y, z, width, height):
    if width > 0 and height > 0:
        fill(x, y, z, x+width-1, y+height-1, z, BOOKSHELF)

# ─────────────────────────────────────────────
# TOWER
# ─────────────────────────────────────────────

def build_tower(x, y, z, height=22, radius=4):
    say(f"  Tower at ({x},{y},{z})...")
    # Cylindrical walls
    for dy in range(height):
        for dx in range(-radius, radius+1):
            for dz in range(-radius, radius+1):
                dist = (dx*dx + dz*dz) ** 0.5
                if radius - 1.2 < dist <= radius:
                    place(x+dx, y+dy, z+dz, STONE_BRICK)
    # Interior floors every 4 blocks — oak planks
    for dy in range(0, height, 4):
        fill(x-radius+1, y+dy, z-radius+1,
             x+radius-1,  y+dy, z+radius-1, WOOD_PLANK, 0)
        # Hatch opening
        fill(x-1, y+dy, z-1, x+1, y+dy, z+1, AIR)
        # Floor torch
        place(x, y+dy+1, z, TORCH, 5)
    # Arrow-slit windows
    for dy in range(2, height-2, 4):
        place(x+radius, y+dy, z,        GLASS_PANE)
        place(x-radius, y+dy, z,        GLASS_PANE)
        place(x,        y+dy, z+radius, GLASS_PANE)
        place(x,        y+dy, z-radius, GLASS_PANE)
    # Crenellations
    for dx in range(-radius, radius+1):
        for dz in range(-radius, radius+1):
            dist = (dx*dx + dz*dz) ** 0.5
            if radius - 1.2 < dist <= radius:
                if (dx + dz) % 2 == 0:
                    place(x+dx, y+height, z+dz, STONE_BRICK)
    # Ladders with floor hatches
    tower_ladders(x, y+1, z, height)

# ─────────────────────────────────────────────
# ROOMS
# ─────────────────────────────────────────────

def build_great_hall(ox, oy, oz):
    say("Building Great Hall...")
    W, H, L = 26, 14, 42
    x1, y1, z1 = ox, oy, oz
    x2, y2, z2 = ox+W, oy+H, oz+L

    hollow_box(x1, y1, z1, x2, y2, z2, STONE_BRICK)
    clear_interior(x1, y1, z1, x2, y2, z2)

    # Stone brick floor
    fill(x1+1, y1+1, z1+1, x2-1, y1+1, z2-1, STONE_BRICK)

    # ── Door openings — north (entrance) and south (exit) ──
    open_doorway(ox+11, oy+2, oz,   width=4, height=3)
    open_doorway(ox+11, oy+2, oz+L, width=4, height=3)

    # ── Rugs — solid fill rectangles ──
    rug(ox+3,  oy+2, oz+3, 2,  L-5, 14)   # red left strip
    rug(ox+21, oy+2, oz+3, 2,  L-5, 14)   # red right strip
    rug(ox+9,  oy+2, oz+3, 8,  L-5,  4)   # yellow centre

    # ── Dining tables and benches ──
    for tx in [ox+5, ox+18]:
        long_table(tx, oy+2, oz+4, 34)
        bench(tx-1, oy+2, oz+4, 34)
        bench(tx+1, oy+2, oz+4, 34)

    # ── Chandeliers ──
    for cz in [oz+8, oz+16, oz+24, oz+32]:
        chandelier(ox+13, oy+H, cz)

    # ── Fireplaces ──
    fireplace(ox+12, oy+2, oz+2,   'z')
    fireplace(ox+12, oy+2, oz+L-2, 'z')

    # ── Windows — two rows on both long walls ──
    windows_on_xwall(ox,   oy+3, oz, oz+L, step=5)
    windows_on_xwall(ox,   oy+8, oz, oz+L, step=5)
    windows_on_xwall(ox+W, oy+3, oz, oz+L, step=5)
    windows_on_xwall(ox+W, oy+8, oz, oz+L, step=5)

    # ── Lighting ──
    light_room(x1, y1, z1, x2, y2, z2)

    # ── Bookshelf end-wall alcoves ──
    bookshelf_wall(ox+3,  oy+2, oz+L-1, 4, 3)
    bookshelf_wall(ox+19, oy+2, oz+L-1, 4, 3)

    # ── House banners ──
    for bz in [oz+10, oz+22, oz+34]:
        for dy, col in enumerate([14, 4, 14]):
            place(ox+1,   oy+8+dy, bz, WOOL, col)   # Gryffindor
        for dy, col in enumerate([11, 7, 11]):
            place(ox+W-1, oy+8+dy, bz, WOOL, col)   # Ravenclaw

    say("  Great Hall complete.")


def build_dungeon(ox, oy, oz):
    say("Building Dungeon...")
    W, H, L = 30, 6, 30
    hollow_box(ox, oy, oz, ox+W, oy+H, oz+L, COBBLESTONE)
    clear_interior(ox, oy, oz, ox+W, oy+H, oz+L)
    fill(ox+1, oy+1, oz+1, ox+W-1, oy+1, oz+L-1, COBBLESTONE)

    # ── Door up to ground floor (connects via staircase) ──
    open_doorway(ox+14, oy+2, oz+L, width=2, height=2)

    # Mossy patches
    for i in range(0, W, 3):
        place(ox+i, oy+2, oz,   MOSSY_COBBLE)
        place(ox+i, oy+2, oz+L, MOSSY_COBBLE)

    # Iron bar cells with doorways
    for cz in [oz+4, oz+10, oz+16, oz+22]:
        fill(ox+2, oy+2, cz, ox+2, oy+4, cz+4, IRON_BARS)
        open_doorway(ox+2, oy+2, cz+2, width=1, height=2)

    # Cauldrons with soul sand
    for cx in [ox+15, ox+20, ox+25]:
        place(cx, oy+2, oz+15, CAULDRON)
        fill(cx-1, oy+2, oz+14, cx+1, oy+2, oz+16, SOUL_SAND)

    # Dense lighting — dungeons must be mob-proof
    light_room(ox, oy, oz, ox+W, oy+H, oz+L)
    say("  Dungeon complete.")


def build_library(ox, oy, oz):
    say("Building Library...")
    W, H, L = 22, 8, 22
    x1, y1, z1 = ox, oy, oz
    x2, y2, z2 = ox+W, oy+H, oz+L

    hollow_box(x1, y1, z1, x2, y2, z2, STONE_BRICK)
    clear_interior(x1, y1, z1, x2, y2, z2)

    # ── Oak plank floor ──
    fill(x1+1, y1+1, z1+1, x2-1, y1+1, z2-1, WOOD_PLANK, 0)

    # ── Door on west wall ──
    open_doorway(ox, oy+2, oz+10, width=1, height=2)
    wooden_door(ox+1, oy+2, oz+10)

    # ── Bookshelf walls (all four interior faces) ──
    fill(x1+1, y1+2, z1+1, x1+1,   y2-1, z2-1, BOOKSHELF)
    fill(x2-1, y1+2, z1+1, x2-1,   y2-1, z2-1, BOOKSHELF)
    fill(x1+2, y1+2, z1+1, x2-2,   y2-1, z1+1, BOOKSHELF)
    fill(x1+2, y1+2, z2-1, x2-2,   y2-1, z2-1, BOOKSHELF)

    # ── Reading tables ──
    long_table(ox+4, oy+2, oz+5,  12)
    long_table(ox+4, oy+2, oz+14, 12)
    bench(ox+4, oy+2, oz+4,  12)
    bench(ox+4, oy+2, oz+15, 12)

    # ── Enchanting corner ──
    place(ox+3, oy+2, oz+18, ENCHANT_TABLE)
    fill(ox+2, oy+2, oz+17, ox+4, oy+3, oz+19, BOOKSHELF)

    # ── Rug ──
    rug(ox+4, oy+2, oz+4, 14, 14, 3)   # light blue

    # ── Chandeliers ──
    chandelier(ox+11, oy+H, oz+11)
    chandelier(ox+5,  oy+H, oz+5)
    chandelier(ox+17, oy+H, oz+17)

    # ── Windows all four walls, two rows ──
    windows_on_xwall(x1,   oy+3, oz, oz+L, step=5)
    windows_on_xwall(x1,   oy+6, oz, oz+L, step=5)
    windows_on_xwall(x2,   oy+3, oz, oz+L, step=5)
    windows_on_xwall(x2,   oy+6, oz, oz+L, step=5)
    windows_on_zwall(z1,   oy+3, ox, ox+W, step=5)
    windows_on_zwall(z2,   oy+3, ox, ox+W, step=5)

    # ── Lighting ──
    light_room(x1, y1, z1, x2, y2, z2)
    say("  Library complete.")


def build_classroom(ox, oy, oz, colour=14):
    W, H, L = 17, 6, 17
    x1, y1, z1 = ox, oy, oz
    x2, y2, z2 = ox+W, oy+H, oz+L

    hollow_box(x1, y1, z1, x2, y2, z2, STONE_BRICK)
    clear_interior(x1, y1, z1, x2, y2, z2)

    # ── Oak plank floor ──
    fill(x1+1, y1+1, z1+1, x2-1, y1+1, z2-1, WOOD_PLANK, 0)

    # ── Door on north wall ──
    open_doorway(ox+7, oy+2, oz, width=2, height=2)
    wooden_door(ox+7, oy+2, oz+1)

    # ── Student desks ──
    for dz in [oz+3, oz+7, oz+11]:
        for dx in [ox+2, ox+5, ox+8, ox+11, ox+14]:
            place(dx, oy+2, dz,   CRAFTING_TABLE)
            place(dx, oy+2, dz+1, STONE_SLAB)

    # ── Teacher's area ──
    long_table(ox+5, oy+2, oz+14, 7)
    place(ox+8, oy+2, oz+13, CRAFTING_TABLE)
    place(ox+2, oy+2, oz+14, CAULDRON)

    # ── Fireplace ──
    fireplace(ox+W-1, oy+2, oz+8, 'x')

    # ── House colour rug ──
    rug(ox+2, oy+2, oz+2, 13, 13, colour)

    # ── House banners ──
    for bx in [ox+6, ox+7, ox+9, ox+10]:
        place(bx, oy+4, oz+L, WOOL, colour)
        place(bx, oy+5, oz+L, WOOL, colour)

    # ── Windows ──
    windows_on_xwall(x1,   oy+2, oz, oz+L, step=5)
    windows_on_xwall(x2,   oy+2, oz, oz+L, step=5)
    windows_on_zwall(z2,   oy+2, ox, ox+W, step=5)

    # ── Lighting ──
    light_room(x1, y1, z1, x2, y2, z2)


def build_corridor(ox, oy, oz, length, axis='z'):
    """Torchlit 5-wide corridor with oak floor, blue carpet runner, windows."""
    W, H = 5, 5
    if axis == 'z':
        x1, z1 = ox,      oz
        x2, z2 = ox+W,    oz+length
        fill(x1, oy, z1, x2, oy+H, z2, STONE_BRICK)
        fill(x1+1, oy+1, z1, x2-1, oy+H-1, z2, AIR)
        fill(x1+1, oy+1, z1, x2-1, oy+1,   z2, WOOD_PLANK, 0)
        rug(ox+2, oy+2, oz, 1, length+1, 11)
        windows_on_xwall(x1, oy+2, oz, oz+length, step=5)
        windows_on_xwall(x2, oy+2, oz, oz+length, step=5)
        # Torches both sides every 5 blocks
        z = oz + 2
        while z <= oz + length - 1:
            place(x1+1, oy+3, z, TORCH, 2)
            place(x2-1, oy+3, z, TORCH, 1)
            z += 5
    else:
        x1, z1 = ox,      oz
        x2, z2 = ox+length, oz+W
        fill(x1, oy, z1, x2, oy+H, z2, STONE_BRICK)
        fill(x1, oy+1, z1+1, x2, oy+H-1, z2-1, AIR)
        fill(x1, oy+1, z1+1, x2, oy+1,   z2-1, WOOD_PLANK, 0)
        rug(ox, oy+2, oz+2, length+1, 1, 11)
        windows_on_zwall(z1, oy+2, ox, ox+length, step=5)
        windows_on_zwall(z2, oy+2, ox, ox+length, step=5)
        x = ox + 2
        while x <= ox + length - 1:
            place(x, oy+3, z1+1, TORCH, 4)
            place(x, oy+3, z2-1, TORCH, 3)
            x += 5


def build_astronomy_tower(ox, oy, oz):
    say("Building Astronomy Tower...")
    build_tower(ox, oy, oz, height=32, radius=5)
    # Observation deck
    fill(ox-4, oy+31, oz-4, ox+4, oy+31, oz+4, OBSIDIAN)
    fill(ox-3, oy+31, oz-3, ox+3, oy+31, oz+3, WOOD_PLANK, 0)
    # Fence railing
    for dx in range(-4, 5):
        place(ox+dx, oy+32, oz-4, FENCE)
        place(ox+dx, oy+32, oz+4, FENCE)
    for dz in range(-3, 4):
        place(ox-4, oy+32, oz+dz, FENCE)
        place(ox+4, oy+32, oz+dz, FENCE)
    # Deck torches
    for dx, dz in [(-3,0),(3,0),(0,-3),(0,3)]:
        place(ox+dx, oy+32, oz+dz, TORCH, 5)
    say("  Astronomy Tower complete.")


def build_outer_walls(ox, oy, oz, W, L, H=8):
    say("Building outer walls...")
    fill(ox,   oy, oz,   ox+W, oy+H, oz,   STONE_BRICK)
    fill(ox,   oy, oz+L, ox+W, oy+H, oz+L, STONE_BRICK)
    fill(ox,   oy, oz,   ox,   oy+H, oz+L, STONE_BRICK)
    fill(ox+W, oy, oz,   ox+W, oy+H, oz+L, STONE_BRICK)
    # Crenellations
    for i in range(0, W, 2):
        place(ox+i, oy+H+1, oz,   STONE_BRICK)
        place(ox+i, oy+H+1, oz+L, STONE_BRICK)
    for i in range(0, L, 2):
        place(ox,   oy+H+1, oz+i, STONE_BRICK)
        place(ox+W, oy+H+1, oz+i, STONE_BRICK)
    # Gate (centred, 4 wide × 5 tall)
    mid = W // 2
    open_doorway(ox+mid-2, oy+1, oz, width=4, height=5)
    # Wall torches
    for i in range(6, W-5, 8):
        place(ox+i, oy+H-1, oz+1,   TORCH, 4)
        place(ox+i, oy+H-1, oz+L-1, TORCH, 3)
    for i in range(6, L-5, 8):
        place(ox+1,   oy+H-1, oz+i, TORCH, 2)
        place(ox+W-1, oy+H-1, oz+i, TORCH, 1)
    say("  Outer walls complete.")


def build_courtyard(ox, oy, oz, W, L):
    say("Building courtyard...")
    cx, cz = ox + W//2, oz + L//2
    fill(ox+1, oy, oz+1, ox+W-1, oy, oz+L-1, GRASS)
    fill(cx-1, oy+1, oz+1, cx+1, oy+1, oz+L-1, COBBLESTONE)
    fill(ox+1, oy+1, cz-1, ox+W-1, oy+1, cz+1, COBBLESTONE)
    fill(cx-2, oy+1, cz-2, cx+2, oy+1, cz+2, STONE_BRICK)
    fill(cx-1, oy+1, cz-1, cx+1, oy+1, cz+1, WATER)
    place(cx, oy+2, cz, STONE_BRICK)
    place(cx, oy+3, cz, WATER)
    for fz in [oz+4, oz+L-5]:
        for fx in [ox+4, ox+W-5]:
            fill(fx, oy+1, fz, fx+2, oy+1, fz+2, DIRT)
            place(fx+1, oy+2, fz+1, RED_FLOWER)
            place(fx,   oy+2, fz,   YELLOW_FLOWER)
    say("  Courtyard complete.")

# ─────────────────────────────────────────────
# FOOD GARDEN
# ─────────────────────────────────────────────

def build_food_garden(ox, oy, oz):
    """
    Walled kitchen garden with:
    - Tilled soil beds for wheat, carrots, potatoes
    - Melon and pumpkin patches
    - Water irrigation channels between beds
    - Small oak trees for shade
    - Fence with gate entrance
    - Torches on posts to prevent mob spawning at night
    Layout: 30 wide (X) × 30 long (Z)
    """
    say("Building Food Garden...")
    W, L = 30, 30

    # ── Ground base ──
    fill(ox, oy,   oz, ox+W, oy,   oz+L, DIRT)
    fill(ox, oy-1, oz, ox+W, oy-1, oz+L, DIRT)

    # ── Low stone brick perimeter wall (3 high) ──
    fill(ox,   oy+1, oz,   ox+W, oy+3, oz,   STONE_BRICK)
    fill(ox,   oy+1, oz+L, ox+W, oy+3, oz+L, STONE_BRICK)
    fill(ox,   oy+1, oz,   ox,   oy+3, oz+L, STONE_BRICK)
    fill(ox+W, oy+1, oz,   ox+W, oy+3, oz+L, STONE_BRICK)

    # ── Gate opening on south wall (facing castle) ──
    open_doorway(ox+14, oy+1, oz, width=2, height=3)
    place(ox+14, oy+1, oz, FENCE_GATE, 0)

    # ── Interior grass paths (cobblestone cross) ──
    fill(ox+1,  oy+1, oz+15, ox+W-1, oy+1, oz+15, COBBLESTONE)   # east-west path
    fill(ox+15, oy+1, oz+1,  ox+15,  oy+1, oz+L-1, COBBLESTONE)  # north-south path

    # ── Irrigation channels (water strips between beds) ──
    # Horizontal channels
    for wz in [oz+5, oz+10, oz+20, oz+25]:
        fill(ox+1, oy+1, wz, ox+14, oy+1, wz, WATER)
        fill(ox+16, oy+1, wz, ox+W-1, oy+1, wz, WATER)

    # ── Crop beds — tilled farmland with fully grown crops ──
    # Northwest quadrant — wheat
    for row in [oz+2, oz+3, oz+4]:
        fill(ox+1, oy+1, row, ox+13, oy+1, row, FARMLAND)
        fill(ox+1, oy+2, row, ox+13, oy+2, row, CROPS_WHEAT, 7)
    # Northeast quadrant — carrots
    for row in [oz+2, oz+3, oz+4]:
        fill(ox+16, oy+1, row, ox+W-1, oy+1, row, FARMLAND)
        fill(ox+16, oy+2, row, ox+W-1, oy+2, row, CROPS_CARROT, 7)
    # Southwest quadrant — potatoes
    for row in [oz+17, oz+18, oz+19]:
        fill(ox+1, oy+1, row, ox+13, oy+1, row, FARMLAND)
        fill(ox+1, oy+2, row, ox+13, oy+2, row, CROPS_POTATO, 7)
    # More wheat rows (middle sections)
    for row in [oz+7, oz+8, oz+9]:
        fill(ox+1,  oy+1, row, ox+13,   oy+1, row, FARMLAND)
        fill(ox+1,  oy+2, row, ox+13,   oy+2, row, CROPS_WHEAT, 7)
        fill(ox+16, oy+1, row, ox+W-1,  oy+1, row, FARMLAND)
        fill(ox+16, oy+2, row, ox+W-1,  oy+2, row, CROPS_CARROT, 7)
    # Mixed rows in south half
    for row in [oz+21, oz+22, oz+23]:
        fill(ox+1,  oy+1, row, ox+13,  oy+1, row, FARMLAND)
        fill(ox+1,  oy+2, row, ox+13,  oy+2, row, CROPS_POTATO, 7)
        fill(ox+16, oy+1, row, ox+W-1, oy+1, row, FARMLAND)
        fill(ox+16, oy+2, row, ox+W-1, oy+2, row, CROPS_WHEAT, 7)

    # ── Melon patch (southeast corner) ──
    fill(ox+17, oy+1, oz+17, ox+W-2, oy+1, oz+L-2, FARMLAND)
    for mx in range(ox+17, ox+W-1, 3):
        for mz in range(oz+17, oz+L-1, 3):
            place(mx, oy+2, mz, MELON_BLOCK)

    # ── Pumpkin patch (southwest corner) ──
    for px in range(ox+2, ox+13, 3):
        for pz in range(oz+17, oz+L-1, 3):
            place(px, oy+2, pz, PUMPKIN)

    # ── Small oak trees at corners for atmosphere ──
    for tx, tz in [(ox+2, oz+L-3), (ox+W-3, oz+L-3)]:
        place(tx, oy+1, tz, LOG)
        place(tx, oy+2, tz, LOG)
        place(tx, oy+3, tz, LOG)
        fill(tx-1, oy+4, tz-1, tx+1, oy+4, tz+1, LEAVES)
        fill(tx-1, oy+3, tz-1, tx+1, oy+3, tz+1, LEAVES)
        place(tx, oy+5, tz, LEAVES)

    # ── Torch posts to prevent night spawning ──
    for tx, tz in [(ox+7, oz+12), (ox+22, oz+12),
                   (ox+7, oz+20), (ox+22, oz+20)]:
        place(tx, oy+1, tz, FENCE)
        place(tx, oy+2, tz, FENCE)
        place(tx, oy+3, tz, TORCH, 5)

    say("  Food Garden complete.")


# ─────────────────────────────────────────────
# FLOWER GARDEN
# ─────────────────────────────────────────────

def build_flower_garden(ox, oy, oz):
    """
    Ornamental flower garden with:
    - Patterned flower beds in four quadrants
    - Gravel and cobblestone decorative paths
    - Central fountain
    - Rose bushes (red wool hedges) along borders
    - Tall grass and ferns for texture
    - Benches beside paths
    - Fence enclosure with gate
    Layout: 28 wide × 28 long
    """
    say("Building Flower Garden...")
    W, L = 28, 28

    # ── Ground ──
    fill(ox, oy,   oz, ox+W, oy,   oz+L, GRASS)
    fill(ox, oy-1, oz, ox+W, oy-1, oz+L, DIRT)

    # ── Fence perimeter with gate ──
    fill(ox,   oy+1, oz,   ox+W, oy+1, oz,   FENCE)
    fill(ox,   oy+1, oz+L, ox+W, oy+1, oz+L, FENCE)
    fill(ox,   oy+1, oz,   ox,   oy+1, oz+L, FENCE)
    fill(ox+W, oy+1, oz,   ox+W, oy+1, oz+L, FENCE)
    # Gate on south side
    open_doorway(ox+13, oy+1, oz, width=2, height=2)
    place(ox+13, oy+1, oz, FENCE_GATE, 0)

    # ── Gravel cross-paths ──
    fill(ox+13, oy+1, oz+1, ox+15, oy+1, oz+L-1, GRAVEL)   # N-S
    fill(ox+1,  oy+1, oz+13, ox+W-1, oy+1, oz+15, GRAVEL)  # E-W

    # ── Central fountain ──
    cx, cz = ox+14, oz+14
    fill(cx-2, oy+1, cz-2, cx+2, oy+1, cz+2, STONE_BRICK)
    fill(cx-1, oy+1, cz-1, cx+1, oy+1, cz+1, WATER)
    place(cx, oy+2, cz, STONE_BRICK)
    place(cx, oy+3, cz, WATER)
    # Lily pads around fountain
    for lx, lz in [(cx-1,cz-1),(cx+1,cz-1),(cx-1,cz+1),(cx+1,cz+1)]:
        place(lx, oy+2, lz, LILY_PAD)

    # ── NW quadrant — red flowers (poppies) ──
    for fx in range(ox+2, ox+12, 2):
        for fz in range(oz+2, oz+12, 2):
            place(fx, oy+2, fz, RED_FLOWER)

    # ── NE quadrant — yellow flowers (dandelions) ──
    for fx in range(ox+16, ox+W-1, 2):
        for fz in range(oz+2, oz+12, 2):
            place(fx, oy+2, fz, YELLOW_FLOWER)

    # ── SW quadrant — mixed flowers ──
    for fx in range(ox+2, ox+12):
        for fz in range(oz+16, oz+W-1):
            if (fx + fz) % 2 == 0:
                place(fx, oy+2, fz, RED_FLOWER)
            else:
                place(fx, oy+2, fz, YELLOW_FLOWER)

    # ── SE quadrant — tall grass and ferns for wild look ──
    for fx in range(ox+16, ox+W-1, 2):
        for fz in range(oz+16, oz+W-1, 2):
            place(fx,   oy+2, fz,   TALL_GRASS, 1)
            place(fx+1, oy+2, fz,   TALL_GRASS, 2)
            place(fx,   oy+2, fz+1, YELLOW_FLOWER)

    # ── Rose hedge border (red wool) along fence inside ──
    for i in range(1, W, 2):
        place(ox+i, oy+2, oz+1,   WOOL, 14)   # red
        place(ox+i, oy+2, oz+L-1, WOOL, 14)
    for i in range(1, L, 2):
        place(ox+1,   oy+2, oz+i, WOOL, 14)
        place(ox+W-1, oy+2, oz+i, WOOL, 14)

    # ── Stone benches along main path ──
    for bz in [oz+5, oz+10, oz+18, oz+23]:
        place(ox+11, oy+2, bz, STONE_SLAB)
        place(ox+12, oy+2, bz, STONE_SLAB)
        place(ox+16, oy+2, bz, STONE_SLAB)
        place(ox+17, oy+2, bz, STONE_SLAB)

    # ── Corner oak trees ──
    for tx, tz in [(ox+3, oz+3), (ox+W-4, oz+3),
                   (ox+3, oz+L-4), (ox+W-4, oz+L-4)]:
        place(tx, oy+1, tz, LOG)
        place(tx, oy+2, tz, LOG)
        place(tx, oy+3, tz, LOG)
        fill(tx-1, oy+4, tz-1, tx+1, oy+4, tz+1, LEAVES)
        place(tx, oy+5, tz, LEAVES)

    say("  Flower Garden complete.")


# ─────────────────────────────────────────────
# KITCHEN
# ─────────────────────────────────────────────

def build_kitchen(ox, oy, oz):
    """
    Castle kitchen off the Great Hall:
    - Stone brick walls, oak plank floor
    - Row of lit furnaces along back wall (cooking stations)
    - Stone double-slab counters (prep surfaces)
    - Chests for food storage
    - Cauldrons (soup pots)
    - Barrels of water
    - Windows for ventilation
    - Door connecting to Great Hall
    Layout: 18 wide × 16 long
    """
    say("Building Kitchen...")
    W, H, L = 18, 6, 16
    x1, y1, z1 = ox, oy, oz
    x2, y2, z2 = ox+W, oy+H, oz+L

    hollow_box(x1, y1, z1, x2, y2, z2, STONE_BRICK)
    clear_interior(x1, y1, z1, x2, y2, z2)

    # ── Oak plank floor ──
    fill(x1+1, y1+1, z1+1, x2-1, y1+1, z2-1, WOOD_PLANK, 0)

    # ── Door connecting to Great Hall (east wall) ──
    open_doorway(ox+W, oy+2, oz+7, width=1, height=2)
    wooden_door(ox+W-1, oy+2, oz+7)

    # ── Back wall cooking station — row of lit furnaces ──
    # Furnaces face south (data=3), line the north wall
    for fx in range(ox+2, ox+W-1, 2):
        place(fx, oy+2, oz+1, FURNACE_LIT, 3)
        # Stone slab counter in front of each furnace
        place(fx, oy+3, oz+1, STONE_SLAB, 5)

    # ── Stone double-slab prep counters ──
    fill(ox+2, oy+2, oz+3, ox+W-2, oy+2, oz+3, DOUBLE_SLAB)   # counter row 1
    fill(ox+2, oy+2, oz+5, ox+W-2, oy+2, oz+5, DOUBLE_SLAB)   # counter row 2

    # ── Cauldrons (soup/potion pots) ──
    for cx in [ox+4, ox+9, ox+14]:
        place(cx, oy+2, oz+7, CAULDRON)
        # Fire under cauldron
        place(cx, oy+1, oz+7, FIRE)

    # ── Chest storage wall (south wall) ──
    for sx in range(ox+2, ox+W-1, 2):
        place(sx, oy+2, oz+L-2, CHEST)
        place(sx, oy+3, oz+L-2, CHEST)   # double-stacked chests

    # ── Crafting table and barrel area ──
    place(ox+2,   oy+2, oz+10, CRAFTING_TABLE)
    place(ox+3,   oy+2, oz+10, CRAFTING_TABLE)
    # Water barrels (cauldrons filled = water storage)
    place(ox+W-3, oy+2, oz+10, CAULDRON)
    place(ox+W-4, oy+2, oz+10, CAULDRON)

    # ── Windows on long walls for ventilation ──
    windows_on_xwall(x1, oy+3, oz, oz+L, step=4)
    windows_on_xwall(x2, oy+3, oz, oz+L, step=4)

    # ── Lighting — kitchens need to be very bright ──
    light_room(x1, y1, z1, x2, y2, z2)
    # Extra glowstone above cooking area for warmth feel
    fill(ox+2, oy+H-1, oz+1, ox+W-2, oy+H-1, oz+2, GLOWSTONE)

    say("  Kitchen complete.")


# ─────────────────────────────────────────────
# CRAFTING ROOM
# ─────────────────────────────────────────────

def build_crafting_room(ox, oy, oz):
    """
    Crafting room off the Great Hall:
    - Multiple crafting tables for players
    - Anvils for tool repair
    - Enchanting table with bookshelf surround
    - Chest storage for materials
    - Furnaces for smelting
    - Oak plank floor, rug, windows, door
    Layout: 16 wide × 16 long
    """
    say("Building Crafting Room...")
    W, H, L = 16, 6, 16
    x1, y1, z1 = ox, oy, oz
    x2, y2, z2 = ox+W, oy+H, oz+L

    hollow_box(x1, y1, z1, x2, y2, z2, STONE_BRICK)
    clear_interior(x1, y1, z1, x2, y2, z2)

    # ── Oak plank floor ──
    fill(x1+1, y1+1, z1+1, x2-1, y1+1, z2-1, WOOD_PLANK, 0)

    # ── Door connecting to Great Hall (west wall) ──
    open_doorway(ox, oy+2, oz+7, width=1, height=2)
    wooden_door(ox+1, oy+2, oz+7)

    # ── Crafting station — row of crafting tables ──
    for cx in [ox+3, ox+6, ox+9, ox+12]:
        place(cx, oy+2, oz+4, CRAFTING_TABLE)
        # Chest above as storage nook
        place(cx, oy+3, oz+4, CHEST)

    # ── Smelting station — furnaces along east wall ──
    for fz in [oz+3, oz+6, oz+9, oz+12]:
        place(ox+W-2, oy+2, fz, FURNACE_LIT, 4)    # faces west

    # ── Anvil repair stations ──
    place(ox+3,  oy+2, oz+11, ANVIL)
    place(ox+6,  oy+2, oz+11, ANVIL)

    # ── Enchanting corner (NW) — table surrounded by bookshelves ──
    place(ox+3,  oy+2, oz+13, ENCHANT_TABLE)
    # Bookshelf ring around enchanting table (required for max enchants)
    fill(ox+2, oy+2, oz+12, ox+5, oy+2, oz+12, BOOKSHELF)  # south row
    fill(ox+2, oy+2, oz+14, ox+5, oy+2, oz+14, BOOKSHELF)  # north row
    fill(ox+2, oy+2, oz+12, ox+2, oy+2, oz+14, BOOKSHELF)  # west column
    fill(ox+5, oy+2, oz+12, ox+5, oy+2, oz+14, BOOKSHELF)  # east column
    # Second tier of bookshelves (enchanting needs 2 high)
    fill(ox+2, oy+3, oz+12, ox+5, oy+3, oz+12, BOOKSHELF)
    fill(ox+2, oy+3, oz+14, ox+5, oy+3, oz+14, BOOKSHELF)
    fill(ox+2, oy+3, oz+12, ox+2, oy+3, oz+14, BOOKSHELF)
    fill(ox+5, oy+3, oz+12, ox+5, oy+3, oz+14, BOOKSHELF)

    # ── Material chest storage wall (north wall) ──
    for sx in range(ox+3, ox+W-2, 2):
        place(sx, oy+2, oz+1, CHEST)
        place(sx, oy+3, oz+1, CHEST)

    # ── Decorative rug ──
    rug(ox+3, oy+2, oz+3, 10, 10, 5)   # lime green rug

    # ── Windows ──
    windows_on_xwall(x1, oy+3, oz, oz+L, step=5)
    windows_on_zwall(z2, oy+3, ox, ox+W, step=5)

    # ── Lighting ──
    light_room(x1, y1, z1, x2, y2, z2)

    say("  Crafting Room complete.")


# ─────────────────────────────────────────────
# PLAYER TARGETING
# ─────────────────────────────────────────────

def get_target_pos():
    if _target_name is None:
        return mc.player.getTilePos()
    try:
        entity_ids = mc.getPlayerEntityIds()
    except Exception:
        entity_ids = []
    for eid in entity_ids:
        try:
            name = mc.entity.getName(eid)
            if name.lower() == _target_name.lower():
                pos = mc.entity.getTilePos(eid)
                say(f"Found player '{name}' at ({pos.x},{pos.y},{pos.z})")
                return pos
        except Exception:
            pass
    say(f"WARNING: Could not find '{_target_name}' — building around you.")
    return mc.player.getTilePos()

def teleport_target(x, y, z):
    if _target_name is None:
        mc.player.setTilePos(x, y, z)
        return
    try:
        for eid in mc.getPlayerEntityIds():
            try:
                if mc.entity.getName(eid).lower() == _target_name.lower():
                    mc.entity.setTilePos(eid, x, y, z)
                    return
            except Exception:
                pass
    except Exception:
        pass
    mc.player.setTilePos(x, y, z)

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def build_hogwarts_castle(player=None, origin=None):
    """
    Main entry point — compatible with both CLI and direct script use.

    Args:
        player: optional player name string (overrides _target_name from argv)
        origin: optional (x, y, z) tuple — skips position lookup entirely
    """
    global _target_name
    if player is not None:
        _target_name = player

    if origin is not None:
        ox, oy, oz = origin
    else:
        pos = get_target_pos()
        ox, oy, oz = pos.x + 5, pos.y, pos.z + 5

    who = f"'{_target_name}'" if _target_name else "you"
    say("=" * 50)
    say(f"Building Hogwarts Castle around {who}...")
    say(f"Origin: ({ox},{oy},{oz})  Server: {_server_ip}")
    say("Please wait — this takes 1-2 minutes...")
    say("=" * 50)

    # Clear build area — expanded to fit gardens outside walls
    say("Clearing area...")
    fill(ox-5, oy-5, oz-5, ox+160, oy+55, oz+160, AIR)
    fill(ox-5, oy-1, oz-5, ox+160, oy-1,  oz+160, GRASS)
    fill(ox-5, oy-4, oz-5, ox+160, oy-2,  oz+160, DIRT)

    build_outer_walls(ox, oy, oz, 110, 100, H=8)
    build_courtyard(ox+5, oy, oz+5, 44, 44)

    build_great_hall(ox+36, oy, oz+22)
    build_dungeon(ox+36, oy-7, oz+22)

    # Staircase: dungeon → ground floor
    staircase_run(ox+37, oy-6, oz+24, direction='x')

    build_library(ox+70, oy+10, oz+22)

    # ── Kitchen — east side of Great Hall ──
    say("Building Kitchen...")
    build_kitchen(ox+64, oy, oz+22)
    # Open connecting doorway from Great Hall east wall into Kitchen
    open_doorway(ox+62, oy+2, oz+28, width=1, height=2)

    # ── Crafting Room — west side of Great Hall ──
    say("Building Crafting Room...")
    build_crafting_room(ox+18, oy, oz+26)
    # Open connecting doorway from Great Hall west wall into Crafting Room
    open_doorway(ox+36, oy+2, oz+30, width=1, height=2)

    say("Building corridors...")
    build_corridor(ox+64, oy,    oz+24, 36, axis='x')   # ground east
    build_corridor(ox+64, oy+10, oz+24, 36, axis='x')   # upper east
    build_corridor(ox+42, oy,    oz+65, 38, axis='z')   # south wing

    say("Building staircases...")
    staircase_run(ox+65, oy+1, oz+26, direction='x')    # ground→upper

    say("Building classrooms...")
    build_classroom(ox+8,  oy, oz+70, colour=14)   # Gryffindor
    build_classroom(ox+29, oy, oz+70, colour=11)   # Ravenclaw
    build_classroom(ox+50, oy, oz+70, colour=13)   # Slytherin
    build_classroom(ox+71, oy, oz+70, colour=4)    # Hufflepuff

    say("Building towers...")
    build_tower(ox+3,   oy, oz+3,    height=24, radius=4)
    build_tower(ox+107, oy, oz+3,    height=24, radius=4)
    build_tower(ox+3,   oy, oz+97,   height=24, radius=4)
    build_tower(ox+107, oy, oz+97,   height=24, radius=4)
    build_astronomy_tower(ox+55, oy, oz+3)

    # ── Gardens — outside east wall of castle ──
    say("Building Gardens...")
    build_food_garden(ox+115, oy, oz+10)
    build_flower_garden(ox+115, oy, oz+48)

    say("=" * 50)
    say("Hogwarts Castle complete!")
    say("Great Hall    → centre ground floor")
    say("Kitchen       → east of Great Hall")
    say("Crafting Room → west of Great Hall")
    say("Dungeon       → below Great Hall (staircase)")
    say("Library       → east wing upper floor")
    say("Classrooms    → south wing (4 houses)")
    say("Towers        → 4 corners + Astronomy")
    say("Food Garden   → outside east wall")
    say("Flower Garden → outside east wall (south)")
    say("=" * 50)

    teleport_target(ox+27, oy+2, oz+27)


if __name__ == "__main__":
    build_hogwarts_castle()
