# driver-logitech-gt-force


Remote driver for [Logitech Force GT racing wheel](https://www.pcgamingwiki.com/wiki/Controller:Logitech_Driving_Force_GT). This driver allows you to send steering, throttle, and brake inputs from a local machine to a remote server where a simulator (e.g., CARLA) is running.

For best performance, ensure that the network latency between the local and remote machines is low (ideally under 5 ms).

## Getting started

Clone the repository

```
git clone https://github.com/urjc-deepracer/driver-logitech-gt-force
```
Compile the project:

```
cd driver-logitech-gt-force
mkdir build
cmake ../
make -j4
```

## Running


### ControllerSense

Run controller_sense in the host where the controller/wheel is connected. It works as a client in the communication scheme.
```
./controller_sense 
Usage: ./controller_sense --ip <ip_address> --port <port>
```

By default, the controller should be located at:
```
"/dev/input/by-id/usb-046d_Driving_Force_GT-event-joystick";
```


### ControllerReceiver

Run controller_receiver in the second host, where all control messages arrive.

```
./controller_receiver 
Usage: ./controller_receiver --port <port>
```

You also can find a controller_receiver python version into python folder of the project.


## Integration into CARLA Simulator

This driver/proxy enables you to control a vehicle in the CARLA simulator (v0.9.15), particularly useful when the simulator is running on a remote host with a GPU and you don’t have physical access to it.

First, navigate to the python folder and run the teleoperation script:
```
cd python
python3 ./carla_teleop_controller.py --port <port>
```

Once the script is running, you’ll see a window displaying the control interface. Sliders for both throttle and brake will appear in the top-left corner, providing very useful feedback as you use the pedals.

![alt text](docs/screenshot.png)


Then, execute the ControllerSensor on the local machine where the steering wheel or controller is physically connected, as described in the previous section. The connection will be stablished and you will be able to drive the vehicle.