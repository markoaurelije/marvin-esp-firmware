#include "Catalog.h"
#include <cstdio>
#include <cstdlib>

static const int POSITIONS = 24;
static const size_t MAX_CELL = 120;

static std::vector<std::vector<std::string>> parse(const std::string &s) {
  std::vector<std::vector<std::string>> rows(1, std::vector<std::string>(1));
  bool quoted = false;
  size_t i = s.compare(0, 3, "\xEF\xBB\xBF") == 0 ? 3 : 0;      // mark that Excel puts in front
  char sep = s.substr(0, s.find('\n')).find(';') != std::string::npos ? ';' : ',';   // Excel in many countries
  for (; i < s.size(); i++) {
    char c = s[i];
    std::string &cell = rows.back().back();
    if (quoted) {
      if (c != '"') cell += c;
      else if (i + 1 < s.size() && s[i + 1] == '"') { cell += '"'; i++; }
      else quoted = false;
    } else if (c == '"') quoted = true;
    else if (c == sep) rows.back().emplace_back();
    else if (c == '\n') rows.emplace_back(1);
    else if (c != '\r') cell += c;
  }
  if (rows.back().size() == 1 && rows.back()[0].empty()) rows.pop_back();
  return rows;
}

// A whole number from 0 to max, or -1.
static int number(const std::string &s, int max) {
  if (s.empty() || s.size() > 6) return -1;
  for (char c : s) if (c < '0' || c > '9') return -1;
  int n = atoi(s.c_str());
  return n <= max ? n : -1;
}

std::string Catalog::load(const std::string &text) {
  auto rows = parse(text);
  if (rows.empty()) return "The file is empty.";
  Catalog c;
  c.head_ = rows[0];
  for (auto &h : c.head_)
    if (h.compare(0, 4, "For ") == 0) h = "Count";               // name of this column in the list of version 1
  for (const char *need : {"Position", "Ring", "Label", "Part", "Count"})
    if (c.col(need) < 0) return std::string("The column \"") + need + "\" is missing.";
  for (size_t i = 1; i < rows.size(); i++) {
    auto &r = rows[i];
    std::string line = "Line " + std::to_string(i + 1) + ": ";
    if (r.size() == 1 && r[0].empty()) continue;
    if (r.size() > c.head_.size()) return line + "too many columns.";
    r.resize(c.head_.size());
    for (auto &x : r) if (x.size() > MAX_CELL) return line + "a text is too long.";
    int p = number(r[c.col("Position")], POSITIONS - 1);
    const std::string &ring = r[c.col("Ring")], &n = r[c.col("Count")];
    if (p < 1) return line + "the position must be 1 to 23.";
    if (ring != "inner" && ring != "outer") return line + "the ring must be inner or outer.";
    if (!n.empty() && number(n, 99999) < 0) return line + "the count must be a whole number.";
    if (c.row(p, ring == "inner") >= 0) return line + "this compartment is in the list twice.";
    c.rows_.push_back(r);
  }
  if (c.rows_.empty()) return "There are no compartments in the file.";
  *this = c;
  return "";
}

int Catalog::col(const std::string &name) const {
  for (size_t i = 0; i < head_.size(); i++) if (head_[i] == name) return i;
  return -1;
}

int Catalog::row(int position, bool inner) const {
  int p = col("Position"), r = col("Ring");
  for (size_t i = 0; i < rows_.size(); i++)
    if (atoi(rows_[i][p].c_str()) == position && (rows_[i][r] == "inner") == inner) return i;
  return -1;
}

const std::string &Catalog::cell(int r, int c) const {
  static const std::string none;
  return r < 0 || c < 0 ? none : rows_[r][c];
}

Catalog::Part Catalog::at(int position, bool inner) const {
  Part p;
  int r = row(position, inner);
  p.label = cell(r, col("Label"));
  p.name = cell(r, col("Part"));
  p.count = number(cell(r, col("Count")), 99999);
  p.used = !p.label.empty();
  return p;
}

std::string Catalog::set(int position, bool inner, const std::string &field, const std::string &value) {
  if (field != "Label" && field != "Part" && field != "LCSC" && field != "Count") return "Unknown field.";
  int c = col(field);
  if (c < 0) return "The list has no column \"" + field + "\".";
  if (position < 1 || position >= POSITIONS) return "Unknown compartment.";
  if (value.size() > MAX_CELL) return "The text is too long.";
  for (char x : value) if ((unsigned char)x < 32) return "The text must be a single line.";
  if (field == "Count" && !value.empty() && number(value, 99999) < 0) return "The count must be a whole number.";
  int r = row(position, inner);
  if (r < 0) {
    rows_.emplace_back(head_.size());
    r = rows_.size() - 1;
    rows_[r][col("Position")] = std::to_string(position);
    rows_[r][col("Ring")] = inner ? "inner" : "outer";
  }
  rows_[r][c] = value;
  return "";
}

std::string Catalog::csv() const {
  std::string out;
  auto line = [&](const Row &r) {
    for (size_t i = 0; i < r.size(); i++) {
      if (i) out += ',';
      if (r[i].find_first_of(",;\"\n") == std::string::npos) { out += r[i]; continue; }
      out += '"';
      for (char c : r[i]) { if (c == '"') out += '"'; out += c; }
      out += '"';
    }
    out += '\n';
  };
  line(head_);
  for (auto &r : rows_) line(r);
  return out;
}

std::string jsonText(const std::string &s) {
  std::string o = "\"";
  for (char c : s) {
    if (c == '"' || c == '\\') { o += '\\'; o += c; }
    else if ((unsigned char)c < 32) { char b[8]; snprintf(b, sizeof b, "\\u%04x", c); o += b; }
    else o += c;
  }
  return o + "\"";
}

std::string Catalog::json() const {
  std::string o = "[";
  for (size_t r = 0; r < rows_.size(); r++) {
    o += r ? ",{" : "{";
    for (size_t c = 0; c < head_.size(); c++) o += (c ? "," : "") + jsonText(head_[c]) + ":" + jsonText(rows_[r][c]);
    o += "}";
  }
  return o + "]";
}
