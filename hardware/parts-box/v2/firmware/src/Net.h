#pragma once
#include <string>
#include "Box.h"

// Wi-Fi and web page.
void netBegin(Box &box);
void netLoop();
// Two short lines for the screen: where the page is, or how to connect the box to the Wi-Fi.
void netStatus(std::string &line1, std::string &line2);
