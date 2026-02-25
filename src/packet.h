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
 */

 typedef struct {
    int32_t tv_sec;    // Seconds part of timestamp
    int32_t tv_usec;   // Microseconds part of timestamp
    int32_t code;       
    double value;
} DataPacket;


// Converstion from float to "network order"
uint32_t htonf(float f) {
    union {
        float f;
        uint32_t i;
    } conv;
    conv.f = f;
    return htonl(conv.i);
}

// Conversion from "network order" to host (float)
float ntohf(uint32_t net) {
    union {
        float f;
        uint32_t i;
    } conv;
    conv.i = ntohl(net);
    return conv.f;
}


double htond(double host_double) {
    union {
        double d;
        uint8_t bytes[8];
    } src, dst;
    src.d = host_double;
    for (int i = 0; i < 8; i++) {
        dst.bytes[i] = src.bytes[7 - i];
    }
    return dst.d;
}

double ntohd(double net_double) {
    union {
        double d;
        uint8_t bytes[8];
    } src, dst;
    src.d = net_double;
    for (int i = 0; i < 8; i++) {
        dst.bytes[i] = src.bytes[7 - i];
    }
    return dst.d;
}