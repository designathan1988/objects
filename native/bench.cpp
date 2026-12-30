// How long an object takes to be built again, one thread. Usage: city_objects_bench [project folder] [--turns N] [--len metres] [--level L] [id ...]
// Each recipe at its own values and at its greatest, near level: `build` works out the parts, `mesh` their triangles; medians over many
// turns with the same Built and Mesh, as while a handle is dragged. `quickest` is the turn that no other program disturbed; `1 in 20` is as
// slow or slower. `first` is one turn with new ones, whose memory is not there yet.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <thread>
#include <vector>

#include "mesh.h"
#include "recipe.h"

#ifndef CITY_ROOT
#define CITY_ROOT ".."
#endif

namespace {

using namespace city::objects::recipes;
using Clock = std::chrono::steady_clock;

struct Line {
  std::string id;
  double build = 0, mesh = 0, together = 0, quickest = 0, worst = 0, first = 0, details = 0;
  std::size_t parts = 0, triangles = 0, vertices = 0;
};

double since(Clock::time_point t) { return std::chrono::duration<double, std::milli>(Clock::now() - t).count(); }
double at(std::vector<double>& v, double share) {
  if (v.empty()) return 0;
  std::sort(v.begin(), v.end());
  return v[std::min(v.size() - 1, static_cast<std::size_t>(static_cast<double>(v.size()) * share))];
}

/// False when the recipe cannot be built so.
bool time(const Recipe& recipe, const Ask& ask, int turns, int level, Line& out) {
  Details details;
  if (recipe.details(ask, details)) return false;
  {
    const auto t = Clock::now();
    Built built;
    Mesh mesh;
    if (recipe.build(ask, built) || mesh.make(built, level, details.each)) return false;
    out.first = since(t);
    out.parts = built.parts.size();
    out.triangles = mesh.triangles();
    out.vertices = mesh.vertices();
  }
  Built built;
  Mesh mesh;
  std::vector<double> builds, meshes, both, rest;
  for (int k = 0; k < turns + 5; ++k) {
    const auto a = Clock::now();
    if (recipe.build(ask, built)) return false;
    const auto b = Clock::now();
    if (mesh.make(built, level, details.each)) return false;
    const auto c = Clock::now();
    if (recipe.details(ask, details)) return false;
    const double d = since(c);
    if (k < 5) continue;  // the memory grows in the first
    builds.push_back(std::chrono::duration<double, std::milli>(b - a).count());
    meshes.push_back(std::chrono::duration<double, std::milli>(c - b).count());
    both.push_back(std::chrono::duration<double, std::milli>(c - a).count());
    rest.push_back(d);
  }
  out.build = at(builds, 0.5);
  out.mesh = at(meshes, 0.5);
  out.together = at(both, 0.5);
  out.quickest = both.front();  // `at` has sorted them
  out.worst = at(both, 0.95);
  out.details = at(rest, 0.5);
  return true;
}

void table(const char* title, std::vector<Line>& lines) {
  if (lines.empty()) return;
  std::sort(lines.begin(), lines.end(), [](const Line& a, const Line& b) { return a.together > b.together; });
  std::printf("\n%s\n%-22s %6s %9s %9s  %8s %8s %8s  %8s %8s %8s\n", title, "ms", "parts", "triangles", "vertices", "build", "mesh", "together", "quickest", "1 in 20", "first");
  std::vector<double> all, details;
  std::size_t over = 0, over_undisturbed = 0;
  double worst_undisturbed = 0;
  for (const Line& l : lines) {
    std::printf("%-22s %6zu %9zu %9zu  %8.3f %8.3f %8.3f  %8.3f %8.3f %8.3f\n", l.id.c_str(), l.parts, l.triangles, l.vertices, l.build, l.mesh, l.together, l.quickest, l.worst, l.first);
    all.push_back(l.together);
    details.push_back(l.details);
    over += l.together > 1;
    over_undisturbed += l.quickest > 1;
    worst_undisturbed = std::max(worst_undisturbed, l.quickest);
  }
  const double middle = at(all, 0.5), worst = all.back();
  std::printf("%zu objects: median %.3f ms, worst %.3f ms (%s), %zu over 1 ms; undisturbed: worst %.3f ms, %zu over 1 ms; `details`, not counted above: median %.3f ms, worst %.3f ms\n", lines.size(), middle, worst, lines.front().id.c_str(), over, worst_undisturbed, over_undisturbed, at(details, 0.5), at(details, 1));
}

std::string machine() {
  std::ifstream in("/proc/cpuinfo");
  for (std::string line; std::getline(in, line);)
    if (line.starts_with("model name")) return line.substr(line.find(':') + 2);
  return "a machine that does not say its name";
}
/// How many programs wanted a core in the last minute: with more of them than cores the times below are too long.
std::string busy() {
  std::ifstream in("/proc/loadavg");
  std::string load;
  return in >> load ? load : "unknown";
}

}  // namespace

int main(int count, char** words) {
  std::filesystem::path root = CITY_ROOT;
  std::vector<std::string> wanted;
  int turns = 300, level = 0;
  double len = 3;
  for (int k = 1; k < count; ++k) {
    const std::string w = words[k];
    if (w == "--turns" && k + 1 < count) turns = std::max(1, std::atoi(words[++k]));
    else if (w == "--len" && k + 1 < count) len = std::atof(words[++k]);
    else if (w == "--level" && k + 1 < count) level = std::atoi(words[++k]);
    else if (std::filesystem::is_directory(w)) root = w;
    else wanted.push_back(w);
  }
  std::vector<std::filesystem::path> files;
  std::error_code wrong;
  for (std::filesystem::recursive_directory_iterator it(root / "objects" / "objects", wrong), end; !wrong && it != end; it.increment(wrong))
    if (it->path().extension() == ".json" && (wanted.empty() || std::find(wanted.begin(), wanted.end(), it->path().stem().string()) != wanted.end())) files.push_back(it->path());
  if (files.empty()) { std::printf("no recipes under %s\n", root.string().c_str()); return 1; }

  std::vector<Line> own, most;
  std::vector<double> reading;
  std::vector<Setting> settings;
  for (const auto& file : files) {
    std::ifstream in(file, std::ios::binary);
    const std::string text{std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
    Recipe recipe;
    const auto t = Clock::now();
    if (Fault f = Recipe::read(text, recipe)) { std::printf("%s: %s\n", file.stem().string().c_str(), f.text.c_str()); continue; }
    reading.push_back(since(t));
    Ask ask;
    ask.seed = 7;
    if (recipe.place() == "run") { ask.len = len; ask.turn = 0; }
    Line line;
    line.id = file.stem().string();
    if (time(recipe, ask, turns, level, line)) own.push_back(line);
    else std::printf("%s: it cannot be built\n", line.id.c_str());
    if (recipe.settle(ask, settings)) continue;
    for (const Setting& s : settings)
      if (s.step != 0 || s.high != 0 || s.low != 0) ask.choose(s.id, s.high);
    if (time(recipe, ask, turns, level, line)) most.push_back(line);
    else std::printf("%s: it cannot be built at its greatest\n", line.id.c_str());
  }
  table("At their own values", own);
  table("At their greatest values", most);
  std::printf("\nReading and compiling a recipe, once: median %.3f ms, worst %.3f ms\n%s, %u cores, one of them used, load %s; level %d; %d turns each; a run is %g m long\n", at(reading, 0.5), at(reading, 1), machine().c_str(), std::thread::hardware_concurrency(), busy().c_str(), level, turns, len);
  return 0;
}
