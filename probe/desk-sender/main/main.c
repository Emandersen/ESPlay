// ESP32-hijack DESK-ONLY test sender. NEVER connect a board running this to the car.
//
// Transmits a deterministic pseudo-random frame stream on the isolated desk bus (allowed
// before stage C: docs F19). Runs in TWAI_MODE_NO_ACK (self-test), because the only other
// node is the listen-only sniffer, which sends no ACKs.
//
// Frame k is fully defined by frame_for(k) (same function in probe/tools/soakcheck.py), so the
// laptop can check every received frame for loss, corruption and order. IDs are synthetic,
// never from any car, and standard IDs avoid 0x700-0x7FF (diagnostics).
//
// Rate profile, repeating every 60 s:
//   0-10 s  ~20 frames/s      10-30 s  ~330 frames/s     30-40 s  bus saturated
//   40-50 s bursts of 50 back-to-back, 200 ms apart      50-60 s  ~1000 frames/s (near saturation)

#include <stdio.h>
#include <inttypes.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/twai.h"
#include "esp_timer.h"
#include "esp_mac.h"

#define CAN_RX_GPIO GPIO_NUM_33 // module CRX (R)
#define CAN_TX_GPIO GPIO_NUM_27 // module CTX (D)
#define SEED ((uint32_t)0x5EED1234u)

static uint32_t hash32(uint32_t x)
{
    x ^= x >> 16;
    x *= 0x7feb352du;
    x ^= x >> 15;
    x *= 0x846ca68bu;
    x ^= x >> 16;
    return x;
}

static void frame_for(uint32_t k, twai_message_t *m)
{
    uint32_t h0 = hash32((k * 4 + 0) ^ SEED);
    uint32_t h1 = hash32((k * 4 + 1) ^ SEED);
    uint32_t h2 = hash32((k * 4 + 2) ^ SEED);
    uint32_t h3 = hash32((k * 4 + 3) ^ SEED);
    *m = (twai_message_t){0};
    m->extd = (h0 & 3) == 0;
    m->rtr = ((h0 >> 2) & 31) == 0;
    m->data_length_code = (h0 >> 8) % 9;
    m->identifier = m->extd ? (h1 & 0x1FFFFFFF) : ((h1 >> 3) % 0x700);
    for (int i = 0; i < 4; i++) {
        m->data[i] = h2 >> (8 * i);
        m->data[4 + i] = h3 >> (8 * i);
    }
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

static uint32_t k;

static void send_next(void)
{
    twai_message_t m;
    frame_for(k, &m);
    while (twai_transmit(&m, pdMS_TO_TICKS(1000)) != ESP_OK) {
        // queue full for a whole second: bus is stuck; keep k so no frame is skipped
    }
    k++;
}

static void status_task(void *arg)
{
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(5000));
        twai_status_info_t st;
        twai_get_status_info(&st);
        printf("# t=%.1fs sent_k=%" PRIu32 " tx_failed=%" PRIu32 " tec=%" PRIu32 " bus_err=%" PRIu32
               " arb_lost=%" PRIu32 " state=%s\n",
               esp_timer_get_time() / 1e6, k, st.tx_failed_count, st.tx_error_counter,
               st.bus_error_count, st.arb_lost_count, state_name(st.state));
        if (st.state == TWAI_STATE_BUS_OFF) {
            printf("# BUS_OFF: TX path not reaching the bus (CTX tied off, or wiring). Stopping.\n");
            twai_stop();
            vTaskDelay(portMAX_DELAY);
        }
    }
}

void app_main(void)
{
    uint8_t mac[6];
    esp_read_mac(mac, ESP_MAC_WIFI_STA);
    printf("# ESP32-hijack DESK-SENDER soak (desk bus only, never the car) mode=NO_ACK bitrate=125000"
           " tx=GPIO%d rx=GPIO%d seed=%08" PRIX32 " mac=%02x:%02x:%02x:%02x:%02x:%02x\n",
           CAN_TX_GPIO, CAN_RX_GPIO, SEED, mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);

    twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT(CAN_TX_GPIO, CAN_RX_GPIO, TWAI_MODE_NO_ACK);
    g.tx_queue_len = 64;
    g.rx_queue_len = 5; // nothing to receive; overflow is harmless
    twai_timing_config_t t = TWAI_TIMING_CONFIG_125KBITS();
    twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
    ESP_ERROR_CHECK(twai_driver_install(&g, &t, &f));

    vTaskDelay(pdMS_TO_TICKS(3000)); // let the laptop start listening
    ESP_ERROR_CHECK(twai_start());
    printf("# start k=0 t_us=%" PRId64 "\n", esp_timer_get_time());
    xTaskCreate(status_task, "status", 3072, NULL, 5, NULL);

    int64_t t0 = esp_timer_get_time();
    for (;;) {
        int phase = (int)(((esp_timer_get_time() - t0) / 1000000) % 60);
        if (phase < 10) {
            send_next();
            vTaskDelay(pdMS_TO_TICKS(50));
        } else if (phase < 30) {
            send_next();
            vTaskDelay(pdMS_TO_TICKS(3));
        } else if (phase < 40) {
            send_next();
        } else if (phase < 50) {
            for (int i = 0; i < 50; i++) {
                send_next();
            }
            vTaskDelay(pdMS_TO_TICKS(200));
        } else {
            send_next();
            vTaskDelay(pdMS_TO_TICKS(1));
        }
    }
}
