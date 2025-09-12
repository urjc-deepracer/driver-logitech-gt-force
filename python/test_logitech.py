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


from evdev import InputDevice, categorize, ecodes
gamepad = InputDevice('/dev/input/by-id/usb-046d_Driving_Force_GT-event-joystick')  # Reemplaza eventX por el dispositivo correcto
for event in gamepad.read_loop():
    #print(event)
    if event.type == ecodes.EV_ABS:
        print(categorize(event))
        print(event)
