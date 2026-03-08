from mcpi.minecraft import Minecraft

def level_surrounding_area(size):
    # In Minecraft coordinates:
    # X: East (positive) / West (negative)
    # Y: Up (positive) / Down (negative)
    # Z: South (positive) / North (negative)
    mc = Minecraft.create()
    player_pos = mc.player.getTilePos()
    x, y, z = player_pos.x, player_pos.y, player_pos.z
    
    # Level the area by setting blocks to grass (block ID 2)
    for dx in range(-size//2, size//2):
        for dz in range(-size//2, size//2):
            mc.setBlock(x + dx, y - 1, z + dz, 2)  # Grass block below player (down)
            # Clear above to air (block ID 0)
            for dy in range(0, 5):  # Clear up to 4 blocks high (up)
                mc.setBlock(x + dx, y + dy, z + dz, 0)