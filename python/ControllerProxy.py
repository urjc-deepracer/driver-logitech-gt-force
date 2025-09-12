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

import socket
import struct
import argparse
import threading

class ControllerReceiver:    
    """
    Server listens for DataPacket structure and call the specified user callback    

    DataPacket format (big-endian):
      - int32_t tv_sec   (4 bytes)
      - int32_t tv_usec  (4 bytes)
      - int32_t code     (4 bytes)
      - Padding of 4 bytes (to align the double
      - double value     (8 bytes)
    Total: 24 bytes.
    """
    def __init__(self, port, callback):
        """
        Init ControllerReceiver
        :param port: Port to listen on.
        :param callback: Function to call with each received DataPacket.
                         Invoked as callback(tv_sec, tv_usec, code, value).
        """
        self.port = port
        self.callback = callback
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_sock.bind(('0.0.0.0', self.port))
        self.server_sock.listen(5)
        print("Server listening on port", self.port)
        self.running = True

    def recv_all(self, sock, length):
        """ Recive 'length' bytes from the socket. """
        data = b''
        while len(data) < length:
            packet = sock.recv(length - len(data))
            if not packet:
                return None
            data += packet
        return data

    def handle_client(self, client_sock):
        """Receive DataPacket from the client and call the callback."""
        packet_size = 24  # 4+4+4+4 (padding) + 8 = 24 bytes
        while True:
            data = self.recv_all(client_sock, packet_size)
            if data is None:
                print("Client disconnected.")
                break

            try:
                # Unpack using the format: three integers, 4 bytes of padding, and a double.
                tv_sec, tv_usec, code, value = struct.unpack("!iii4xd", data)
            except struct.error as e:
                print("Error unpacking data:", e)
                break

            # Call the callback with the received data.
            self.callback(tv_sec, tv_usec, code, value)

    def run_server(self):
        """Main loop that accepts incoming connections and processes them."""

        #TODO: Double check to only have one client at the same time.
        while self.running:
            try:
                client_sock, addr = self.server_sock.accept()
            except OSError:
                break 

            
            print("Accepted connection from", addr)
            
            self.handle_client(client_sock)
            client_sock.close()

    def start(self):
        """Start the server in a separate thread."""
        self.thread = threading.Thread(target=self.run_server, daemon=True)
        self.thread.start()
        print("Server thread started.")

    def stop(self):
        """Stop the server by closing the socket and waiting for the thread to finish."""
        self.running = False
        self.server_sock.close()
        self.thread.join()
        print("Server stopped.")