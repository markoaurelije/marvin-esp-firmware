#!/bin/sh
# Builds and runs the checks that don't need an ESP32. Pictures go to the folder given, or to test/out.
set -e
cd "$(dirname "$0")"
out=${1:-out}; mkdir -p "$out"
c++ -std=c++17 -Wall -Wextra -O1 -fsanitize=address,undefined -o "$out/host_test" host_test.cpp ../src/Canvas.cpp ../src/Page.cpp ../src/Catalog.cpp
"$out/host_test" ../../../compartments.csv "$out"
