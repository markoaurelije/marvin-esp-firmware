# Native arm64 build environment for the ESP8266 and ESP32 firmware.
# Needed because PlatformIO's macOS xtensa toolchain is x86_64-only (Rosetta),
# while the Linux toolchain has an aarch64 build.
FROM python:3.12-slim
# intelhex: needed by the esptool that PlatformIO uses for the ESP32.
RUN pip install --no-cache-dir platformio==6.1.18 intelhex==2.3.0
WORKDIR /proj
