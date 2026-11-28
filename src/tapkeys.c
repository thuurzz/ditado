/* tapkeys — injeta eventos de teclado via /dev/uinput
   Uso: tapkeys 29:1 47:1 47:0 29:0   (Ctrl+V)
   Compilar: gcc -O2 -o tapkeys tapkeys.c
*/
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <linux/uinput.h>

static void emit(int fd, int type, int code, int val) {
    struct input_event ie;
    memset(&ie, 0, sizeof(ie));
    ie.type = type;
    ie.code = code;
    ie.value = val;
    write(fd, &ie, sizeof(ie));
}

static void sync_(int fd) {
    emit(fd, EV_SYN, SYN_REPORT, 0);
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "uso: %s CODE:VAL [CODE:VAL ...]\n", argv[0]);
        fprintf(stderr, "exemplo: %s 29:1 47:1 47:0 29:0   # Ctrl+V\n", argv[0]);
        return 1;
    }

    int fd = open("/dev/uinput", O_WRONLY | O_NONBLOCK);
    if (fd < 0) {
        perror("open /dev/uinput");
        return 1;
    }

    /* setup device */
    ioctl(fd, UI_SET_EVBIT, EV_KEY);
    for (int i = 1; i < argc; i++) {
        int code;
        if (sscanf(argv[i], "%d:", &code) == 1) {
            ioctl(fd, UI_SET_KEYBIT, code);
        }
    }

    struct uinput_setup usetup;
    memset(&usetup, 0, sizeof(usetup));
    snprintf((char*)usetup.name, UINPUT_MAX_NAME_SIZE, "ditado-tapkeys");
    usetup.id.bustype = BUS_USB;
    usetup.id.vendor  = 0x1234;
    usetup.id.product = 0x5678;
    usetup.id.version = 1;

    if (ioctl(fd, UI_DEV_SETUP, &usetup) < 0) {
        perror("UI_DEV_SETUP");
        close(fd);
        return 1;
    }
    if (ioctl(fd, UI_DEV_CREATE) < 0) {
        perror("UI_DEV_CREATE");
        close(fd);
        return 1;
    }

    /* give kernel time to register device */
    usleep(100000);

    /* emit keys */
    for (int i = 1; i < argc; i++) {
        int code, val;
        if (sscanf(argv[i], "%d:%d", &code, &val) != 2) {
            fprintf(stderr, "argumento invalido: %s\n", argv[i]);
            continue;
        }
        emit(fd, EV_KEY, code, val);
        sync_(fd);
        usleep(10000);
    }

    /* cleanup */
    ioctl(fd, UI_DEV_DESTROY);
    close(fd);
    return 0;
}
