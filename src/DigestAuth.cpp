#ifdef ESP32
#include "DigestAuth.h"
#include <MD5Builder.h>

namespace {

String md5(const String& s) {
  MD5Builder b;
  b.begin();
  b.add(s);
  b.calculate();
  return b.toString();
}

// Value of a name=value or name="value" pair, "" if missing.
String param(const String& h, const String& name) {
  const String key = name + "=";
  int at = h.indexOf(key);
  // Whole names only: "nonce" must not match inside "cnonce".
  while (at > 0 && h[at - 1] != ' ' && h[at - 1] != ',') at = h.indexOf(key, at + 1);
  if (at < 0) return "";
  int from = at + key.length();
  const bool quoted = h[from] == '"';
  if (quoted) from++;
  int to = h.indexOf(quoted ? '"' : ',', from);
  if (to < 0) {
    if (quoted) return "";
    to = h.length();
  }
  String v = h.substring(from, to);
  v.trim();
  return v;
}

}  // namespace

namespace digest {

String credentialHash(const String& user, const String& realm, const String& password) {
  return md5(user + ":" + realm + ":" + password);
}

bool verify(const String& header, const String& method, const String& path, const String& user,
            const String& realm, const String& hash, const String& nonce) {
  if (!nonce.length() || !hash.length() || !header.startsWith("Digest ")) return false;
  const String h = header.substring(7);
  if (param(h, "username") != user || param(h, "realm") != realm) return false;
  if (param(h, "nonce") != nonce || param(h, "qop") != "auth") return false;
  const String uri = param(h, "uri");
  if (uri != path && !uri.startsWith(path + "?")) return false;
  const String expected = md5(hash + ":" + nonce + ":" + param(h, "nc") + ":" +
                              param(h, "cnonce") + ":auth:" + md5(method + ":" + uri));
  return expected.equalsConstantTime(param(h, "response"));
}

}  // namespace digest
#endif  // ESP32
