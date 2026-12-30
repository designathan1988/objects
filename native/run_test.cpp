// Runs as one body against studio/js/run.js: triangles, area, texture and the depth of a hole, along three paths. Then how long a finished wall takes.
// Usage: city_objects_run [root]     reads reference/runs.json, which `node tools/run_test.mjs --gold` writes
#include <chrono>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <map>
#include <sstream>

#include "finish.h"
#include "run.h"

using namespace city::objects::recipes;

namespace {
std::string text_of(const std::filesystem::path& p) {
  std::ifstream in(p, std::ios::binary);
  std::ostringstream all;
  all << in.rdbuf();
  return all.str();
}
double number(const Json* j, const char* key) {
  const Json* const v = j ? j->find(key) : nullptr;
  return v && v->kind == Json::Kind::number ? v->number : 0;
}
}  // namespace

int main(int count, char** words) {
  const std::filesystem::path root = count > 1 ? words[1] : CITY_ROOT;
  Json index, gold, book;
  if (Json::read(text_of(root / "objects/index.json"), index) || Json::read(text_of(root / "reference/runs.json"), gold) || Json::read(text_of(root / "objects/materials.json"), book)) return std::printf("a file cannot be read\n"), 1;
  const std::map<std::string, std::vector<Spot>> paths{{"left", {{-6, -3}, {-6, 4}, {3, 4}}}, {"right", {{-6, 4}, {-6, -3}, {3, -3}}}, {"ring", {{-4, 4}, {5, 4}, {5, -4}, {-4, -4}, {-4, 4}}}};
  Run run;
  long faults = 0, seen = 0, runs = 0;
  double most = 0, all = 0;
  for (const Json& o : index.find("objects")->items) {
    const std::string id = o.find("id")->text;
    const Json* const same = gold.find(id);
    Recipe recipe;
    if (!same || Recipe::read(text_of(root / o.find("path")->text), recipe)) continue;
    ++runs;
    for (const auto& [name, path] : paths) {
      const std::vector<Place> list = places(path);
      std::vector<Bite> bites;
      if (name == "left") bites.push_back({1, {{-1, 0.9}, {1, 0.9}, {1, 1.7}, {-1, 1.7}}});
      Ask ask;
      ask.seed = 1;
      const auto start = std::chrono::steady_clock::now();
      if (Fault f = run.make(recipe, ask, list, 0, bites)) {
        ++faults;
        std::printf("%s %s: %s\n", id.c_str(), name.c_str(), f.text.c_str());
        continue;
      }
      const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count();
      all += ms;
      most = std::max(most, ms);
      double area = 0, laid = 0;
      for (const Bucket& b : run.buckets())
        for (std::size_t k = 0; k < b.index.size(); k += 3) {
          double p[3][3], uv = 0;
          for (std::size_t c = 0; c < 3; ++c) {
            const std::size_t v = b.index[k + c];
            for (std::size_t j = 0; j < 3; ++j) p[c][j] = b.position[v * 3 + j];
            uv += static_cast<double>(b.uv[v * 2]) + static_cast<double>(b.uv[v * 2 + 1]);
          }
          double e[3], f[3];
          for (std::size_t j = 0; j < 3; ++j) e[j] = p[1][j] - p[0][j], f[j] = p[2][j] - p[0][j];
          const double s = std::hypot(e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]) / 2;
          area += s;
          laid += s * uv / 3;
        }
      ++seen;
      const std::vector<Json>& g = same->find(name)->items;
      const double n = static_cast<double>(run.triangles());
      const bool holed = !bites.empty() && g.size() > 3;
      // A cut that runs along an edge may leave a sliver on one side or the other, and a face at 45 degrees takes its texture from either axis: the last decimal decides.
      // An outline with two holes alike may be cut into other triangles (water_barrier: 0.7 % of its area).
      if (std::abs(n - g[0].number) > 0.003 * n || std::abs(area - g[1].number) > 8e-3 * area + 2e-3 || std::abs(laid - g[2].number) > 0.06 * std::abs(laid) + 0.05 || (holed && (std::abs(bites[0].front - g[3].number) > 2e-4 || std::abs(bites[0].back - g[4].number) > 2e-4))) {
        ++faults;
        std::printf("%s %s: %g triangles, %.3f m2, texture %.2f; the studio %g, %.3f, %.2f\n", id.c_str(), name.c_str(), n, area, laid, g[0].number, g[1].number, g[2].number);
      }
    }
  }
  std::printf("%ld runs, %ld walls put together, %ld faults; %.2f ms on average, at most %.1f\n", runs, seen, faults, all / static_cast<double>(std::max(1L, seen)), most);
  // a tower's wall nine metres high with a door and a slit, bare and finished
  std::map<std::string, Wear, std::less<>> wears;
  for (const Json& m : book.find("materials")->items) {
    const Json* const own = m.find("wear");
    wears.emplace(m.find("name")->text, Wear{own && own->find("round") ? number(own, "round") : Wear::usual_round(m.find("finish") ? m.find("finish")->text : ""), number(own, "chip"), number(own, "uneven"), m.find("weather") != nullptr, m.find("soft") != nullptr, m.find("soft") && m.find("soft")->text == "crown"});
  }
  Recipe wall;
  if (Recipe::read(text_of(root / "objects/objects/build/wall_battered.json"), wall)) return 1;
  Ask ask;
  ask.seed = 1;
  ask.choose("h", 9.0), ask.choose("t", 1.4), ask.choose("front_lean", 0.05), ask.choose("plinth", 1.1), ask.choose("cordon", 0.0), ask.choose("front", "castle_squared_gold_dark"), ask.choose("back", "castle_squared_gold_dark");
  const std::vector<Spot> ring{{-3.4, 3.4}, {3.4, 3.4}, {3.4, -3.4}, {-3.4, -3.4}, {-3.4, 3.4}};
  const std::vector<Place> list = places(ring);
  Finisher finisher;
  double bare = 1e9, done = 1e9;
  for (int turn = 0; turn < 5; ++turn) {
    std::vector<Bite> bites{{0, {{-0.9, -0.5}, {0.9, -0.5}, {0.9, 2.5}, {-0.9, 2.5}}}, {1, {{-0.8, 1.4}, {0.8, 1.4}, {0.8, 2.3}, {-0.8, 2.3}}}};
    const auto start = std::chrono::steady_clock::now();
    if (Fault f = run.make(wall, ask, list, 0, bites)) return std::printf("%s\n", f.text.c_str()), 1;
    const auto then = std::chrono::steady_clock::now();
    finisher.make(run.buckets(), run.spans(), [&](std::string_view name) { const auto it = wears.find(name); return it == wears.end() ? Wear{} : it->second; }, {64800, 0, 1, true});
    bare = std::min(bare, std::chrono::duration<double, std::milli>(then - start).count());
    done = std::min(done, std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - then).count());
  }
  std::printf("a tower's wall with two openings: %zu triangles in %.2f ms, finished %zu in %.0f ms\n", run.triangles(), bare, finisher.triangles(), done);
  return faults ? 1 : 0;
}
