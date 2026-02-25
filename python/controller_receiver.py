#
#
#  Copyright (C) URJC DeepRacer Team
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
import argparse
import time
import os
import fcntl

from ControllerProxy import ControllerReceiver


def main():
    
    parser = argparse.ArgumentParser(description="ControllerProxy")
    parser.add_argument('--port', type=int, required=True, help="Port to listen on")
    parser.add_argument('--pipe', type=str, required=False, help="Linux Pipe path to forward data", default=None)
    args = parser.parse_args()

    def data_callback(tv_sec, tv_usec, code, value):
        print("Received DataPacket:")
        print("  Timestamp: {}.{:06d}".format(tv_sec, tv_usec))
        print("  Code: {}".format(code))
        print("  Value: {}".format(value))

    server = ControllerReceiver(args.port, data_callback, args.pipe)
    server.start()

    try:
        while True:
            pass 
            time.sleep(0.001)
    except KeyboardInterrupt:
        print("Keyboard interrupt received, stopping server.")
        server.stop()
    


if __name__ == '__main__':
    main()
