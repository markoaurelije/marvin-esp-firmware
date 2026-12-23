#pragma once
#include <Arduino.h>

// HTTP digest authentication (RFC 2617, qop=auth) against a stored hash.
// Only used on the ESP32: its WebServer can check digest logins only with the
// plain password, and we store just the hash. The ESP8266 core does this itself.
namespace digest {

// MD5(user:realm:password), the same value as ESP8266WebServer::credentialHash().
String credentialHash(const String& user, const String& realm, const String& password);

// Checks an "Authorization: Digest ..." header value.
bool verify(const String& header, const String& method, const String& path, const String& user,
            const String& realm, const String& hash, const String& nonce);

}  // namespace digest
