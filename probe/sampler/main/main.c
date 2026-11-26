// Faceplate sampler: passive logic analyser on the BENCH ESP32 (step 2, in-car faceplate session).
// Wraps ok-home/logic_analyzer in CLI mode: the host script tools/la_capture.py sends the channel
// config (tools/la_cfg.json) over UART0 at 921600 and receives a raw .bin for PulseView.
// Input-only: every channel GPIO is configured as an input by the component; nothing is driven.
#include "logic_analyzer_cli.h"

void app_main(void)
{
    logic_analyzer_cli();
}
