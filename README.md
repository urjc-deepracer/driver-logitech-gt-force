# 🏎️ Logitech Driving Force GT - Remote Driver

[![C++](https://img.shields.io/badge/C++-17-00599C?style=for-the-badge&logo=c%2B%2B)](https://isocpp.org/)
[![Status](https://img.shields.io/badge/Status-Stable-success?style=for-the-badge)]()
[![Hardware](https://img.shields.io/badge/Hardware-Logitech_GT-blue?style=for-the-badge)](https://www.pcgamingwiki.com/wiki/Controller:Logitech_Driving_Force_GT)

Remote driver for the **Logitech Force GT racing wheel**. This driver allows you to send steering, throttle, and brake inputs from a local machine to a remote server where a simulator (e.g., CARLA) is running.

> [!TIP]
> For best performance, ensure that the network latency between the local and remote machines is low (ideally under **5 ms**).

---

## 🛠️ Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/urjc-deepracer/driver-logitech-gt-force
cd driver-logitech-gt-force
mkdir build && cd build
cmake ..
make -j4
```

## 🚀 Running

The driver uses a client-server communication scheme to bypass physical access limitations.

### 📍 ControllerSense (Local Client)
Run **`controller_sense`** on the machine where the steering wheel is physically connected.

```bash
./controller_sense --ip <remote_ip_address> --port <port>
```
[!NOTE] By default, the driver looks for the controller at:
```
/dev/input/by-id/usb-046d_Driving_Force_GT-event-joystick
```

### 🖥️ ControllerReceiver (Remote Server)

Run controller_receiver on the remote host where the control messages should arrive.
```bash
./controller_receiver --port <port>
```
You also can find a controller_receiver python version into python folder of the project.


## 🎮 Integration into CARLA Simulator

This driver/proxy enables you to control a vehicle in the **CARLA simulator (v0.9.15)**. This is particularly useful when the simulator is running on a remote high-end GPU server.

### 1. Run Teleoperation Script
Navigate to the python folder and execute:
```bash
cd python
python3 ./carla_teleop_controller.py --port <port>
```


Once the script is running, you’ll see a window displaying the control interface. Sliders for both throttle and brake will appear in the top-left corner, providing very useful feedback as you use the pedals.

![alt text](docs/screenshot.png)

Then, execute the ControllerSensor on the local machine where the steering wheel or controller is physically connected, as described in the previous section. The connection will be stablished and you will be able to drive the vehicle. 



### 2. Integration into CARLA Simulator


This driver/proxy enables you to control a vehicle in the CARLA simulator (v0.9.15), particularly useful when the simulator is running on a remote host with a GPU and you don’t have physical access to it.


First, navigate to the python folder and run the teleoperation script:

```bash
cd python
python3 ./carla_teleop_controller.py --port <port>
```

Once the script is running, you’ll see a window displaying the control interface. Sliders for both throttle and brake will appear in the top-left corner, providing very useful feedback as you use the pedals.


![alt text](docs/screenshot.png)



Then, execute the ControllerSensor on the local machine where the steering wheel or controller is physically connected, as described in the previous section. The connection will be stablished and you will be able to drive the vehicle. 
