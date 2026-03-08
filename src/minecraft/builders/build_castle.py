from mcpi.minecraft import Minecraft

def build_small_castle():
    # In Minecraft coordinates:
    # X: East (positive) / West (negative)
    # Y: Up (positive) / Down (negative)
    # Z: South (positive) / North (negative)
    mc = Minecraft.create()
    player_pos = mc.player.getTilePos()
    # Position castle so the door is at the player's location (player ends up inside)
    x = player_pos.x - 2  # Door at x+2 relative to base
    y = player_pos.y
    z = player_pos.z
    
    # Simple castle: walls, tower, etc. using stone (block ID 1)
    # Base
    for dx in range(5):
        for dz in range(5):
            mc.setBlock(x + dx, y, z + dz, 1)
    
    # Walls
    height = 4
    for h in range(1, height + 1):
        for dx in range(5):
            mc.setBlock(x + dx, y + h, z, 1)  # Front wall (south)
            mc.setBlock(x + dx, y + h, z + 4, 1)  # Back wall (north)
        for dz in range(5):
            mc.setBlock(x, y + h, z + dz, 1)  # Left wall (west)
            mc.setBlock(x + 4, y + h, z + dz, 1)  # Right wall (east)
    
    # Tower at corner
    tower_height = 6
    for h in range(height + 1, tower_height + 1):
        mc.setBlock(x, y + h, z, 1)  # Tower at southwest corner
        mc.setBlock(x, y + h, z + 4, 1)  # Tower at northwest corner
        mc.setBlock(x + 4, y + h, z, 1)  # Tower at southeast corner
        mc.setBlock(x + 4, y + h, z + 4, 1)  # Tower at northeast corner
    
    # Door (air block)
    mc.setBlock(x + 2, y + 1, z, 0)  # Door on front wall
    mc.setBlock(x + 2, y + 2, z, 0)