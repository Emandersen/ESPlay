// ESP32-hijack probe: listen-only CAN sniffer with an SLCAN (Lawicel) serial interface.
//
// SAFETY: this firmware must never be able to transmit.
//  - TWAI runs in TWAI_MODE_LISTEN_ONLY only (checked at compile time below).
//  - twai_transmit() is poisoned: any call fails to compile.
//  - SLCAN transmit commands (t/T/r/R) are always refused; 'O' opens listen-only, same as 'L'.
//  - Only 125 kbit/s (S4) is accepted: MS/MM-CAN. Every other bitrate is refused.
//  - The ESP32 listen-only errata workaround (no dominant error-frame bits) must be enabled.
//  - Hardware: the probe module's CTX is tied to 3V3; GPIO27 is not wired.
//
// Serial: 460800 baud (SERIAL_BAUD), every line ends in '\r' only (a '\n' would break the slcan line discipline).
// The ESP-IDF console (boot log) is set to the same 460800 in sdkconfig, so one capture never mixes baud rates.
// Extensions, ignored by SLCAN tools because they start with '#':
//   "# t=..s frames=.. drop=.. ..."   status every second while open
//   "M<c>"  -> "# MARK <c> t_us=..."  timestamped marker in device time

#include <stdio.h>
#include <string.h>
#include <inttypes.h>
#include <stdbool.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/twai.h"
#include "driver/uart.h"
#include "esp_timer.h"
#include "esp_mac.h"

#pragma GCC poison twai_transmit twai_transmit_v2

#if !CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM
#error "CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM must be enabled: without it the ESP32 sends error frames in listen-only mode"
#endif

#define SNIFFER_MODE TWAI_MODE_LISTEN_ONLY
_Static_assert(SNIFFER_MODE == TWAI_MODE_LISTEN_ONLY, "sniffer must be listen-only");

#define CAN_RX_GPIO GPIO_NUM_33 // module CRX (R)
#define CAN_TX_GPIO GPIO_NUM_27 // required by the driver; NOT wired on the probe
#define RX_QUEUE_LEN 512
#define UART UART_NUM_0
#ifndef SERIAL_BAUD
#define SERIAL_BAUD 460800
#endif

static volatile bool is_open;
static volatile bool bitrate_ok; // set by S4
static volatile bool timestamps; // Z1: 16-bit ms timestamp (0..59999) after each frame

static uint32_t frames;
static uint32_t std_seen[2048 / 32];
static uint32_t ext_ids[256];
static int ext_count;

static void out(const char *s, int n)
{
    uart_write_bytes(UART, s, n);
}

static void outs(const char *s)
{
    out(s, strlen(s));
}

static void note_id(uint32_t id, bool ext)
{
    if (!ext) {
        std_seen[id >> 5] |= 1u << (id & 31);
        return;
    }
    for (int i = 0; i < ext_count; i++) {
        if (ext_ids[i] == id) {
            return;
        }
    }
    if (ext_count < (int)(sizeof(ext_ids) / sizeof(ext_ids[0]))) {
        ext_ids[ext_count++] = id;
    }
}

static int count_ids(void)
{
    int n = ext_count;
    for (int i = 0; i < 2048 / 32; i++) {
        n += __builtin_popcount(std_seen[i]);
    }
    return n;
}

static const char *state_name(twai_state_t s)
{
    switch (s) {
    case TWAI_STATE_STOPPED: return "STOPPED";
    case TWAI_STATE_RUNNING: return "RUNNING";
    case TWAI_STATE_BUS_OFF: return "BUS_OFF";
    case TWAI_STATE_RECOVERING: return "RECOVERING";
    default: return "?";
    }
}

static void banner(void)
{
    uint8_t mac[6];
    char b[200];
    esp_read_mac(mac, ESP_MAC_WIFI_STA);
    snprintf(b, sizeof(b),
             "# ESP32-hijack SNIFFER slcan mode=LISTEN-ONLY bitrate=125000(S4 only) rx=GPIO%d"
             " tx=GPIO%d(not wired) mac=%02x:%02x:%02x:%02x:%02x:%02x\r",
             CAN_RX_GPIO, CAN_TX_GPIO, mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
    outs(b);
}

static void status_task(void *arg)
{
    char b[200];
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(1000));
        twai_status_info_t st;
        if (!is_open || twai_get_status_info(&st) != ESP_OK) {
            continue;
        }
        // rx_err (the receive error counter) is not a health signal here: a listen-only node never
        // signals errors, so it can stay 0 while the bus is bad. Watch bus_err and state instead.
        snprintf(b, sizeof(b),
                 "# t=%.1fs frames=%" PRIu32 " drop=%" PRIu32 " overrun=%" PRIu32 " rx_err=%" PRIu32
                 " bus_err=%" PRIu32 " state=%s ids=%d\r",
                 esp_timer_get_time() / 1e6, frames, st.rx_missed_count, st.rx_overrun_count,
                 st.rx_error_counter, st.bus_error_count, state_name(st.state), count_ids());
        outs(b);
    }
}

