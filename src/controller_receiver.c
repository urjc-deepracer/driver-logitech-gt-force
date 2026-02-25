/*
 *
 *  Copyright (C) URJC DeepRacer Team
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
 *  Author : Roberto Calvo Palomino <roberto.calvo at urjc dot es>
 *
 */


 #include <stdio.h>
 #include <stdlib.h>
 #include <string.h>
 #include <errno.h>
 #include <unistd.h>
 #include <arpa/inet.h>
 #include <netinet/in.h>
 #include <getopt.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <signal.h>
 #include "packet.h"
 
volatile sig_atomic_t keep_running = 1;

void handle_signal(int sig) {
    keep_running = 0;
}

 // Helper function to receive exactly 'length' bytes
 int recv_all(int sockfd, void *buffer, size_t length) {
     char *ptr = (char *)buffer;
     size_t total = 0;
     while (total < length) {
         ssize_t bytes = recv(sockfd, ptr + total, length - total, 0);
         if (bytes <= 0) {
             return bytes;
         }
         total += bytes;
     }
     return total;
 }
 

 // Function to handle a connected client: receive and print DataPacket structures
void handle_client(int client_sock, int pipe_fd) {
    DataPacket packet;
    while (1) {
        int bytes_received = recv_all(client_sock, &packet, sizeof(packet));
         if (bytes_received == 0) {
             printf("Client disconnected.\n");
             break;
         } else if (bytes_received < 0) {
             perror("recv");
             break;
         }
          
         packet.tv_sec  = ntohl(packet.tv_sec);
        packet.tv_usec = ntohl(packet.tv_usec);
        packet.code    = ntohl(packet.code);
        packet.value   = ntohd(packet.value);

        if (pipe_fd >= 0) {
            char buf[128];
            int len = snprintf(buf, sizeof(buf), "%ld.%06ld,%d,%f\n", (long)packet.tv_sec, (long)packet.tv_usec, packet.code, packet.value);
            if (write(pipe_fd, buf, len) < 0) {
                // Ignore errors if pipe buffer is full
            }
        }

        printf("Received DataPacket:\n");
        printf("  Timestamp: %ld.%06ld\n", (long)packet.tv_sec, (long)packet.tv_usec);
        printf("  Code: %d\n", packet.code);
        printf("  Value: %f\n", packet.value);
    }
    close(client_sock);
 }
 
 
 int parse_arguments(int argc, char **argv, int *port, char **pipe_path) {
    int option_index = 0;
    int c;
    *port = 0;
    *pipe_path = NULL;

    struct option long_options[] = {
        {"port", required_argument, 0, 'p'},
        {"pipe", required_argument, 0, 'P'},
        {0, 0, 0, 0}
    };
 
     while ((c = getopt_long(argc, argv, "p:P:", long_options, &option_index)) != -1) {
        switch(c) {
            case 'p':
                *port = atoi(optarg);
                break;
            case 'P':
                *pipe_path = optarg;
                break;
            default:
                fprintf(stderr, "Usage: %s --port <port> [--pipe <path>]\n", argv[0]);
                return -1;
        }
    }
    
    if (*port == 0) {
        fprintf(stderr, "Port must be provided and non-zero.\n");
        fprintf(stderr, "Usage: %s --port <port> [--pipe <path>]\n", argv[0]);
        return -1;
    }
    return 0;
}

int main(int argc, char **argv) {
    int port;
    char *pipe_path = NULL;
    if (parse_arguments(argc, argv, &port, &pipe_path) != 0) {
        exit(EXIT_FAILURE);
    }

    int pipe_fd = -1;
    if (pipe_path != NULL) {
        if (access(pipe_path, F_OK) == -1) {
            if (mkfifo(pipe_path, 0666) != 0) {
                perror("mkfifo failed");
            }
        }
        pipe_fd = open(pipe_path, O_RDWR | O_NONBLOCK);
        if (pipe_fd < 0) {
            perror("pipe open failed");
        } else {
            printf("Pipe ready at %s\n", pipe_path);
        }
    }
 
     // Create a TCP socket
     int server_sock = socket(AF_INET, SOCK_STREAM, 0);
     if (server_sock < 0) {
         perror("socket creation failed");
         exit(EXIT_FAILURE);
     }
 
     // Allow address reuse
     int opt = 1;
     if (setsockopt(server_sock, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt)) < 0) {
         perror("setsockopt failed");
         close(server_sock);
         exit(EXIT_FAILURE);
     }
 
     // Configure the server address structure
     struct sockaddr_in server_addr;
     memset(&server_addr, 0, sizeof(server_addr));
     server_addr.sin_family      = AF_INET;
     server_addr.sin_addr.s_addr = INADDR_ANY;
     server_addr.sin_port        = htons(port);
 
     // Bind the socket to the specified port
     if (bind(server_sock, (struct sockaddr *)&server_addr, sizeof(server_addr)) < 0) {
         perror("bind failed");
         close(server_sock);
         exit(EXIT_FAILURE);
     }
 
     // Listen for incoming connections
     if (listen(server_sock, 5) < 0) {
         perror("listen failed");
         close(server_sock);
         exit(EXIT_FAILURE);
     }
 
     // Setup signal handler for clean exit
    signal(SIGINT, handle_signal);
    signal(SIGTERM, handle_signal);

    printf("Server listening on port %d\n", port);

    while (keep_running) {
        struct sockaddr_in client_addr;
        socklen_t client_addr_len = sizeof(client_addr);
        int client_sock = accept(server_sock, (struct sockaddr *)&client_addr, &client_addr_len);

        if (client_sock < 0) {
            if (errno == EINTR) {
                // Interrupted by signal, loop condition will catch it
                continue;
            }
            perror("accept failed");
            continue;
        }
         char client_ip[INET_ADDRSTRLEN];
         inet_ntop(AF_INET, &(client_addr.sin_addr), client_ip, INET_ADDRSTRLEN);

         printf("Accepted connection from %s\n", client_ip); 
   
        handle_client(client_sock, pipe_fd);
    }

    if (pipe_fd >= 0) close(pipe_fd);
    close(server_sock);
    if (pipe_path != NULL) {
        unlink(pipe_path);
    }
    return EXIT_SUCCESS;
}
