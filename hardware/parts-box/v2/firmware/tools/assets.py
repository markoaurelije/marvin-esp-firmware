"""Before each build: packs the web page and the first catalog into include/assets.h."""
import gzip, os
Import("env")
root = env["PROJECT_DIR"]


def array(name, data):
    return "static const uint8_t %s[] PROGMEM = {%s};\nstatic const size_t %s_SIZE = %d;\n" % (name, ",".join(map(str, data)), name, len(data))


page = open(os.path.join(root, "web", "index.html"), "rb").read()
table = open(os.path.join(root, "..", "..", "compartments.csv"), "rb").read()
text = "// Made by tools/assets.py, do not edit.\n#pragma once\n#include <Arduino.h>\n" + array("PAGE_GZ", gzip.compress(page, 9, mtime=0)) + array("FIRST_CATALOG", table)
path = os.path.join(root, "include", "assets.h")
if not os.path.exists(path) or open(path).read() != text:
    open(path, "w").write(text)
