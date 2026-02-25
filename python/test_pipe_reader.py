#!/usr/bin/env python3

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
#  Author : Roberto Calvo Palomino <roberto.calvo at urjc dot es>
#

import argparse
import os

def main():
    parser = argparse.ArgumentParser(description="Test reader for Linux data pipe")
    parser.add_argument('--pipe', type=str, required=True, help="Path to the named pipe")
    args = parser.parse_args()

    print(f"Waiting to read from {args.pipe}...")
    try:
        # Opens in blocking mode by default. Will wait if no writer.
        with open(args.pipe, 'r') as fifo:
            while True:
                line = fifo.readline()
                if not line:
                    break
                line = line.strip()
                if not line:
                    continue
                # Line format: timestamp,code,value
                parts = line.split(',')
                if len(parts) == 3:
                    print(f"Read OK -> Timestamp: {parts[0]}, Code: {parts[1]}, Value: {parts[2]}")
                else:
                    print(f"Invalid format: {line}")
    except KeyboardInterrupt:
        print("\nExiting.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
