#pragma once
#include <stdint.h>
// The ESP32 sits in the stand of the screen, a ribbon cable goes to the sensors in the box.
// Wiring for an ESP32 (WROVER-E or WROOM). For another board change the pins here.
// Leave free: GPIO12 (must be low at start), GPIO16 and 17 (memory of the WROVER-E).

// Lid sensors QRE1113GR, in the order of LID_SENSORS in LidCode.h. Only GPIO32 to 39 can measure while Wi-Fi is on.
constexpr uint8_t PIN_LID[] = {36, 39, 34, 35, 32};
constexpr uint8_t PIN_LID_LED = 25;         // transistor that switches the infrared LEDs of all sensors, high = on
constexpr int LID_THRESHOLD = 600;          // of 4095, until the box has learned its own values
constexpr int LID_CONTRAST = 300;           // smallest difference between plastic and window that is accepted

// 3.5 inch KeDei screen
constexpr uint8_t PIN_SCK = 18, PIN_MISO = 19, PIN_MOSI = 23;
constexpr uint8_t PIN_LCD_CS = 26, PIN_TOUCH_CS = 27;
constexpr uint8_t PIN_TOUCH_IRQ = 4;        // low while the screen is touched. Only used by the screen test
constexpr uint32_t LCD_SPI_HZ = 20000000;   // 26.7 MHz also worked on the table. On other boards more than 25 MHz failed
constexpr uint8_t LCD_DRIVE = 1;            // strength of the signals, 0 to 3, the ESP32 normally has 2. Less disturbs less
constexpr bool SCREEN_UPSIDE_DOWN = true;   // true = socket strips at the top, as in the stand. false = at the bottom

// 1.3 inch OLED
constexpr uint8_t PIN_SDA = 21, PIN_SCL = 22, OLED_ADDRESS = 0x3C;

// Name in the network: http://partsbox.local. Can be changed on the web page, each box needs its own.
constexpr char DEFAULT_NAME[] = "partsbox";
