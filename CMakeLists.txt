cmake_minimum_required(VERSION 3.0)
project(GamepadReader C)

set(CMAKE_C_STANDARD 99)

add_executable(controller_sense src/controller_sense.c)

add_executable(controller_receiver src/controller_receiver.c)