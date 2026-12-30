// Runs on the computer: checks the catalog and the lid code, and writes pictures of the screen pages.
// ./test/run.sh
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include "../src/LidCode.h"
#include "../src/Page.h"

#define CHECK(x) do { if (!(x)) { printf("FAILED line %d: %s\n", __LINE__, #x); exit(1); } } while (0)

static void picture(const char *file, int w, int h, const PageData &d, bool mono) {
  Canvas c(w, 16);                                   // in strips, as on the ESP32
  std::ofstream f(file, std::ios::binary);
  int z = mono ? 6 : 1;
  f << "P6 " << w * z << " " << h * z << " 255\n";
  for (int y = 0; y < h; y++) {
    if (y % 16 == 0) { c.startStrip(y); drawPage(c, w, h, d); }
    for (int k = 0; k < z; k++)
      for (int x = 0; x < w * z; x++) {
        uint16_t p = c.row(y)[x / z];
        if (mono) p = (p >> 5 & 63) >= 32 ? 0xFFFF : 0;
        f.put((p >> 11) * 255 / 31).put((p >> 5 & 63) * 255 / 63).put((p & 31) * 255 / 31);
      }
  }
}

int main(int, char **argv) {
  std::string out = argv[2];
  std::stringstream s; s << std::ifstream(argv[1]).rdbuf();
  Catalog cat;
  CHECK(cat.load(s.str()) == "");
  CHECK(cat.at(5, true).label == "4k7 1206" && cat.at(5, true).count == 18);
  CHECK(cat.at(7, true).used && !cat.at(0, true).used);
  Catalog again; CHECK(again.load(cat.csv()) == "" && again.csv() == cat.csv());
  CHECK(cat.set(5, true, "Count", "17") == "" && cat.at(5, true).count == 17);
  CHECK(cat.set(5, true, "Count", "-1") != "" && cat.set(5, true, "Ring", "x") != "" && cat.set(24, true, "Count", "1") != "");
  CHECK(cat.set(5, true, "Part", "a \"b\", c") == "" && again.load(cat.csv()) == "" && again.at(5, true).name == "a \"b\", c");
  std::string before = cat.csv();
  for (const char *bad : {"", "Position,Ring\n1,inner\n", "Position,Ring,Label,Part,Count\n1,middle,a,b,1\n", "Position,Ring,Label,Part,Count\n24,inner,a,b,1\n",
                          "Position,Ring,Label,Part,Count\n1,inner,a,b,many\n", "Position,Ring,Label,Part,Count\n1,inner,a,b,1\n1,inner,c,d,1\n", "Position,Ring,Label,Part,Count\n1,inner,a,b,1,2,3\n"})
    CHECK(cat.load(bad) != "" && cat.csv() == before);
  CHECK(again.load("\xEF\xBB\xBFPosition;Ring;Label;Part;Count\r\n3;outer;USB-C;socket, 12 pins;4\r\n") == "" && again.at(3, false).name == "socket, 12 pins" && again.at(3, false).count == 4);
  CHECK(jsonText("a\"\\\n") == "\"a\\\"\\\\\\u000a\"");
  CHECK(lidPosition(0) == -1 && lidPosition(31) == -1 && lidClicks(23, 1) == 2 && lidClicks(1, 23) == -2 && lidClicks(0, 12) == 12);
  for (int p = 0; p < 24; p++) CHECK(lidPosition(lidBits(p)) == p);

  PageData d;
  cat.load(s.str());
  auto show = [&](const char *name, int pos) {
    d.position = pos; d.inner = cat.at(pos, true); d.outer = cat.at(pos, false);
    picture((out + "/big_" + name + ".ppm").c_str(), 480, 320, d, false);
    picture((out + "/small_" + name + ".ppm").c_str(), 128, 64, d, true);
  };
  d.address = "partsbox.local"; d.address2 = "192.168.1.50";
  show("open", 14); show("closed", 0); show("between", -1); show("absent", LID_ABSENT);
  d.find = "4k7 1206"; d.findPosition = 5;
  show("find", 2); show("found", 5); show("find_left", 9);
  d.message = "12345678"; d.message2 = "Update, user: ota";
  show("message", 14);
  puts("all checks passed");
}
