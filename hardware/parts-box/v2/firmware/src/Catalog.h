#pragma once
#include <string>
#include <vector>

// The table of compartments, kept as the CSV file it came from: columns this firmware doesn't know stay as they are.
class Catalog {
 public:
  // Reads a CSV file. On an error the old table stays and the text says what is wrong; empty = fine.
  std::string load(const std::string &csv);
  std::string csv() const;
  std::string json() const;

  struct Part { std::string label, name; int count = -1; bool used = false; };   // count -1: not given
  Part at(int position, bool inner) const;
  // Changes one cell of a compartment. field: Label, Part, LCSC or Count. Empty text = fine.
  std::string set(int position, bool inner, const std::string &field, const std::string &value);

 private:
  using Row = std::vector<std::string>;
  int row(int position, bool inner) const;
  int col(const std::string &name) const;
  const std::string &cell(int r, int c) const;
  Row head_;
  std::vector<Row> rows_;
};

std::string jsonText(const std::string &s);   // with quotes