// One SLCAN command line (without the '\r'). Replies: '\r' = OK, '\a' = refused.
static void handle_cmd(const char *c, int n)
{
    char b[64];
    if (n == 0) {
        outs("\r");
        return;
    }
    switch (c[0]) {
    case 'S':
        if (n == 2 && c[1] == '4' && !is_open) {
            bitrate_ok = true;
            outs("\r");
        } else {
            outs("\a"); // only 125 kbit/s, MS/MM-CAN
        }
        return;
    case 'O': // open: always listen-only on this firmware
    case 'L':
        if (bitrate_ok && !is_open) {
            is_open = true;
            outs("\r");
            banner();
        } else {
            outs("\a");
        }
        return;
    case 'C':
        is_open = false;
        outs("\r");
        return;
    case 'Z':
        if (n == 2 && (c[1] == '0' || c[1] == '1')) {
            timestamps = c[1] == '1';
            outs("\r");
        } else {
            outs("\a");
        }
        return;
    case 'V':
        outs("V0101\r");
        return;
    case 'N':
        outs("NPROB\r");
        return;
    case 'F':
        outs("F00\r");
        return;
    case 'M':
        if (n == 2) {
            snprintf(b, sizeof(b), "# MARK %c t_us=%" PRId64 "\r", c[1], esp_timer_get_time());
            outs(b);
        } else {
            outs("\a");
        }
        return;
    default: // t T r R (transmit), s (custom bit timing) and anything else: refused
        outs("\a");
        return;
    }
}

static void cmd_task(void *arg)
{
    char line[32];
    int n = 0;
    uint8_t ch;
    for (;;) {
        if (uart_read_bytes(UART, &ch, 1, portMAX_DELAY) != 1) {
            continue;
        }
        if (ch == '\r' || ch == '\n') {
            if (n > 0 || ch == '\r') {
                handle_cmd(line, n);
            }
            n = 0;
        } else if (n < (int)sizeof(line) - 1) {
            line[n++] = (char)ch;
        }
    }
}

static const char HEX[] = "0123456789ABCDEF";

void app_main(void)
{
    uart_driver_install(UART, 1024, 0, 0, NULL, 0); // no TX ring buffer: writes go straight to the FIFO
    uart_set_baudrate(UART, SERIAL_BAUD);

    twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT(CAN_TX_GPIO, CAN_RX_GPIO, SNIFFER_MODE);
    g.rx_queue_len = RX_QUEUE_LEN;
    g.tx_queue_len = 0;
    twai_timing_config_t t = TWAI_TIMING_CONFIG_125KBITS();
    twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
    ESP_ERROR_CHECK(twai_driver_install(&g, &t, &f));
    ESP_ERROR_CHECK(twai_start());

    banner();
    xTaskCreate(status_task, "status", 3072, NULL, 5, NULL);
    xTaskCreate(cmd_task, "cmd", 3072, NULL, 6, NULL);

    twai_message_t m;
    char b[40];
    for (;;) {
        if (twai_receive(&m, portMAX_DELAY) != ESP_OK) {
            continue;
        }
        uint32_t ms = (uint32_t)((esp_timer_get_time() / 1000) % 60000);
        frames++;
        note_id(m.identifier, m.extd);
        if (!is_open) {
            continue;
        }
        int p = 0;
        b[p++] = m.rtr ? (m.extd ? 'R' : 'r') : (m.extd ? 'T' : 't');
        int idlen = m.extd ? 8 : 3;
        for (int i = idlen - 1; i >= 0; i--) {
            b[p++] = HEX[(m.identifier >> (i * 4)) & 0xF];
        }
        int dlc = m.data_length_code > 8 ? 8 : m.data_length_code;
        b[p++] = HEX[dlc];
        if (!m.rtr) {
            for (int i = 0; i < dlc; i++) {
                b[p++] = HEX[m.data[i] >> 4];
                b[p++] = HEX[m.data[i] & 0xF];
            }
        }
        if (timestamps) {
            for (int i = 3; i >= 0; i--) {
                b[p++] = HEX[(ms >> (i * 4)) & 0xF];
            }
        }
        b[p++] = '\r';
        out(b, p);
    }
}
