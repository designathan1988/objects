// The finish of every object against studio/js/wear.js: within its triangles, whole numbers, as many triangles as the studio draws, and how long it takes.
// Usage: city_objects_finish [root] [share/of] [ids...]     reads reference/finish.json, which `node tools/finish_all.mjs --gold` writes
#include <chrono>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <map>
#include <set>
#include <sstream>

#include "finish.h"

using namespace city::objects::recipes;

namespace {
std::string text_of(const std::filesystem::path& p) {
  std::ifstream in(p, std::ios::binary);
  std::ostringstream all;
  all << in.rdbuf();
  return all.str();
}
double number(const Json* j, const char* key, double other = 0) {
  const Json* const v = j ? j->find(key) : nullptr;
  return v && v->kind == Json::Kind::number ? v->number : other;
}
}  // namespace

int main(int count, char** words) {
  const std::filesystem::path root = count > 1 ? words[1] : CITY_ROOT;
  std::set<std::string> only(words + std::min(count, 2), words + count);
  long part = 1, parts = 1, k = 0;
  if (count > 2 && std::sscanf(words[2], "%ld/%ld", &part, &parts) == 2) only.erase(words[2]);
  Json index, book, gold;
  if (Json::read(text_of(root / "objects/index.json"), index) || Json::read(text_of(root / "objects/materials.json"), book) || Json::read(text_of(root / "reference/finish.json"), gold)) return std::printf("a file cannot be read\n"), 1;
  std::map<std::string, Wear, std::less<>> wears;
  for (const Json& m : book.find("materials")->items) {
    Wear w;
    const Json* const own = m.find("wear");
    const Json* const finish = m.find("finish");
    w.round = number(own, "round", Wear::usual_round(finish ? std::string_view(finish->text) : std::string_view{}));
    w.chip = number(own, "chip");
    w.uneven = number(own, "uneven");
    w.masks = m.find("weather") != nullptr;
    w.soft = m.find("soft") != nullptr;
    w.crown = w.soft && m.find("soft")->text == "crown";
    wears.emplace(m.find("name")->text, w);
  }
  const auto of = [&](std::string_view name) {
    const auto it = wears.find(name);
    return it == wears.end() ? Wear{} : it->second;
  };
  Built built;
  Details details;
  Mesh mesh;
  Finisher finisher;
  long faults = 0, seen = 0, unlike = 0;
  double whole = 0, worst = 0;
  std::string slowest;
  for (const Json& o : index.find("objects")->items) {
    const std::string id = o.find("id")->text;
    if ((!only.empty() && !only.count(id)) || k++ % parts != part - 1) continue;
    Recipe recipe;
    if (Recipe::read(text_of(root / o.find("path")->text), recipe)) continue;
    Ask ask;
    ask.seed = 1;
    if (recipe.place() == "run") ask.len = 3, ask.turn = 0;
    if (recipe.details(ask, details) || recipe.build(ask, built)) continue;
    const Json* const same = gold.find(id);
    for (std::size_t level = 0; level < 3; ++level) {
      if (mesh.make(built, static_cast<int>(level), details.each)) continue;
      const double most = o.find("most")->items[level].number, bare = static_cast<double>(mesh.triangles());
      const auto start = std::chrono::steady_clock::now();
      finisher.make(mesh, of, {most, static_cast<int>(level), 1, true});
      const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count(), n = static_cast<double>(finisher.triangles());
      ++seen;
      if (level == 0) {
        whole += ms;
        if (ms > worst) worst = ms, slowest = id;
      }
      bool whole_numbers = true;
      for (const Bucket& b : finisher.buckets()) {
        for (const float x : b.position.all()) whole_numbers = whole_numbers && std::isfinite(x);
        for (const float x : b.normal.all()) whole_numbers = whole_numbers && std::isfinite(x);
        if (b.colour.size() * 3 != b.position.size() * 4) whole_numbers = false;
      }
      if (!whole_numbers) std::printf("%s level %zu: numbers that are none\n", id.c_str(), level), ++faults;
      if (n > std::max(most, bare) * 1.02) std::printf("%s level %zu: %.0f triangles, it may have %.0f\n", id.c_str(), level, n, most), ++faults;
      if (same && std::fabs(same->items[level].number - n) > std::max(12.0, 0.04 * n)) std::printf("%s level %zu: %.0f triangles, the studio draws %.0f\n", id.c_str(), level, n, same->items[level].number), ++unlike;
      if (!only.empty()) std::printf("%s level %zu: %.0f -> %.0f triangles in %.1f ms\n", id.c_str(), level, bare, n, ms);
    }
  }
  std::printf("%ld meshes finished, %ld faults, %ld unlike the studio; near: %.1f ms on average, most %.1f (%s)\n", seen, faults, unlike, whole / std::max(1.0, static_cast<double>(seen) / 3), worst, slowest.c_str());
  return faults ? 1 : 0;
}
