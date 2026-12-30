#pragma once
#include <functional>
#include <string>
#include "Catalog.h"
#include "LidSensor.h"

// The state of the box, shared by the screen and the web page.
struct Box {
  Catalog catalog;
  LidSensor lid;
  uint32_t revision = 1;         // goes up with every change of the catalog
  int findPosition = 0;          // 0 = nothing is looked for
  bool findInner = false;

  std::string message, message2; // shown instead of the page: one big and one small line, empty = the page
  std::function<void()> redraw;  // at once, for work that stops the loop

  void begin();
  bool save();                   // catalog to the flash
};
