#!/usr/bin/env python3

#
#
#  Copyright (C) Roberto Calvo Palomino
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program.  If not, see http://www.gnu.org/licenses/. 
#
#  Author : Roberto Calvo Palomino <roberto.calvo at urjc dot es
#
#
# 


import carla
import pygame
import argparse

import random
import numpy as np
import time
from ControllerProxy import ControllerReceiver

GAIA_CLASSES = {
    "void": {"idx": 0, "rgb": [0, 0, 0]},
    "dirt": {"idx": 29, "rgb": [108, 64, 20]},
    "grass": {"idx": 30, "rgb": [0, 102, 0]},
    "tree": {"idx": 31, "rgb": [0, 255, 0]},
    "water": {"idx": 32, "rgb": [0, 128, 255]},
    "sky": {"idx": 11, "rgb": [0, 0, 255]},
    "bush": {"idx": 33, "rgb": [255, 153, 204]},
    "rubble": {"idx": 34, "rgb": [110, 22, 138]},
}

GAIA_LUT = np.zeros((255, 3), dtype=np.uint8)
for k, v in GAIA_CLASSES.items():
    GAIA_LUT[v["idx"]] = v["rgb"]


control = carla.VehicleControl()

def draw_image(surface, image):
    array = np.frombuffer(image.raw_data, dtype=np.dtype("uint8"))
    array = np.reshape(array, (image.height, image.width, 4))
    array = array[:, :, :3]
    array = array[:, :, ::-1]
    surface.blit(pygame.surfarray.make_surface(array.swapaxes(0, 1)), (0, 0))


def draw_image_both(surface, image, position=(0, 0), blend=False, is_semantic=False):
    if is_semantic:
        array = np.ndarray(
            shape=(image.height, image.width, 4), dtype=np.uint8, buffer=image.raw_data
        )
        array = array[:, :, 2]  # R channel contains segmentation indices
        array = GAIA_LUT[array]
    else:
        array = np.frombuffer(image.raw_data, dtype=np.dtype("uint8"))
        array = np.reshape(array, (image.height, image.width, 4))
        array = array[:, :, :3]
        array = array[:, :, ::-1]

    array = np.rot90(array, k=-3)
    array = pygame.surfarray.make_surface(array)
    if blend:
        array.set_alpha(100)
    surface.blit(array, position)


def game_loop(controller_port):
    pygame.init()
    display_width = 1024
    display_height = 512
    display = pygame.display.set_mode(
        (display_width, display_height * 2), pygame.HWSURFACE | pygame.DOUBLEBUF
    )
    pygame.display.set_caption("CARLA - Teleoperate Vehicle")

    client = carla.Client("localhost", 3010)
    client.set_timeout(10.0)

    # Mapas
    available_maps = client.get_available_maps()
    print("Available Maps:", available_maps)
            
    map_name = "Town04"

    client.load_world(map_name)
    world = client.get_world()

    blueprint_library = world.get_blueprint_library()
    vehicle_bp = blueprint_library.find("vehicle.nissan.patrol")

    spawn_points = world.get_map().get_spawn_points()
    vehicle = world.spawn_actor(vehicle_bp, random.choice(spawn_points))

    # camera 1
    camera_bp = blueprint_library.find("sensor.camera.rgb")
    camera_bp.set_attribute("image_size_x", str(display_width))
    camera_bp.set_attribute("image_size_y", str(display_height))
    camera_transform = carla.Transform(carla.Location(x=1.5, z=1.9))
    camera_transform = carla.Transform(
        carla.Location(x=-5.5, z=3.5), carla.Rotation(pitch=-12)
    )
    camera = world.spawn_actor(camera_bp, camera_transform, attach_to=vehicle)

    # segmented camera
    blueprint_library = world.get_blueprint_library()
    seg_cam_bp = blueprint_library.find("sensor.camera.semantic_segmentation")
    seg_cam_bp.set_attribute("image_size_x", str(display_width))
    seg_cam_bp.set_attribute("image_size_y", str(display_height))
    seg_cam_bp.set_attribute("fov", "90")
    cam_transform = carla.Transform(
        carla.Location(x=-5.5, z=3.5), carla.Rotation(pitch=-12)
    )
    segmentation_camera = world.spawn_actor(
        seg_cam_bp, cam_transform, attach_to=vehicle
    )

    clock = pygame.time.Clock()

    def process_img2(image, position, is_semantic):

        draw_image_both(display, image, position=position, is_semantic=is_semantic)
    
        slider_width  = 150
        slider_height = 15
        margin        = 10

        x0 = margin
        y0 = margin
        x1 = margin
        y1 = y0 + slider_height + margin

        # Colors
        bg_color       = (50,  50,  50)   # background of the slider
        throttle_color = (  0, 200,   0)  # green
        brake_color    = (200,   0,   0)  # red
        text_color     = (255, 255, 255)

        # 3) Drawing background and sliders
        pygame.draw.rect(display, bg_color, (x0, y0, slider_width, slider_height))
        pygame.draw.rect(display, bg_color, (x1, y1, slider_width, slider_height))

        pygame.draw.rect(display, throttle_color,
                 (x0, y0, int(slider_width * control.throttle), slider_height))
        
        pygame.draw.rect(display, brake_color,
                 (x1, y1, int(slider_width * control.brake), slider_height))

        # Show speed 
        speed_mps = vehicle.get_velocity().length()
        speed_kmh = speed_mps * 3.6
        speed_text = f"Speed: {speed_kmh:.0f} km/h"
        font = pygame.font.SysFont("Arial", 20)
        speed_surface = font.render(speed_text, True, (255, 255, 255))

        display.blit(speed_surface, (position[0] + 10, position[1] + 60))

        # Show FPS
        fps = clock.get_fps()
        fps_text = f"FPS: {fps:.2f}"
        
        fps_surface = font.render(fps_text, True, (255, 255, 255))
        display.blit(fps_surface, (position[0] + 10, position[1] + 90))


    camera.listen(lambda image: process_img2(image, (0, 0), is_semantic=False))
    segmentation_camera.listen(lambda image: process_img2(image, (0, display_height), is_semantic=True))

    
    control.throttle = 0.
    control.brake = 0.
    control.steer = 0.

    def my_callback(tv_sec, tv_usec, code, value):

        global control

        print("Received DataPacket:")
        print("  Timestamp: {}.{:06d}".format(tv_sec, tv_usec))
        print("  Code: {}".format(code))
        print("  Value: {}".format(value))

        if (code==0):
            control.steer = value
        elif (code==1):
            control.throttle = value
        elif (code==2):
            control.brake = value


    server = ControllerReceiver(controller_port, my_callback)
    server.start()

    try:
        while True:
            pygame.event.pump()
                       
            vehicle.apply_control(control)

            pygame.display.flip()
            clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return

    finally:
        camera.destroy()
        vehicle.destroy()
        pygame.quit()


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="carla_teleop_controller")
    parser.add_argument('--port', type=int, required=True, help="Port to listen on for the controller")
    args = parser.parse_args()


    game_loop(args.port)
