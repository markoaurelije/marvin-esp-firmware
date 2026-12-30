#pragma once
#include <string>
#include "Canvas.h"
#include "Catalog.h"

// What the screen shows. Knows nothing about the screen itself except its size.
struct PageData {
  int position = -1;                 // 0 = closed, 1 to 23, -1 = between two clicks, LID_ABSENT = no box
  Catalog::Part inner, outer;
  std::string address;               // where the web page is, or how to set up the Wi-Fi
  std::string address2;
  std::string message, message2;     // instead of everything else
  std::string find;                  // label that is looked for, empty = none
  int findPosition = 0;
};

void drawPage(Canvas &c, int width, int height, const PageData &d);
