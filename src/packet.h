 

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