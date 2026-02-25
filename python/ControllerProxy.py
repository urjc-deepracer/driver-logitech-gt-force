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
#  Author : Roberto Calvo Palomino <roberto.calvo at urjc dot es
#
#

import socket
import struct
import argparse
import threading
import os
import fcntl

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
    def __init__(self, port, callback, pipe=None):
        """
        Init ControllerReceiver
        :param port: Port to listen on.
        :param callback: Function to call with each received DataPacket.
                         Invoked as callback(tv_sec, tv_usec, code, value).
        :param pipe: Optional path to a Linux named pipe to forward data.
        """
        self.port = port
        self.callback = callback
        self.pipe = pipe
        self.pipe_fd = -1

        if self.pipe:
            if not os.path.exists(self.pipe):
                try:
                    os.mkfifo(self.pipe)
                except OSError as e:
                    print(f"Failed to create pipe: {e}")
            try:
                self.pipe_fd = os.open(self.pipe, os.O_RDWR | os.O_NONBLOCK)
                print(f"Pipe ready at {self.pipe}")
            except FileNotFoundError:
                print("Pipe error: file not found.")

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

            if self.pipe_fd >= 0:
                try:
                    msg = f"{tv_sec}.{tv_usec:06d},{code},{value}\n"
                    os.write(self.pipe_fd, msg.encode('ascii'))
                except BlockingIOError:
                    pass # Pipe buffer full, drop frame
                except Exception as e:
                    pass # Ignore other write errors

            # Call the callback with the received data if registered.
            if self.callback:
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
        
        # Unblock the accept loop by connecting to itself briefly
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect(('127.0.0.1', self.port))
            s.close()
        except:
            pass

        self.server_sock.close()
        if self.thread.is_alive():
            self.thread.join()

        if self.pipe_fd >= 0:
            os.close(self.pipe_fd)
            self.pipe_fd = -1
        
        if self.pipe:
            try:
                os.unlink(self.pipe)
                print(f"Removed pipe {self.pipe}")
            except OSError as e:
                print(f"Error removing pipe: {e}")

        print("Server stopped.")