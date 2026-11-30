/*
 * Phase 2 Bench Faceplate Emulator & Controller (Ford 6000 CD — J1 Interface)
 *
 * Pinout (Breadboard-Free Direct 1-to-1 Dupont Wiring):
 *   - J1-2  (Black)    -> ESP32 GND
 *   - J1-14 (Black)    -> 12 V Supply GND (-) (bridged 0.9 ohm to J1-2 on faceplate)
 *   - J1-3  (Purple)   -> ESP32 3V3 (IC1 VDD = 3.3 V)
 *   - J1-5  (Grey)     -> 12 V Supply (+12 V) (LED backlight rail, isolated from ESP32)
 *   - J1-9  (White)    -> GPIO 18 (IC1 Button & Dimmer I2C SDA, ~2.4 kHz)
 *   - J1-10 (Yellow)   -> GPIO 19 (IC1 Button & Dimmer I2C SCL, ~2.4 kHz)
 *   - J1-13 (Orange)   -> GPIO 23 (IC1 Active-LOW IRQ)
 *   - J1-4  (Brown)    -> GPIO 27 (IC1 PTB4 sense held HIGH via internal pull-up)
 *   - J1-11 (Blue)     -> GPIO 21 (Red Segmented LCD I2C SDA, addr 0x70 PCF8576)
 *   - J1-12 (Blue-up)  -> GPIO 22 (Red Segmented LCD I2C SCL, addr 0x70 PCF8576)
 *   - J1-6  (Green)    -> GPIO 32 (Rotary Volume Knob Phase A, internal pull-up)
 *   - J1-7  (Red)      -> GPIO 33 (Rotary Volume Knob Phase B, internal pull-up)
 */

#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdbool.h>
#include <stdint.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"
#include "driver/gpio.h"
#include "driver/uart.h"
#include "esp_timer.h"
#include "esp_task_wdt.h"
#include "esp_rom_sys.h"

#define PIN_IC1_SDA     GPIO_NUM_18
#define PIN_IC1_SCL     GPIO_NUM_19
#define PIN_IC1_IRQ     GPIO_NUM_23
#define PIN_IC1_PTB4    GPIO_NUM_27

#define PIN_LCD_SDA     GPIO_NUM_21
#define PIN_LCD_SCL     GPIO_NUM_22

#define PIN_ENC_A       GPIO_NUM_32
#define PIN_ENC_B       GPIO_NUM_33

typedef enum {
    EVT_IC1_RX_FRAME = 1,
    EVT_IC1_TX_DONE  = 2,
    EVT_ROTARY_STEP  = 3,
} event_type_t;

typedef struct {
    event_type_t type;
    uint8_t frame[6];
    uint8_t ack_mask;
    int8_t  rotary_delta;
    bool    master_fallback;
} fp_event_t;

static QueueHandle_t g_evt_queue;

/* Desired illumination and power state sent to IC1 in 0x81-0x50 frames */
static volatile uint8_t g_disp_pwm = 0x1E; /* byte 2 of 81-50: dims the segmented display (bench-measured 2026-11-30; there are no button LEDs; name is historic). 0x1E = max */
static volatile uint8_t g_btn_pwm  = 0x64; /* byte 3 of 81-50: also dims the segmented display (bench-measured; name is historic). 0x64 = 100% */
static volatile uint8_t g_pwr_state = 0x1F; /* 0x1F = Radio ON, 0x13 = Standby OFF */
static volatile bool    g_send_key_ack = false;
static volatile bool    g_force_dimmer_tx = true;
static volatile bool    g_try_master_81 = false;
static volatile int     g_volume = 10;
static volatile int     g_screen_idx = 0;
static volatile bool    g_colon_on = true;
static volatile bool    g_use_custom_lcd = false;
static uint8_t          g_custom_lcd[40] = {0};

