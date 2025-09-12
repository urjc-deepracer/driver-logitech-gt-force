/*
 *
 *  Copyright (C) Roberto Calvo Palomino
 *
 *  This program is free software: you can redistribute it and/or modify
 *  it under the terms of the GNU General Public License as published by
 *  the Free Software Foundation, either version 3 of the License, or
 *  (at your option) any later version.
 *
 *  This program is distributed in the hope that it will be useful,
 *  but WITHOUT ANY WARRANTY; without even the implied warranty of
 *  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *  GNU General Public License for more details.
 *
 *  You should have received a copy of the GNU General Public License
 *  along with this program.  If not, see http://www.gnu.org/licenses/. 
 *
 *  Author : Roberto Calvo Palomino <roberto.calvo at urjc dot es
 *
 */

 #include <stdio.h>
 #include <stdlib.h>
 #include <string.h>
 #include <errno.h>
 #include <unistd.h>
 #include <fcntl.h>
 #include <time.h>
 #include <getopt.h>
 #include <sys/socket.h>
 #include <arpa/inet.h>
 #include <netdb.h>
 #include <linux/input.h>
 
 #include "packet.h"
 
 
 // Function to create and connect a TCP socket
 int connect_to_server(const char *ip, int port) {
     int sockfd;
     struct sockaddr_in server_addr;
 
     // Create socket
     if ((sockfd = socket(AF_INET, SOCK_STREAM, 0)) < 0) {
         perror("socket creation failed");
         return -1;
     }
 
     // Setup server address struct
     memset(&server_addr, 0, sizeof(server_addr));
     server_addr.sin_family = AF_INET;
     server_addr.sin_port = htons(port);
     
     // Convert IP address from text to binary form
     if (inet_pton(AF_INET, ip, &server_addr.sin_addr) <= 0) {
         perror("Invalid address/ Address not supported");
         close(sockfd);
         return -1;
     }
     
     // Connect to the server
     if (connect(sockfd, (struct sockaddr *)&server_addr, sizeof(server_addr)) < 0) {
         perror("Connection failed");
         close(sockfd);
         return -1;
     }
 
     return sockfd;
 }
 
 // Function to send a DataPacket structure over the socket
 int send_data_packet(int sockfd, const DataPacket *packet) {
     // Create a buffer to send in network byte order
     DataPacket net_packet;
     net_packet.tv_sec = htonl(packet->tv_sec);
     net_packet.tv_usec = htonl(packet->tv_usec);
     net_packet.code    = htonl(packet->code);
     net_packet.value   = htond(packet->value);
 
     ssize_t sent = send(sockfd, &net_packet, sizeof(net_packet), 0);
     if (sent < 0) {
         perror("send failed");
         return -1;
     } else if (sent != sizeof(net_packet)) {
         fprintf(stderr, "Partial send occurred\n");
         return -1;
     }
     return 0;
 }
 
 // Function to parse command line arguments using getopt_long
 void parse_arguments(int argc, char **argv, char **ip, int *port) {
     int option_index = 0;
     int c;
 
     // Default values (you may choose to require these instead)
     *ip = NULL;
     *port = 0;
 
     struct option long_options[] = {
         {"ip",   required_argument, 0, 'i'},
         {"port", required_argument, 0, 'p'},
         {0, 0, 0, 0}
     };
 
     while ((c = getopt_long(argc, argv, "i:p:", long_options, &option_index)) != -1) {
         switch(c) {
             case 'i':
                 *ip = optarg;
                 break;
             case 'p':
                 *port = atoi(optarg);
                 break;
             default:
                 fprintf(stderr, "Usage: %s --ip <ip_address> --port <port>\n", argv[0]);
                 exit(EXIT_FAILURE);
         }
     }
     
     if (*ip == NULL || *port == 0) {
         fprintf(stderr, "Both IP address and port must be provided.\n");
         fprintf(stderr, "Usage: %s --ip <ip_address> --port <port>\n", argv[0]);
         exit(EXIT_FAILURE);
     }
 }
 
 int main(int argc, char **argv) {
     char *server_ip;
     int server_port;
     
     // Parse command line arguments for server IP and port
     parse_arguments(argc, argv, &server_ip, &server_port);
 
     // Open the gamepad device. Change the path if needed.
     const char *device = "/dev/input/by-id/usb-046d_Driving_Force_GT-event-joystick";
     int gamepad_fd = open(device, O_RDONLY);
     if (gamepad_fd < 0) {
         fprintf(stderr, "Error opening device %s: %s\n", device, strerror(errno));
         exit(EXIT_FAILURE);
     }
 
     // Connect to the server
     int sockfd = connect_to_server(server_ip, server_port);
     if (sockfd < 0) {
         close(gamepad_fd);
         exit(EXIT_FAILURE);
     }
     
     printf("Connected to server %s on port %d\n", server_ip, server_port);
 
     // Main event loop: read events and send data packets for EV_ABS events
     struct input_event ev;
     DataPacket packet;
     while (1) {
         ssize_t n = read(gamepad_fd, &ev, sizeof(ev));
         if (n != sizeof(ev)) {
             fprintf(stderr, "Error reading event: %s\n", strerror(errno));
             break;
         }
         
         if (ev.type == EV_ABS) {
             // Prepare the packet with event data
             packet.tv_sec = ev.time.tv_sec;
             packet.tv_usec = ev.time.tv_usec;
             packet.code = ev.code;
             //packet.value = ev.value;

             if (packet.code == 0) {
                double max_val = (double)(1 << 14);  
                packet.value = (-2.0 * ev.value / max_val) + 1.0;
             }  else if (packet.code == 1 || packet.code == 2) {
                packet.value = 1.0 - ((double)ev.value / 255.0);
             }
             
 
             // Print the event locally
             printf("Event:\n");
             printf("  Timestamp: %ld.%06ld\n", packet.tv_sec, packet.tv_usec);
             printf("  Code: %d\n", packet.code);
             printf("  Value: %f\n", packet.value);
 
             // Send the packet over the network
             if (send_data_packet(sockfd, &packet) != 0) {
                 fprintf(stderr, "Failed to send data packet. Exiting.\n");
                 break;
             }
         }
     }
 
     close(sockfd);
     close(gamepad_fd);
     return EXIT_SUCCESS;
 }
 