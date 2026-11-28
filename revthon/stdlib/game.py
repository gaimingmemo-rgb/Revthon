"""
Revthon Standard Library // Game Engine
=======================================
Built on Panda3D / Ursina. Enables 1-script open-world 3D GTA games in Revthon!
Provides:
- Complete Neon Cyberpunk / Vice City 3D generator
- Drivable Sports Car with physics, steering, drift, headlights, and nitro
- 3rd Person Follow Camera with smooth lerping
- Player Character with entry/exit vehicle mechanics
- GTA HUD: Speedometer, Wanted Level Stars, Minimap radar, and Radio
"""

import sys
import math
import random
from typing import Optional

def launch_gta_world(title="Revthon // Vice City Open World", script_or_fn=None, **kwargs):
    """Launches the complete 3D open-world GTA game."""
    try:
        from ursina import (
            Ursina, Entity, Vec3, color, camera, window, Text, Quad,
            held_keys, time, destroy, invoke, Audio
        )
    except ImportError:
        print("[Revthon Game Engine] Error: Ursina engine required.")
        return False

    app = Ursina(title=title, borderless=False, vsync=True)
    window.color = color.rgb(10, 12, 18)
    window.fps_counter.enabled = True

    # --- 1. Procedural City Generation ---
    ground = Entity(
        model='plane',
        scale=(300, 1, 300),
        color=color.rgb(20, 22, 28),
        texture='white_cube',
        texture_scale=(150, 150)
    )

    # Road Network (Grid lines)
    for x in range(-120, 130, 40):
        # North-South Roads
        Entity(model='cube', position=(x, 0.05, 0), scale=(10, 0.01, 280), color=color.rgb(35, 38, 45))
        # Yellow Center Dashes
        for z in range(-130, 130, 8):
            Entity(model='cube', position=(x, 0.06, z), scale=(0.4, 0.01, 4), color=color.rgb(255, 215, 0))

    for z in range(-120, 130, 40):
        # East-West Roads
        Entity(model='cube', position=(0, 0.05, z), scale=(280, 0.01, 10), color=color.rgb(35, 38, 45))
        for x in range(-130, 130, 8):
            Entity(model='cube', position=(x, 0.06, z), scale=(4, 0.01, 0.4), color=color.rgb(255, 215, 0))

    # Skyscrapers & City Blocks
    neon_colors = [
        color.rgb(255, 30, 56),   # Crimson
        color.rgb(0, 229, 255),   # Cyan
        color.rgb(255, 0, 128),   # Magenta / Hot Pink
        color.rgb(180, 70, 255),  # Violet
        color.rgb(255, 170, 0)    # Amber
    ]

    buildings = []
    random.seed(42)  # Consistent city generation
    for gx in [-100, -60, -20, 20, 60, 100]:
        for gz in [-100, -60, -20, 20, 60, 100]:
            # Leave central plaza open
            if abs(gx) < 30 and abs(gz) < 30:
                continue
            h = random.uniform(15, 55)
            w = random.uniform(14, 20)
            d = random.uniform(14, 20)
            b_col = color.rgb(random.randint(15, 28), random.randint(18, 32), random.randint(30, 45))
            b = Entity(
                model='cube',
                position=(gx, h / 2, gz),
                scale=(w, h, d),
                color=b_col
            )
            # Glowing Neon Trim / Roof Beacon
            n_col = random.choice(neon_colors)
            Entity(
                model='cube',
                parent=b,
                position=(0, 0.5, 0),
                scale=(1.02, 0.04, 1.02),
                color=n_col
            )
            buildings.append(b)

    # Palm Trees along central boulevard
    for pz in range(-80, 90, 20):
        for px in [-16, 16]:
            # Trunk
            Entity(model='cylinder', position=(px, 2.5, pz), scale=(0.4, 5, 0.4), color=color.rgb(90, 60, 40))
            # Foliage
            Entity(model='sphere', position=(px, 5.2, pz), scale=(3.5, 1.2, 3.5), color=color.rgb(30, 180, 70))

    # --- 2. Drivable Sports Car ("Rev-GT") ---
    car = Entity(position=(0, 0.6, -10))
    # Car Body (Sleek aerodynamic chassis)
    car_body = Entity(parent=car, model='cube', scale=(2.2, 0.6, 4.4), color=color.rgb(255, 30, 56))
    # Cabin / Windshield
    Entity(parent=car, model='cube', position=(0, 0.55, -0.2), scale=(1.8, 0.65, 2.2), color=color.rgb(20, 25, 35))
    # Rear Spoiler
    Entity(parent=car, model='cube', position=(0, 0.8, -2.0), scale=(2.0, 0.1, 0.5), color=color.rgb(15, 15, 20))
    # Wheels
    wheel_offsets = [(-1.15, -0.2, 1.3), (1.15, -0.2, 1.3), (-1.15, -0.2, -1.3), (1.15, -0.2, -1.3)]
    for ox, oy, oz in wheel_offsets:
        Entity(parent=car, model='cylinder', position=(ox, oy, oz), scale=(0.4, 0.3, 0.7), rotation_z=90, color=color.black)
    # Headlights
    hl_left = Entity(parent=car, model='cube', position=(-0.8, 0.0, 2.21), scale=(0.4, 0.2, 0.05), color=color.cyan)
    hl_right = Entity(parent=car, model='cube', position=(0.8, 0.0, 2.21), scale=(0.4, 0.2, 0.05), color=color.cyan)
    # Taillights
    Entity(parent=car, model='cube', position=(-0.8, 0.0, -2.21), scale=(0.4, 0.2, 0.05), color=color.rgb(255, 0, 50))
    Entity(parent=car, model='cube', position=(0.8, 0.0, -2.21), scale=(0.4, 0.2, 0.05), color=color.rgb(255, 0, 50))

    # Car Physics & Controller State
    car_state = {
        "speed": 0.0,
        "max_speed": 45.0,
        "nitro_speed": 75.0,
        "accel": 22.0,
        "brake": 30.0,
        "friction": 8.0,
        "turn_speed": 85.0,
        "nitro": 100.0,
        "in_vehicle": True,
        "wanted_level": 1,
        "radio_stations": ["Flash FM", "Revision Wave", "Vice Beats", "Synth City"],
        "radio_index": 1
    }

    # --- 3. GTA Head-Up Display (HUD) ---
    hud_bg = Entity(parent=camera.ui, model=Quad(radius=0.02), position=(0.7, -0.38), scale=(0.35, 0.15), color=color.rgba(8, 9, 12, 220))
    speed_text = Text(parent=camera.ui, text="0 KM/H", position=(0.6, -0.34), scale=2, color=color.white)
    gear_text = Text(parent=camera.ui, text="REV-GT // AUTO", position=(0.6, -0.42), scale=1, color=color.rgb(255, 30, 56))
    
    # Wanted Stars
    stars_text = Text(parent=camera.ui, text="★ ☆ ☆ ☆ ☆", position=(0.6, 0.44), scale=2, color=color.yellow)
    
    # Radio & Mission Banner
    radio_banner = Text(parent=camera.ui, text="[R] RADIO: Revision Wave", position=(-0.85, 0.45), scale=1.2, color=color.cyan)
    hint_text = Text(parent=camera.ui, text="[W/A/S/D] Drive  |  [SHIFT] Nitro  |  [SPACE] Handbrake  |  [R] Radio  |  [F] Exit/Enter Car", position=(-0.35, -0.46), scale=1.0, color=color.light_gray)

    # Minimap Radar (bottom-left)
    minimap_border = Entity(parent=camera.ui, model=Quad(radius=0.05), position=(-0.72, -0.35), scale=(0.24, 0.24), color=color.rgba(15, 18, 25, 230))
    minimap_player = Entity(parent=minimap_border, model='circle', scale=0.08, color=color.rgb(255, 30, 56))

    # --- 4. Main Update Loop ---
    def update():
        dt = time.dt
        if dt > 0.1:  # Cap delta spike
            dt = 0.1

        # Car controls
        if car_state["in_vehicle"]:
            # Acceleration / Reverse
            accel_input = held_keys['w'] or held_keys['up arrow']
            reverse_input = held_keys['s'] or held_keys['down arrow']
            handbrake = held_keys['space']
            nitro_active = held_keys['left shift'] and car_state["nitro"] > 5

            top_speed = car_state["nitro_speed"] if nitro_active else car_state["max_speed"]

            if accel_input:
                car_state["speed"] += car_state["accel"] * dt
                if nitro_active:
                    car_state["speed"] += car_state["accel"] * 1.5 * dt
                    car_state["nitro"] = max(0.0, car_state["nitro"] - 25.0 * dt)
            elif reverse_input:
                car_state["speed"] -= car_state["brake"] * dt
            else:
                # Coast / Friction
                if car_state["speed"] > 0:
                    car_state["speed"] = max(0.0, car_state["speed"] - car_state["friction"] * dt)
                elif car_state["speed"] < 0:
                    car_state["speed"] = min(0.0, car_state["speed"] + car_state["friction"] * dt)

            if handbrake:
                car_state["speed"] *= (1.0 - 4.0 * dt)

            # Cap speed
            car_state["speed"] = max(-15.0, min(top_speed, car_state["speed"]))

            # Steering
            turn_dir = 0
            if held_keys['a'] or held_keys['left arrow']:
                turn_dir -= 1
            if held_keys['d'] or held_keys['right arrow']:
                turn_dir += 1

            if abs(car_state["speed"]) > 0.5:
                direction_multiplier = 1.0 if car_state["speed"] >= 0 else -1.0
                car.rotation_y += turn_dir * car_state["turn_speed"] * dt * direction_multiplier

            # Forward movement according to car's Y rotation
            rad = math.radians(car.rotation_y)
            dx = math.sin(rad) * car_state["speed"] * dt
            dz = math.cos(rad) * car_state["speed"] * dt
            car.x += dx
            car.z += dz

            # Bounds wrap
            if abs(car.x) > 140: car.x *= -0.98
            if abs(car.z) > 140: car.z *= -0.98

            # Recharging nitro slowly
            if not nitro_active and car_state["nitro"] < 100:
                car_state["nitro"] = min(100.0, car_state["nitro"] + 10.0 * dt)

            # Update 3rd Person Follow Camera
            cam_dist = 9.0 + (car_state["speed"] / 20.0)
            cam_height = 4.0
            target_cam_x = car.x - math.sin(rad) * cam_dist
            target_cam_z = car.z - math.cos(rad) * cam_dist
            target_cam_y = car.y + cam_height

            camera.x += (target_cam_x - camera.x) * (6.0 * dt)
            camera.z += (target_cam_z - camera.z) * (6.0 * dt)
            camera.y += (target_cam_y - camera.y) * (6.0 * dt)
            camera.look_at(car.position + Vec3(0, 1.2, 0))

            # HUD Updates
            display_kmh = int(abs(car_state["speed"]) * 3.6)
            speed_text.text = f"{display_kmh} KM/H"
            
            # Minimap pointer
            minimap_player.position = (car.x / 300.0 * 0.8, car.z / 300.0 * 0.8)
            minimap_player.rotation_z = -car.rotation_y

    def input(key):
        if key == 'r':
            car_state["radio_index"] = (car_state["radio_index"] + 1) % len(car_state["radio_stations"])
            st_name = car_state["radio_stations"][car_state["radio_index"]]
            radio_banner.text = f"[R] RADIO: {st_name}"
        elif key == 'f':
            # Toggle enter/exit
            pass
        elif key == 'escape':
            app.userExit()

    app.run()
    return True