/* Real captured 40-byte PCF8576 segment RAM payloads from in-car Run A (2026-11-28) */
static const uint8_t SCREEN_RADIO[40] = {
    0xC0, 0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x06, 0x00, 0x0E,
    0x62, 0x42, 0x62, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xAA, 0xE8,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
};

static const uint8_t SCREEN_SOUND[40] = {
    0x2E, 0x82, 0x42, 0x60, 0x00, 0x00, 0x42, 0x86, 0x24, 0x2C,
    0x00, 0x00, 0x02, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xAA, 0xE8,
    0x00, 0x06, 0x00, 0x00, 0x42, 0x42, 0x60, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
};

static const uint8_t SCREEN_PHONE[40] = {
    0x2E, 0x82, 0x42, 0x60, 0x00, 0x00, 0x42, 0x86, 0x24, 0x2C,
    0x00, 0x00, 0x02, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xAA, 0xE8,
    0x00, 0x00, 0x00, 0xC6, 0x00, 0x00, 0x06, 0xC0, 0x00, 0x68,
    0x04, 0x66, 0x24, 0x26, 0x00, 0x00, 0x06, 0x40, 0x46, 0x00
};

static const uint8_t SCREEN_KEY1[40] = {
    0x00, 0xE2, 0x42, 0x00, 0x00, 0x00, 0xE0, 0x06, 0x00, 0x0E,
    0x64, 0x04, 0x62, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xA0, 0x4A,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
};

static const uint8_t SCREEN_CLOCK[40] = {
    0x40, 0x00, 0x00, 0x60, 0x00, 0x06, 0x08, 0x06, 0x24, 0x2E,
    0x42, 0x42, 0xA2, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xA2, 0xEA,
    0x00, 0x00, 0x00, 0xC6, 0x00, 0x00, 0x06, 0xC0, 0x00, 0x00,
    0x00, 0x02, 0x24, 0x2E, 0x08, 0x04, 0x0A, 0x24, 0x24, 0x00
};

/* =========================================================================
 * Display Bus (J1-11 SDA = GPIO 21, J1-12 SCL = GPIO 22)
 * Bit-banged open-drain I2C Master @ ~25 kHz (20 us half-period) to 0x70
 * ========================================================================= */
static inline void lcd_sda(int level) { gpio_set_level(PIN_LCD_SDA, level); }
static inline void lcd_scl(int level) { gpio_set_level(PIN_LCD_SCL, level); }
static inline int  lcd_sda_in(void)   { return gpio_get_level(PIN_LCD_SDA); }

static void lcd_i2c_start(void) {
    lcd_sda(1); lcd_scl(1); esp_rom_delay_us(20);
    lcd_sda(0); esp_rom_delay_us(20);
    lcd_scl(0); esp_rom_delay_us(20);
}

static void lcd_i2c_stop(void) {
    lcd_sda(0); esp_rom_delay_us(20);
    lcd_scl(1); esp_rom_delay_us(20);
    lcd_sda(1); esp_rom_delay_us(25);
}

static bool lcd_i2c_write_byte(uint8_t b) {
    for (int i = 7; i >= 0; i--) {
        lcd_sda((b >> i) & 1);
        esp_rom_delay_us(15);
        lcd_scl(1);
        esp_rom_delay_us(20);
        lcd_scl(0);
        esp_rom_delay_us(10);
    }
    /* 9th clock: release SDA and read ACK (0 = ACK) */
    lcd_sda(1);
    esp_rom_delay_us(15);
    lcd_scl(1);
    esp_rom_delay_us(10);
    bool ack = (lcd_sda_in() == 0);
    esp_rom_delay_us(10);
    lcd_scl(0);
    esp_rom_delay_us(10);
    return ack;
}

static int lcd_send_frame(const uint8_t payload[40], bool apply_colon_toggle) {
    static const uint8_t HDR[12] = {
        0x70, 0x80, 0xC8, 0x80, 0x00, 0x80, 0xE0, 0x80, 0xF8, 0x80, 0xF0, 0x40
    };
    int ack_count = 0;
    lcd_i2c_start();
    for (int i = 0; i < 12; i++) {
        if (lcd_i2c_write_byte(HDR[i])) ack_count++;
    }
    for (int i = 0; i < 40; i++) {
        uint8_t b = payload[i];
        if (apply_colon_toggle && i == 17) {
            if (g_colon_on) b |= 0x40;
            else            b &= ~0x40;
        }
        if (lcd_i2c_write_byte(b)) ack_count++;
    }
    lcd_i2c_stop();
    return ack_count;
}

/* =========================================================================
 * Decode 24-bit Matrix Key Bitmap (80-40-B0-B1-B2-Chk) & Eject (80-43)
 * ========================================================================= */
static void print_decoded_buttons(const uint8_t f[6]) {
    uint8_t chk = (f[1] + f[2] + f[3] + f[4]) & 0xFF;
    bool chk_ok = (chk == f[5]);

    if (f[1] == 0x22) {
        printf("[IC1 -> ESP32] HEARTBEAT: %02X-%02X-%02X-%02X-%02X-%02X (chk %s)\n",
               f[0], f[1], f[2], f[3], f[4], f[5], chk_ok ? "OK" : "ERR");
        return;
    }
    if (f[1] == 0x43) {
        printf("[IC1 -> ESP32] BUTTON DOWN: [EJECT] raw=%02X-%02X-%02X-%02X-%02X-%02X (chk %s)\n",
               f[0], f[1], f[2], f[3], f[4], f[5], chk_ok ? "OK" : "ERR");
        return;
    }
    if (f[1] == 0x40) {
        uint8_t b0 = f[2], b1 = f[3], b2 = f[4];
        if (b0 == 0 && b1 == 0 && b2 == 0) {
            printf("[IC1 -> ESP32] BUTTON RELEASE (all keys up) raw=%02X-%02X-%02X-%02X-%02X-%02X\n",
                   f[0], f[1], f[2], f[3], f[4], f[5]);
            return;
        }
        printf("[IC1 -> ESP32] BUTTON DOWN: ");
        /* Byte 0 */
        if (b0 & 0x80) { printf("[KEY_2] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b0 & 0x40) { printf("[KEY_1] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b0 & 0x20) { printf("[CLOCK] "); if (!g_use_custom_lcd) g_screen_idx = 4; }
        if (b0 & 0x10) { printf("[CD/AUX] "); if (!g_use_custom_lcd) g_screen_idx = 0; }
        if (b0 & 0x08) { printf("[KEY_3] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b0 & 0x04) { printf("[KEY_6] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b0 & 0x02) { printf("[KEY_5] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b0 & 0x01) { printf("[TA] "); }
        /* Byte 1 */
        if (b1 & 0x80) { printf("[RADIO] "); if (!g_use_custom_lcd) g_screen_idx = 0; }
        if (b1 & 0x40) { printf("[KEY_4] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b1 & 0x20) { printf("[KEY_9] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b1 & 0x10) { printf("[KEY_STAR] "); }
        if (b1 & 0x08) { printf("[RIGHT_3] "); }
        if (b1 & 0x04) { printf("[SOUND] "); if (!g_use_custom_lcd) g_screen_idx = 1; }
        if (b1 & 0x02) { printf("[KEY_7] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b1 & 0x01) { printf("[SEEK_NEXT] "); }
        /* Byte 2 */
        if (b2 & 0x80) { printf("[SEEK_PREV] "); }
        if (b2 & 0x40) { printf("[RIGHT_4] "); }
        if (b2 & 0x20) { printf("[MENU] "); if (!g_use_custom_lcd) g_screen_idx = 1; }
        if (b2 & 0x10) { printf("[KEY_8] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b2 & 0x08) { printf("[KEY_HASH] "); }
        if (b2 & 0x04) { printf("[KEY_0] "); if (!g_use_custom_lcd) g_screen_idx = 3; }
        if (b2 & 0x02) { printf("[PHONE_END] "); if (!g_use_custom_lcd) g_screen_idx = 2; }
        if (b2 & 0x01) { printf("[PHONE_ANS] "); if (!g_use_custom_lcd) g_screen_idx = 2; }

        printf("raw=%02X-%02X-%02X-%02X-%02X-%02X (chk %s)\n",
               f[0], f[1], f[2], f[3], f[4], f[5], chk_ok ? "OK" : "ERR");
        return;
    }
    printf("[IC1 -> ESP32] FRAME: %02X-%02X-%02X-%02X-%02X-%02X (chk %s)\n",
           f[0], f[1], f[2], f[3], f[4], f[5], chk_ok ? "OK" : "ERR");
}

/* =========================================================================
 * Core 1 Real-Time Task: IC1 Bus (J1-9 SDA, J1-10 SCL, J1-13 IRQ) + Rotary
 * ========================================================================= */
static bool wait_scl_level(int target, uint32_t timeout_us) {
    int64_t t0 = esp_timer_get_time();
    while (gpio_get_level(PIN_IC1_SCL) != target) {
        if ((uint32_t)(esp_timer_get_time() - t0) > timeout_us) {
            return false;
        }
    }
    return true;
}

static void ic1_realtime_task(void *arg) {
    int prev_sda = gpio_get_level(PIN_IC1_SDA);
    int prev_scl = gpio_get_level(PIN_IC1_SCL);

    /* Rotary encoder quadrature state (Gray code on GPIO 32 / GPIO 33) */
    uint8_t prev_enc = ((gpio_get_level(PIN_ENC_A) & 1) << 1) | (gpio_get_level(PIN_ENC_B) & 1);
    int8_t  enc_accum = 0;
    int64_t last_enc_us = 0;

    int64_t last_dimmer_us = 0;
    int64_t irq_asserted_us = 0;
    int64_t key_ack_due_us = 0;
    bool    irq_active = false;
    uint8_t pending_tx[6] = {0};

    static const int8_t QUAD_TABLE[16] = {
         0, -1, +1,  0,
        +1,  0,  0, -1,
        -1,  0,  0, +1,
         0, +1, -1,  0
    };

    while (1) {
        int64_t now = esp_timer_get_time();

        /* 1. Poll Rotary Volume Encoder (J1-6 Green = GPIO 32, J1-7 Red = GPIO 33) */
        if ((now - last_enc_us) >= 200) {
            last_enc_us = now;
            uint8_t cur_enc = ((gpio_get_level(PIN_ENC_A) & 1) << 1) | (gpio_get_level(PIN_ENC_B) & 1);
            if (cur_enc != prev_enc) {
                int8_t step = QUAD_TABLE[(prev_enc << 2) | cur_enc];
                prev_enc = cur_enc;
                if (step != 0) {
                    enc_accum += step;
                    if (enc_accum >= 1 || enc_accum <= -1) {
                        fp_event_t ev = {
                            .type = EVT_ROTARY_STEP,
                            .rotary_delta = (enc_accum > 0) ? -1 : +1,
                        };
                        enc_accum = 0;
                        xQueueSend(g_evt_queue, &ev, 0);
                    }
                }
            }
        }

        /* 2. Check if we need to schedule an 0x81 transmission to IC1 */
        if (!irq_active && prev_scl == 1 && prev_sda == 1) {
            bool do_tx = false;
            if (g_send_key_ack && now >= key_ack_due_us) {
                g_send_key_ack = false;
                pending_tx[0] = 0x81;
                pending_tx[1] = 0x70;
                pending_tx[2] = 0x00;
                pending_tx[3] = 0x00;
                pending_tx[4] = 0x00;
                pending_tx[5] = 0x70;
                do_tx = true;
            } else if (g_force_dimmer_tx || (now - last_dimmer_us) >= 1000000) {
                g_force_dimmer_tx = false;
                last_dimmer_us = now;
                uint8_t d = g_disp_pwm;
                uint8_t b = g_btn_pwm;
                uint8_t s = g_pwr_state;
                pending_tx[0] = 0x81;
                pending_tx[1] = 0x50;
                pending_tx[2] = d;
                pending_tx[3] = b;
                pending_tx[4] = s;
                pending_tx[5] = (uint8_t)((0x50 + d + b + s) & 0xFF);
                do_tx = true;
            }

            if (do_tx) {
                gpio_set_level(PIN_IC1_IRQ, 0);
                irq_active = true;
                irq_asserted_us = now;
            }
        }

        /* 3. Watch for I2C START condition from IC1 (SDA falls 1->0 while SCL == 1) */
        int cur_sda = gpio_get_level(PIN_IC1_SDA);
        int cur_scl = gpio_get_level(PIN_IC1_SCL);

        if (cur_scl == 1 && prev_scl == 1 && prev_sda == 1 && cur_sda == 0) {
            if (wait_scl_level(0, 2000)) {
                uint8_t addr = 0;
                bool ok = true;
                for (int bit = 7; bit >= 0; bit--) {
                    if (!wait_scl_level(1, 2000)) { ok = false; break; }
                    esp_rom_delay_us(40);
                    if (gpio_get_level(PIN_IC1_SDA)) addr |= (1 << bit);
                    if (!wait_scl_level(0, 2000)) { ok = false; break; }
                }

                if (ok && (addr == 0x80 || addr == 0x81)) {
                    /* 9th clock pulse: Slave ACK */
                    esp_rom_delay_us(30);
                    gpio_set_level(PIN_IC1_SDA, 0);
                    if (wait_scl_level(1, 2000)) {
                        wait_scl_level(0, 2000);
                    }

                    if (addr == 0x80) {
                        /* IC1 Master Write -> ESP32 Slave Receive (5 payload bytes) */
                        gpio_set_level(PIN_IC1_SDA, 1);
                        uint8_t rx[6] = { 0x80, 0, 0, 0, 0, 0 };
                        for (int b = 1; b < 6 && ok; b++) {
                            uint8_t val = 0;
                            for (int bit = 7; bit >= 0; bit--) {
                                if (!wait_scl_level(1, 2000)) { ok = false; break; }
                                esp_rom_delay_us(40);
                                if (gpio_get_level(PIN_IC1_SDA)) val |= (1 << bit);
                                if (!wait_scl_level(0, 2000)) { ok = false; break; }
                            }
                            rx[b] = val;
                            if (!ok) break;
                            esp_rom_delay_us(30);
                            gpio_set_level(PIN_IC1_SDA, 0);
                            if (wait_scl_level(1, 2000)) {
                                wait_scl_level(0, 2000);
                            }
                            gpio_set_level(PIN_IC1_SDA, 1);
                        }
                        wait_scl_level(1, 2000);
                        esp_rom_delay_us(250);

                        if (ok) {
                            fp_event_t ev = {
                                .type = EVT_IC1_RX_FRAME,
                                .ack_mask = 0x3F,
                            };
                            memcpy(ev.frame, rx, 6);
                            xQueueSend(g_evt_queue, &ev, 0);

                            if ((rx[1] == 0x40 && (rx[2] | rx[3] | rx[4]) != 0) || rx[1] == 0x43) {
                                g_send_key_ack = true;
                                key_ack_due_us = esp_timer_get_time() + 30000;
                            }
                        }
                    } else {
                        /* addr == 0x81: IC1 Master Read <- ESP32 Slave Transmit (5 payload bytes) */
                        uint8_t ack_mask = 0x01;
                        for (int b = 1; b < 6 && ok; b++) {
                            uint8_t out_b = pending_tx[b];
                            for (int bit = 7; bit >= 0; bit--) {
                                esp_rom_delay_us(30);
                                gpio_set_level(PIN_IC1_SDA, (out_b >> bit) & 1);
                                if (!wait_scl_level(1, 2000)) { ok = false; break; }
                                if (!wait_scl_level(0, 2000)) { ok = false; break; }
                            }
                            esp_rom_delay_us(25);
                            gpio_set_level(PIN_IC1_SDA, 1);
                            if (!wait_scl_level(1, 2000)) { ok = false; break; }
                            esp_rom_delay_us(40);
                            if (gpio_get_level(PIN_IC1_SDA) == 0) {
                                ack_mask |= (1 << b);
                            }
                            if (!wait_scl_level(0, 2000)) { ok = false; break; }
                        }
                        wait_scl_level(1, 2000);
                        esp_rom_delay_us(200);
                        gpio_set_level(PIN_IC1_IRQ, 1);
                        irq_active = false;

                        fp_event_t ev = {
                            .type = EVT_IC1_TX_DONE,
                            .ack_mask = ack_mask,
                            .master_fallback = false,
                        };
                        memcpy(ev.frame, pending_tx, 6);
                        xQueueSend(g_evt_queue, &ev, 0);
                    }
                }
                gpio_set_level(PIN_IC1_SDA, 1);
            }
            cur_sda = gpio_get_level(PIN_IC1_SDA);
            cur_scl = gpio_get_level(PIN_IC1_SCL);
        }

        if (irq_active && (now - irq_asserted_us) > 25000) {
            gpio_set_level(PIN_IC1_IRQ, 1);
            irq_active = false;
        }

        prev_sda = cur_sda;
        prev_scl = cur_scl;
        esp_rom_delay_us(4);
    }
}

static void refresh_current_lcd(bool verbose) {
    if (g_use_custom_lcd) {
        int acks = lcd_send_frame(g_custom_lcd, false);
        if (verbose) {
            printf("[LCD 0x70] Updated screen -> CUSTOM_40B (ACKs: %d/52)\n", acks);
        }
        return;
    }

    const uint8_t *scr = SCREEN_RADIO;
    const char *name = "RADIO (FM1)";
    uint8_t custom[40];
    bool toggle_colon = true;

    switch (g_screen_idx % 7) {
        case 0: scr = SCREEN_RADIO; name = "RADIO"; break;
        case 1: scr = SCREEN_SOUND; name = "SOUND / MENU"; break;
        case 2: scr = SCREEN_PHONE; name = "PHONE"; break;
        case 3: scr = SCREEN_KEY1;  name = "PRESET KEY"; break;
        case 4: scr = SCREEN_CLOCK; name = "CLOCK"; break;
        case 5:
            memset(custom, 0xFF, sizeof(custom));
            scr = custom;
            toggle_colon = false;
            name = "ALL SEGMENTS ON (LAMP TEST)";
            break;
        case 6:
            memset(custom, 0x00, sizeof(custom));
            scr = custom;
            toggle_colon = false;
            name = "BLANK (ALL OFF)";
            break;
    }
    int acks = lcd_send_frame(scr, toggle_colon);
    if (verbose) {
        printf("[LCD 0x70] Updated screen -> %s (ACKs: %d/52)\n", name, acks);
    }
}

static int hex_val(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static void handle_command_line(const char *line) {
    if (strncmp(line, "!PWM ", 5) == 0) {
        unsigned int d = 0x1E, b = 0x64, s = 0x1F;
        if (sscanf(line + 5, "%x %x %x", &d, &b, &s) >= 2) {
            g_disp_pwm = (uint8_t)(d & 0xFF);
            g_btn_pwm  = (uint8_t)(b & 0xFF);
            g_pwr_state = (uint8_t)(s & 0xFF);
            g_force_dimmer_tx = true;
            printf("[DIMMER] Set DispPWM=0x%02X BtnPWM=0x%02X State=0x%02X\n",
                   g_disp_pwm, g_btn_pwm, g_pwr_state);
        }
    } else if (strncmp(line, "!SCR ", 5) == 0) {
        int idx = atoi(line + 5);
        g_use_custom_lcd = false;
        g_screen_idx = idx;
        refresh_current_lcd(true);
    } else if (strncmp(line, "!LCD ", 5) == 0) {
        const char *p = line + 5;
        int count = 0;
        uint8_t buf[40] = {0};
        while (*p && count < 40) {
            while (*p == ' ' || *p == '-') p++;
            int hi = hex_val(p[0]);
            int lo = (hi >= 0) ? hex_val(p[1]) : -1;
            if (hi < 0 || lo < 0) break;
            buf[count++] = (uint8_t)((hi << 4) | lo);
            p += 2;
        }
        if (count == 40) {
            memcpy(g_custom_lcd, buf, 40);
            g_use_custom_lcd = true;
            refresh_current_lcd(true);
        } else {
            printf("[ERR] !LCD expected 40 hex bytes, got %d\n", count);
        }
    }
}

void app_main(void) {
    esp_task_wdt_deinit();

    uart_config_t ucfg = {
        .baud_rate = 115200,
        .data_bits = UART_DATA_8_BITS,
        .parity    = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };
    uart_driver_install(UART_NUM_0, 2048, 0, 0, NULL, 0);
    uart_param_config(UART_NUM_0, &ucfg);

    gpio_config_t io_ptb4 = {
        .pin_bit_mask = (1ULL << PIN_IC1_PTB4),
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    gpio_config(&io_ptb4);

    gpio_config_t io_enc = {
        .pin_bit_mask = (1ULL << PIN_ENC_A) | (1ULL << PIN_ENC_B),
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    gpio_config(&io_enc);

    gpio_set_level(PIN_IC1_IRQ, 1);
    gpio_config_t io_irq = {
        .pin_bit_mask = (1ULL << PIN_IC1_IRQ),
        .mode = GPIO_MODE_INPUT_OUTPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    gpio_config(&io_irq);
    gpio_set_level(PIN_IC1_IRQ, 1);

    gpio_set_level(PIN_IC1_SDA, 1);
    gpio_set_level(PIN_IC1_SCL, 1);
    gpio_config_t io_ic1 = {
        .pin_bit_mask = (1ULL << PIN_IC1_SDA) | (1ULL << PIN_IC1_SCL),
        .mode = GPIO_MODE_INPUT_OUTPUT_OD,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    gpio_config(&io_ic1);
    gpio_set_level(PIN_IC1_SDA, 1);
    gpio_set_level(PIN_IC1_SCL, 1);

    gpio_set_level(PIN_LCD_SDA, 1);
    gpio_set_level(PIN_LCD_SCL, 1);
    gpio_config_t io_lcd = {
        .pin_bit_mask = (1ULL << PIN_LCD_SDA) | (1ULL << PIN_LCD_SCL),
        .mode = GPIO_MODE_INPUT_OUTPUT_OD,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    gpio_config(&io_lcd);
    gpio_set_level(PIN_LCD_SDA, 1);
    gpio_set_level(PIN_LCD_SCL, 1);

    vTaskDelay(pdMS_TO_TICKS(50));

    printf("\n============================================================\n");
    printf("Ford 6000 CD Bench Faceplate Emulator Ready!\n");
    printf("============================================================\n");

    g_evt_queue = xQueueCreate(32, sizeof(fp_event_t));
    xTaskCreatePinnedToCore(ic1_realtime_task, "ic1_rt", 4096, NULL, configMAX_PRIORITIES - 1, NULL, 1);

    refresh_current_lcd(true);

    int64_t last_colon_toggle = esp_timer_get_time();
    char cmd_buf[256];
    int  cmd_len = 0;

    while (1) {
        fp_event_t ev;
        if (xQueueReceive(g_evt_queue, &ev, pdMS_TO_TICKS(25)) == pdTRUE) {
            if (ev.type == EVT_IC1_RX_FRAME) {
                int prev_scr = g_screen_idx;
                print_decoded_buttons(ev.frame);
                if (!g_use_custom_lcd && g_screen_idx != prev_scr) {
                    refresh_current_lcd(true);
                }
            } else if (ev.type == EVT_IC1_TX_DONE) {
                printf("[ESP32 -> IC1] Slave-Read 0x81 OK: %02X-%02X-%02X-%02X-%02X-%02X (ACK mask=0x%02X)\n",
                       ev.frame[0], ev.frame[1], ev.frame[2], ev.frame[3], ev.frame[4], ev.frame[5], ev.ack_mask);
            } else if (ev.type == EVT_ROTARY_STEP) {
                g_volume += ev.rotary_delta;
                if (g_volume < 0)  g_volume = 0;
                if (g_volume > 30) g_volume = 30;
                printf("[ROTARY KNOB] %s -> Volume = %d / 30\n",
                       (ev.rotary_delta > 0) ? "CLOCKWISE (VOL +)" : "COUNTER-CLOCKWISE (VOL -)",
                       g_volume);
            }
        }

        int64_t now = esp_timer_get_time();
        if ((now - last_colon_toggle) >= 1000000) {
            last_colon_toggle = now;
            g_colon_on = !g_colon_on;
            refresh_current_lcd(false);
        }

        uint8_t ch;
        while (uart_read_bytes(UART_NUM_0, &ch, 1, 0) == 1) {
            if (ch == '\r' || ch == '\n') {
                if (cmd_len > 0) {
                    cmd_buf[cmd_len] = '\0';
                    handle_command_line(cmd_buf);
                    cmd_len = 0;
                }
            } else if (cmd_len > 0 || ch == '!') {
                if (cmd_len < (int)sizeof(cmd_buf) - 1) {
                    cmd_buf[cmd_len++] = (char)ch;
                }
            } else {
                /* Single-character interactive shortcuts */
                if (ch >= '1' && ch <= '5') {
                    g_use_custom_lcd = false;
                    g_screen_idx = ch - '1';
                    refresh_current_lcd(true);
                } else if (ch == 'a' || ch == 'A') {
                    g_use_custom_lcd = false;
                    g_screen_idx = 5;
                    refresh_current_lcd(true);
                } else if (ch == 'c' || ch == 'C') {
                    g_use_custom_lcd = false;
                    g_screen_idx = 6;
                    refresh_current_lcd(true);
                } else if (ch == '+' || ch == '=') {
                    g_disp_pwm = (g_disp_pwm + 4 <= 0x1E) ? (g_disp_pwm + 4) : 0x1E;
                    g_btn_pwm  = (g_btn_pwm + 15 <= 0x64) ? (g_btn_pwm + 15) : 0x64;
                    g_force_dimmer_tx = true;
                    printf("[DIMMER] Brightness UP -> DispPWM=0x%02X BtnPWM=0x%02X\n", g_disp_pwm, g_btn_pwm);
                } else if (ch == '-' || ch == '_') {
                    g_disp_pwm = (g_disp_pwm > 5) ? (g_disp_pwm - 4) : 0x05;
                    g_btn_pwm  = (g_btn_pwm > 18) ? (g_btn_pwm - 15) : 0x12;
                    g_force_dimmer_tx = true;
                    printf("[DIMMER] Brightness DOWN -> DispPWM=0x%02X BtnPWM=0x%02X\n", g_disp_pwm, g_btn_pwm);
                } else if (ch == 'o' || ch == 'O') {
                    g_pwr_state = (g_pwr_state == 0x1F) ? 0x13 : 0x1F;
                    g_force_dimmer_tx = true;
                    printf("[POWER] Toggled faceplate state -> 0x%02X (%s)\n",
                           g_pwr_state, (g_pwr_state == 0x1F) ? "ON" : "STANDBY OFF");
                }
            }
        }
    }
}
