// Holds the interpreter to reference/golden.json, then builds and meshes every recipe of objects/objects.
// Usage: city_objects_test [project folder] [another file in golden.json's form]
#include <array>
#include <algorithm>
#include <atomic>
#include <bit>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <map>
#include <set>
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
using Kind = Json::Kind;

long seen = 0, faults = 0, most_told = 60;

void fail(const std::string& what) {
  if (faults++ < most_told) std::printf("%s\n", what.c_str());
}
bool passed(const Fault& f, const std::string& where) {
  if (f) fail(where + ": " + f.text);
  return !f;
}

std::string text_of(const std::filesystem::path& path) {
  std::ifstream in(path, std::ios::binary);
  return {std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
}
const std::vector<Json>& list(const Json& j, std::string_view key) {
  static const std::vector<Json> none;
  const Json* x = j.find(key);
  return x ? x->items : none;
}
double number(const Json& j, std::string_view key) {
  const Json* x = j.find(key);
  return x ? x->number : 0;
}

// ---------------------------------------------------------------- a part drawn

constexpr const char* kShapes[] = {"box", "cyl", "ball", "puff", "prism", "lathe", "tube", "sheet", "card", "skin", "shell"};

long meshes = 0, drawn = 0;
std::map<std::string, std::set<std::string>> notes;  // what the kit itself does so: told, but no fault of this code

/// By how much a part may rightly leave the bounds recipe.py gives it, which are "enough for its box" and no more: they know nothing of a
/// hanging sheet's thickness, nor of a panel's where two of its corners are one; of a square bar's corners, of how thick a flat bar is, of the
/// tip of a mitre, nor of a crest that lies between two points of an arc.
double spare(const Part& p, int level) {
  double out = 0;
  const auto crests = [&](std::span<const Row> points) {
    for (std::size_t k = 0; k < points.size(); ++k) {
      const Row &a = points[k], &b = points[(k + 1) % points.size()];
      const double bow = std::fabs(a[3]), half = std::hypot(b[0] - a[0], b[1] - a[1]) / 2;
      if (bow > 0) out = std::max(out, (half * half + bow * bow) / (2 * bow) * (1 - std::cos(std::acos(-1.0) / sides((half * half + bow * bow) / (2 * bow)))));
    }
  };
  if (p.shape == Shape::sheet) {
    bool told = p.flat;  // a panel's thickness is told, but for a corner whose two edges make no angle, as where two corners are one
    for (std::size_t k = 0; k < 4; ++k) {
      const Row &a = p.points[(k + 3) % 4], &b = p.points[k], &c = p.points[(k + 1) % 4];
      const double u[3] = {b[0] - a[0], b[1] - a[1], b[2] - a[2]}, w[3] = {c[0] - b[0], c[1] - b[1], c[2] - b[2]};
      told &= std::hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) > 1e-8;
    }
    if (!told) out = ((p.given & kThick) ? p.thick : p.size[0]) / 2;
  }
  if (p.shape == Shape::skin) {  // sixteen points of each of its rings
    double wide = 0;
    for (const Row& q : p.points) wide = std::max({wide, q[0], q[1], q[2]});
    out = wide * (1 - std::cos(std::acos(-1.0) / 16));
  }
  if (p.shape == Shape::prism) crests(p.points);
  if (p.shape == Shape::cyl) out = std::max(p.size[0], p.size[2]) * (1 - std::cos(std::acos(-1.0) / 16));  // sixteen points of each rim
  if (p.shape == Shape::lathe) {  // looked at in seventeen places of its turn
    crests(p.points);
    double wide = 0;
    for (const Row& q : p.points) wide = std::max(wide, q[0]);
    out += wide * (1 - std::cos(p.sweep / 32 * std::acos(-1.0) / 180));
  }
  if (p.shape == Shape::tube) {
    const double high = p.section != Section::flat ? p.radius : (p.given & kThick ? p.thick : p.radius) / 2;
    double told = p.radius, true_one = p.section == Section::round ? p.radius : std::hypot(p.radius, high);
    for (const Row& q : p.points) { told = std::max({told, std::fabs(q[0]), std::fabs(q[1])}); true_one = std::max(true_one, std::hypot(q[0], q[1])); }
    std::vector<Vec> path;
    if (!bent(p.path, p.bend, level, path)) return 0;
    double tip = 1;
    for (std::size_t k = 1; k + 1 < path.size() + (ring(path) ? 1 : 0); ++k) {
      const Vec &a = path[k - 1], &b = path[k], &c = path[k + 1 < path.size() ? k + 1 : 1];
      double u[3], v[3], uu = 0, vv = 0, uv = 0;
      for (std::size_t i = 0; i < 3; ++i) { u[i] = b[i] - a[i]; v[i] = c[i] - b[i]; uu += u[i] * u[i]; vv += v[i] * v[i]; uv += u[i] * v[i]; }
      if (uu > 1e-18 && vv > 1e-18) tip = std::max(tip, 1 / std::sqrt(std::max(1e-6, (1 + uv / std::sqrt(uu * vv)) / 2)));
    }
    out = std::max(0.0, true_one * tip - told);
  }
  return out;
}

/// One part alone: as many triangles as are told, sound numbers, normals of length 1, within its bounds, its faces outwards
/// (tools/test_mesh.mjs). `strict` is for golden.json's shapes, which are made to be drawn well: a recipe's faces that look the wrong way,
/// and by how much its parts may leave their bounds, are only noted, for mesh.js draws them the same.
int one(const Built& built, const Part& p, int level, Mesh& mesh, const std::string& where, bool strict) {
  const std::string shape = kShapes[static_cast<std::size_t>(p.shape)], name = where + ": " + shape + " (part " + std::to_string(p.part) + "." + std::to_string(p.copy) + ") level " + std::to_string(level) + ": ";
  if (Fault f = mesh.make(built, {&p, 1}, level)) { fail(name + f.text); return 0; }
  const int count = static_cast<int>(mesh.triangles()), told = triangles(p, level);
  if (p.shape == Shape::lathe ? count > told : count != told) fail(name + std::to_string(count) + " triangles, " + std::to_string(told) + " told");
  Bounds box;
  if (Fault f = bounds({&p, 1}, box)) { fail(name + f.text); return count; }
  bool sound = true, unit = true;
  double leaves = 0;
  long all = 0, facing = 0;
  for (const Bucket& b : mesh.buckets()) {
    const std::size_t vertices = b.position.size() / 3;
    if (b.normal.size() != vertices * 3 || b.uv.size() != vertices * 2 || b.index.size() % 3) fail(name + "its rows are not of one length");
    for (const float v : b.position.all()) sound &= std::isfinite(v);
    for (const float v : b.normal.all()) sound &= std::isfinite(v);
    for (const float v : b.uv.all()) sound &= std::isfinite(v);
    for (std::size_t k = 0; k < vertices; ++k) {
      for (std::size_t i = 0; i < 3; ++i) leaves = std::max({leaves, box.low[i] - b.position[k * 3 + i], b.position[k * 3 + i] - box.high[i]});
      unit &= std::fabs(std::hypot(b.normal[k * 3], b.normal[k * 3 + 1], b.normal[k * 3 + 2]) - 1) <= 0.02;
    }
    for (std::size_t k = 0; k < b.index.size(); k += 3) {
      double q[3][3], n[3] = {};
      for (std::size_t c = 0; c < 3; ++c) {
        const std::size_t v = b.index[k + c];
        if (v >= vertices) { fail(name + "an index beyond its vertices"); return count; }
        for (std::size_t i = 0; i < 3; ++i) { q[c][i] = b.position[v * 3 + i]; n[i] += b.normal[v * 3 + i]; }
      }
      double u[3], w[3];
      for (std::size_t i = 0; i < 3; ++i) { u[i] = q[1][i] - q[0][i]; w[i] = q[2][i] - q[0][i]; }
      const double N[3] = {u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]}, size = std::hypot(N[0], N[1], N[2]);
      if (!(size > 1e-10)) continue;
      ++all;
      facing += (N[0] * n[0] + N[1] * n[1] + N[2] * n[2]) / size > 0.6;
    }
  }
  if (!sound) fail(name + "a number that is none");
  if (leaves > 0.006) {
    if (strict || leaves > 0.006 + spare(p, level)) fail(name + "leaves its box by " + std::to_string(leaves));
    else notes["parts that rightly reach beyond recipe.py's bounds"].insert(where.substr(0, where.find(' ')));
  }
  if (!unit) fail(name + "a normal that is not of length 1");
  if (static_cast<double>(facing) < static_cast<double>(all) * 0.98) {
    if (strict) fail(name + std::to_string(all - facing) + " of " + std::to_string(all) + " faces look the wrong way");
    else notes["more than 2 in 100 faces that look the wrong way"].insert(where.substr(0, where.find(' ')));
  }
  return count;
}

// ---------------------------------------------------------------- golden.json

double slack = 1e-9;  // golden.json has nine decimals; the kit's own part of it has six

void same(double a, double b, const std::string& where) {
  ++seen;
  if (std::fabs(a - b) <= slack + slack * std::fabs(b)) return;
  char line[80];
  std::snprintf(line, sizeof line, ": %.12g, not %.12g", a, b);
  fail(where + line);
}
void same(std::string_view a, std::string_view b, const std::string& where) {
  ++seen;
  if (a != b) fail(where + ": '" + std::string(a) + "', not '" + std::string(b) + "'");
}
template <class Numbers>
void same_row(const Numbers& a, const Json& b, const std::string& where) {  // what golden.json does not say must be nought
  if (b.items.size() > std::size(a)) return fail(where + ": too few numbers");
  for (std::size_t k = 0; k < std::size(a); ++k) same(a[k], k < b.items.size() ? b.items[k].number : 0, where);
}
template <class Rows>
void same_rows(const Rows& a, const Json& b, const std::string& where) {
  if (a.size() != b.items.size()) return fail(where + ": " + std::to_string(a.size()) + " rows, not " + std::to_string(b.items.size()));
  for (std::size_t k = 0; k < a.size(); ++k) same_row(a[k], b.items[k], where);
}

constexpr const char* kSides[] = {"left", "right", "bottom", "top", "back", "front", ""};
constexpr const char* kGrains[] = {"", "x", "y", "z", "?"};
constexpr const char* kSections[] = {"round", "square", "flat"};
constexpr const char* kTodays[] = {"", "skip", "only"};

/// Every field golden.json gives a part, whatever it is: one this does not know is a fault too.
void same_part(const Built& built, const Part& p, const Json& gold, const std::string& where) {
  const auto material = [&](int k) { return k < 0 ? std::string_view() : std::string_view(built.materials[static_cast<std::size_t>(k)]); };
  for (std::size_t k = 0; k < gold.keys.size(); ++k) {
    const std::string &key = gold.keys[k], at = where + " " + key;
    const Json& g = gold.items[k];
    if (key == "part") same(p.part, g.number, at);
    else if (key == "copy") same(p.copy, g.number, at);
    else if (key == "of") same(p.of, g.number, at);
    else if (key == "shape") same(kShapes[static_cast<std::size_t>(p.shape)], g.text, at);
    else if (key == "size") same_row(p.size, g, at);
    else if (key == "at") same_row(p.at, g, at);
    else if (key == "turn") same_row(p.turn, g, at);
    else if (key == "levels") same_row(p.levels, g, at);
    else if (key == "round") same(p.round, g.number, at);
    else if (key == "radius") same(p.radius, g.number, at);
    else if (key == "bend") same(p.bend, g.number, at);
    else if (key == "sag") same(p.sag, g.number, at);
    else if (key == "thick") same(p.thick, g.number, at);
    else if (key == "sweep") same(p.sweep, g.number, at);
    else if (key == "taper") same(p.taper, g.number, at);
    else if (key == "bow") same(p.bow, g.number, at);
    else if (key == "crown") same(p.crown, g.number, at);
    else if (key == "seam") same(p.seam, g.number, at);
    else if (key == "oval") same(p.oval, g.number, at);
    else if (key == "folds") same(p.folds, g.number, at);
    else if (key == "square") same(p.square, g.number, at);
    else if (key == "cup") same(p.cup, g.number, at);
    else if (key == "steps") same(p.steps, g.number, at);
    else if (key == "around") same(p.around, g.number, at);
    else if (key == "twist") same(p.twist, g.number, at);
    else if (key == "across") same(p.across, g.number, at);
    else if (key == "material") same(material(p.material), g.text, at);
    else if (key == "moves") same(p.moves, g.text, at);
    else if (key == "picture") same(p.picture, g.text, at);
    else if (key == "today") same(kTodays[static_cast<std::size_t>(p.today)], g.text, at);
    else if (key == "section") same(kSections[static_cast<std::size_t>(p.section)], g.text, at);
    else if (key == "grain") same(kGrains[static_cast<std::size_t>(p.grain)], g.text, at);
    else if (key == "joined") same(p.joined, g.truth, at);
    else if (key == "fit") same(p.fit, g.truth, at);
    else if (key == "flat") same(p.flat, g.truth, at);
    else if (key == "points") same_rows(p.points, g, at);
    else if (key == "path") same_rows(p.path, g, at);
    else if (key == "holes") {
      if (p.holes.size() != g.items.size()) fail(at + ": not as many");
      else for (std::size_t h = 0; h < p.holes.size(); ++h) same_rows(p.holes[h], g.items[h], at);
    } else if (key == "hide") {
      if (p.hide.size() != g.items.size()) fail(at + ": not as many");
      else for (std::size_t h = 0; h < p.hide.size(); ++h) same(kSides[static_cast<std::size_t>(p.hide[h])], g.items[h].text, at);
    } else if (key == "faces") {
      for (std::size_t s = 0; s < 6; ++s) {
        const Json* m = g.find(kSides[s]);
        same(p.faces ? material((*p.faces)[s]) : "", m ? m->text : "", at);
      }
    } else if (key == "label") {
      if (!p.label) fail(at + ": it has none");
      else { same(material(p.label->material), g.find("material")->text, at); same_row(p.label->at, *g.find("at"), at); }
    } else fail(at + ": this test does not know the field");
  }
}

Ask ask_of(const Json& g) {
  Ask ask;
  if (const Json* chosen = g.find("chosen"))
    for (std::size_t k = 0; k < chosen->keys.size(); ++k) {
      const Json& v = chosen->items[k];
      ask.choose(chosen->keys[k], v.kind == Kind::text ? Value(v.text) : v.kind == Kind::truth ? Value(v.truth) : Value(v.number));
    }
  ask.seed = static_cast<std::int64_t>(number(g, "seed"));
  if (const Json* extra = g.find("extra")) {
    if (const Json* v = extra->find("len")) ask.len = v->number;
    if (const Json* v = extra->find("turn")) ask.turn = v->number;
  }
  return ask;
}

template <class Named>
void same_names(const Named& a, const Json* b, const std::string& where) {
  if (!b || a.size() != b->keys.size()) return fail(where + ": not as many");
  for (std::size_t k = 0; k < a.size(); ++k) { same(a[k].name, b->keys[k], where); same(a[k].value, b->items[k].number, where); }
}

void same_details(const Details& d, const Json& g, const std::string& where) {
  same_row(d.box, *g.find("box"), where + " box");
  same(d.below, number(g, "below"), where + " below");
  same_names(d.clear, g.find("clear"), where + " clear");
  if (d.cut.has_value() != (g.find("cut") != nullptr)) fail(where + ": the opening");
  if (d.cut) same_names(*d.cut, g.find("cut"), where + " cut");
  const auto &moving = list(g, "moving"), &lights = list(g, "lights"), &anchors = list(g, "anchors"), &facts = list(g, "facts");
  if (d.moving.size() != moving.size() || d.lights.size() != lights.size() || d.anchors.size() != anchors.size() || d.facts.size() != facts.size()) return fail(where + ": not as many things");
  for (std::size_t k = 0; k < moving.size(); ++k) {
    const Moving& m = d.moving[k];
    const Json& w = moving[k];
    const std::string at = where + " moving " + std::to_string(k);
    same(m.id, w.find("id")->text, at);
    same(m.kind, w.find("kind")->text, at);
    same(m.index, number(w, "index"), at);
    same(m.of, number(w, "of"), at);
    same_row(m.axis, *w.find("axis"), at);
    same_row(m.at, *w.find("at"), at);
    same(m.open, number(w, "open"), at);
    same(m.seconds, number(w, "seconds"), at);
    const auto maybe = [&](const std::optional<double>& v, const char* key) {
      if (v.has_value() != (w.find(key) != nullptr)) fail(at + " " + key);
      else if (v) same(*v, number(w, key), at + " " + key);
    };
    maybe(m.start, "start");
    maybe(m.span, "span");
    maybe(m.width, "width");
    maybe(m.hold, "hold");
    maybe(m.brake, "brake");
    maybe(m.slow, "slow");
    maybe(m.drag, "drag");
    maybe(m.wet, "wet");
    maybe(m.pool, "pool");
    const Json *loop = w.find("loop"), *level = w.find("level"), *sway = w.find("sway"), *fall = w.find("fall"), *apart = w.find("apart"), *on = w.find("on"), *with = w.find("with"), *path = w.find("path");
    if (m.loop.has_value() != (loop != nullptr) || (loop && *m.loop != loop->truth)) fail(at + " loop");
    if (m.level.has_value() != (level != nullptr) || (level && *m.level != level->truth)) fail(at + " level");
    if (m.sway.has_value() != (sway != nullptr) || (sway && *m.sway != sway->truth)) fail(at + " sway");
    if (m.fall.has_value() != (fall != nullptr) || (fall && *m.fall != fall->truth)) fail(at + " fall");
    if (m.apart.has_value() != (apart != nullptr) || (apart && *m.apart != apart->truth)) fail(at + " apart");
    if (m.on.has_value() != (on != nullptr) || (on && *m.on != on->text)) fail(at + " on");
    if (m.with.has_value() != (with != nullptr) || (with && *m.with != with->text)) fail(at + " with");
    same_rows(m.path, path ? *path : Json{}, at + " path");
  }
  for (std::size_t k = 0; k < lights.size(); ++k) {
    const std::string at = where + " light " + std::to_string(k);
    same_row(d.lights[k].at, *lights[k].find("at"), at);
    same_row(d.lights[k].turn, *lights[k].find("turn"), at);
    same(d.lights[k].lumens, number(lights[k], "lumens"), at);
    same(d.lights[k].kelvin, number(lights[k], "kelvin"), at);
    same(d.lights[k].cone, number(lights[k], "cone"), at);
    const Json* const moves = lights[k].find("moves");
    if (d.lights[k].moves != (moves ? std::string_view(moves->text) : std::string_view())) fail(at + " moves");
    if (moves) same(d.lights[k].which, number(lights[k], "which"), at + " which");
  }
  for (std::size_t k = 0; k < anchors.size(); ++k) {
    const std::string at = where + " anchor " + std::to_string(k);
    same(d.anchors[k].id, anchors[k].find("id")->text, at);
    same(d.anchors[k].kind, anchors[k].find("kind")->text, at);
    same_row(d.anchors[k].at, *anchors[k].find("at"), at);
    same(d.anchors[k].face, number(anchors[k], "face"), at);
  }
  for (std::size_t k = 0; k < facts.size(); ++k) {
    const std::string at = where + " fact " + std::to_string(k);
    same(d.facts[k].id, facts[k].find("id")->text, at);
    same(d.facts[k].value, number(facts[k], "value"), at);
    same(d.facts[k].unit, facts[k].find("unit")->text, at);
  }
}

void golden(const std::filesystem::path& path, const std::filesystem::path& root) {
  Json gold;
  if (!passed(Json::read(text_of(path), gold), path.string())) return;
  Built built;  // the same ones all along: nothing of the last object may show in the next
  Details details;
  Mesh mesh;
  for (const Json& g : list(gold, "formulas")) {
    std::vector<Named> names;
    const Json& given = *g.find("names");
    for (std::size_t k = 0; k < given.keys.size(); ++k) names.push_back({given.keys[k], given.items[k].number});
    double v = 0;
    const std::string& formula = g.find("formula")->text;
    if (passed(value(formula, names, static_cast<std::int64_t>(number(g, "seed")), v), formula)) same(v, number(g, "value"), formula);
  }
  slack = 2e-6;
  for (const Json& g : list(gold, "builds")) {
    const std::string& object = g.find("object")->text;
    Recipe recipe;
    if (!passed(Recipe::read(text_of(root / "examples" / "objects" / (object + ".json")), recipe), object)) continue;
    if (!passed(recipe.build(ask_of(g), built), object)) continue;
    const std::vector<Json>& parts = list(g, "parts");
    same(static_cast<double>(built.parts.size()), number(g, "count"), object + " parts");
    for (std::size_t k = 0; k < std::min(parts.size(), built.parts.size()); ++k) same_part(built, built.parts[k], parts[k], object + " part " + std::to_string(k));
  }
  slack = 1e-9;
  for (const Json& g : list(gold, "shapes")) {
    Recipe recipe;
    if (!passed(Recipe::read(*g.find("recipe"), recipe), "shapes")) continue;
    const Json* which = g.find("which");
    const std::string where = std::string(recipe.id());
    const List what = !which ? List::parts : which->text == "corner" ? List::corner : which->text == "end" ? List::end : List::parts;
    if (!passed(recipe.build(ask_of(g), built, what, g.find("today") && g.find("today")->truth), where)) continue;
    const std::vector<Json> &parts = list(g, "parts"), &triangles_of = list(g, "triangles");
    same(static_cast<double>(built.parts.size()), static_cast<double>(parts.size()), where + " parts");
    for (std::size_t k = 0; k < std::min(parts.size(), built.parts.size()); ++k) {
      const Part& p = built.parts[k];
      same_part(built, p, parts[k], where + " part " + std::to_string(p.part));
      for (int level = 0; level < 3; ++level) same(triangles(p, level), triangles_of[k].items[static_cast<std::size_t>(level)].number, where + " triangles of part " + std::to_string(p.part));
    }
    if (!which)
      for (const Part& p : built.parts)
        for (int level = p.levels[0]; level <= p.levels[1]; ++level) one(built, p, level, mesh, where, true);
    Bounds b;
    if (built.parts.empty() || !passed(bounds(built.parts, b), where)) continue;
    same_row(b.low, list(g, "bounds")[0], where + " bounds");
    same_row(b.high, list(g, "bounds")[1], where + " bounds");
  }
  for (const Json& g : list(gold, "details")) {
    Recipe recipe;
    if (!passed(Recipe::read(*g.find("recipe"), recipe), "details")) continue;
    if (passed(recipe.details(ask_of(g), details), std::string(recipe.id()))) same_details(details, *g.find("details"), std::string(recipe.id()));
    if (const Json* names = g.find("named")) {
      std::vector<Named> out;
      if (!passed(recipe.named(ask_of(g), out), std::string(recipe.id()))) continue;
      same(static_cast<double>(out.size()), static_cast<double>(names->keys.size()), std::string(recipe.id()) + " names");
      for (const Named& n : out)
        if (const Json* v = names->find(n.name)) same(n.value, v->number, std::string(recipe.id()) + " " + std::string(n.name));
        else fail(std::string(recipe.id()) + ": no name " + std::string(n.name));
    }
  }
  for (const Json& g : list(gold, "outlines")) {
    std::vector<Row> points;
    for (const Json& q : list(g, "points")) {
      Row& row = points.emplace_back();
      for (std::size_t k = 0; k < q.items.size(); ++k) row[k] = q.items[k].number;
    }
    std::vector<Lined> line;
    flat(points, static_cast<int>(number(g, "level")), g.find("closed")->truth, line);
    std::vector<std::array<double, 2>> plain;
    for (const Lined& q : line) plain.push_back({q.x, q.y});
    same_rows(plain, *g.find("flat"), "outline");
  }
  for (const Json& g : list(gold, "paths")) {
    std::vector<Vec> path, out;
    for (const Json& q : list(g, "path")) path.push_back({q.items[0].number, q.items[1].number, q.items[2].number});
    if (!bent(path, number(g, "bend"), static_cast<int>(number(g, "level")), out)) fail("path: two points in one place");
    same_rows(out, *g.find("bent"), "path");
  }
}

// ---------------------------------------------------------------- what golden.json does not hold

/// The sizes along x and the materials of a small recipe's parts, or "fault".
std::string told(const std::string& parts, Built& built) {
  Recipe recipe;
  const std::string text = R"({"params": [{"id": "x", "type": "length", "min": 1, "max": 9, "step": 0, "default": 1}], "parts": [)" + parts + "]}";
  if (Recipe::read(text, recipe) || recipe.build({}, built)) return "fault";
  std::string out;
  for (const Part& p : built.parts) out += built.materials[static_cast<std::size_t>(p.material)] + " " + std::to_string(static_cast<int>(p.size[0])) + " ";
  return out;
}

/// The corners of the contract where recipe.py alone says what is right.
void cases() {
  Built built;
  const auto want = [&](const char* what, const std::string& parts, std::string_view outcome) { same(told(parts, built), outcome, what); };
  want("a pick below nought counts from the end", R"~({"shape": "ball", "size": [1], "material": ["a", "b", "c"], "pick": "-1"})~", "c 1 ");
  want("a part's own name is worked out anew for each copy", R"~({"shape": "ball", "size": ["x"], "let": [{"id": "x", "is": "x + 1"}], "count": 3, "material": "a"})~", "a 2 a 2 a 2 ");
  want("many copies are worked out side by side", R"~({"shape": "ball", "size": ["i"], "count": 21, "when": "i % 5 == 4", "material": "a"})~", "a 4 a 9 a 14 a 19 ");
  want("what is never needed may be wrong", R"~({"shape": "ball", "size": ["1 / 0 +"], "when": 0, "material": "a"}, {"shape": "ball", "size": ["2 / (i - 3)"], "count": 9, "when": "i > 6", "material": "b"})~", "b 0 b 0 ");
  want("what is needed may not", R"~({"shape": "ball", "size": ["2 / (i - 3)"], "count": 9, "material": "a"})~", "fault");
  want("a name nobody gave", R"~({"shape": "ball", "size": ["len"], "material": "a"})~", "fault");
  want("too many copies", R"~({"shape": "ball", "size": [1], "count": 513, "material": "a"})~", "fault");
  want("a half goes up", R"~({"shape": "ball", "size": [1], "count": "2.5", "material": "a"})~", "a 1 a 1 a 1 ");
  // What once gave no number, a normal of no length or another count: each at its three levels.
  struct Shape { const char *what, *part; };
  constexpr Shape shapes[] = {
      {"a bend that uses up the first straight", R"~({"shape": "tube", "radius": 0.01, "bend": 0.05, "path": [[0, 0, 0], [0.02, 0, 0], [0.02, 0.2, 0]], "material": "a", "levels": [0, 2]})~"},
      {"two bends that meet in one point", R"~({"shape": "tube", "radius": 0.01, "bend": 0.05, "path": [[0, 0, 0], [0, 1, 0], [0.1, 1, 0], [0.1, 0, 0]], "material": "a", "levels": [0, 2]})~"},
      {"a moulding whose bends meet in one point", R"~({"shape": "tube", "points": [[-0.01, 0], [0.01, 0], [0.01, 0.02], [-0.01, 0.02]], "bend": 0.05, "path": [[0, 0, 0], [0, 1, 0], [0.1, 1, 0], [0.1, 0, 0]], "material": "a", "levels": [0, 2]})~"},
      {"a tube that goes nowhere", R"~({"shape": "tube", "radius": 0.01, "path": [[0, 1, 0], [0, 1, 0]], "material": "a", "levels": [0, 2]})~"},
      {"a sheet whose first two corners are one", R"~({"shape": "sheet", "flat": true, "size": [0.1], "points": [[0, 0, 0], [0, 0, 0], [1, 0, 1], [0, 0, 1]], "material": "a", "levels": [0, 2]})~"},
      {"a sheet whose last two corners are one", R"~({"shape": "sheet", "size": [0.002], "points": [[0, 0, 0], [1, 0, 0], [1, 1, 0], [1, 1, 0]], "sag": 0.01, "material": "a", "levels": [0, 2]})~"},
      {"a cone with a soft foot", R"~({"shape": "cyl", "size": [0.1, 0.2, 0], "round": 0.01, "material": "a", "levels": [0, 2]})~"},
      {"a cone upon its tip", R"~({"shape": "cyl", "size": [0, 0.2, 0.1], "round": 0.01, "material": "a", "levels": [0, 2]})~"}};
  Mesh mesh;
  for (const Shape& s : shapes) {
    if (told(s.part, built) == "fault" || built.parts.empty()) { fail(std::string(s.what) + ": it cannot be built"); continue; }
    for (int level = 0; level < 3; ++level) one(built, built.parts[0], level, mesh, s.what, false);
  }
  // Plates with holes in straight rows: nothing is lost and nothing is covered twice.
  for (int columns = 1; columns < 7; ++columns)
    for (int rows = 1; rows < 7; ++rows) {
      const double w = 1.0 / columns, h = 1.0 / rows;
      std::string holes;
      for (int i = 0; i < columns; ++i)
        for (int j = 0; j < rows; ++j) {
          const std::string x = std::to_string((i + 0.2) * w), y = std::to_string((j + 0.2) * h), r = std::to_string((i + 0.8) * w), t = std::to_string((j + 0.8) * h);
          holes += (holes.empty() ? "[[" : ", [[") + x + ", " + y + "], [" + r + ", " + y + "], [" + r + ", " + t + "], [" + x + ", " + t + "]]";
        }
      const std::string what = "a plate with " + std::to_string(columns) + " x " + std::to_string(rows) + " holes";
      if (told(R"~({"shape": "prism", "size": [0.1], "points": [[0, 0], [1, 0], [1, 1], [0, 1]], "holes": [)~" + holes + R"~(], "material": "a", "levels": [0, 2]})~", built) == "fault") { fail(what + ": it cannot be built"); continue; }
      if (mesh.make(built, 1)) { fail(what + ": it cannot be drawn"); continue; }
      double front = 0;
      for (const Bucket& b : mesh.buckets()) {
        const auto p = b.position.all(), n = b.normal.all();
        const auto index = b.index.all();
        for (std::size_t k = 0; k + 2 < index.size(); k += 3) {
          const std::size_t a = index[k] * 3, c = index[k + 1] * 3, e = index[k + 2] * 3;
          if (n[a + 2] > 0.9F) front += std::abs(double(p[c] - p[a]) * double(p[e + 1] - p[a + 1]) - double(p[c + 1] - p[a + 1]) * double(p[e] - p[a])) / 2;
        }
      }
      if (std::abs(front - 0.64) > 1e-4) fail(what + ": " + std::to_string(front) + " of it, 0.64 wanted");
    }
  // A soft edge wider than the corner is round: the face still leaves its hole open.
  for (const double round : {0.004, 0.01, 0.02, 0.03}) {
    const std::string what = "a plate with an edge of " + std::to_string(round);
    if (told(R"~({"shape": "prism", "size": [0.1], "points": [[0, 0, 0.01], [1, 0, 0.01], [1, 1, 0.01], [0, 1, 0.01]], "holes": [[[0.3, 0.3, 0.01], [0.7, 0.3, 0.01], [0.7, 0.7, 0.01], [0.3, 0.7, 0.01]]], "round": )~" + std::to_string(round) + R"~(, "material": "a", "levels": [0, 2]})~", built) == "fault") { fail(what + ": it cannot be built"); continue; }
    if (mesh.make(built, 0)) { fail(what + ": it cannot be drawn"); continue; }
    struct Spot { double x, y; };
    const auto side = [](const Spot& a, const Spot& b, const Spot& q) { return (b.x - a.x) * (q.y - a.y) - (b.y - a.y) * (q.x - a.x); };
    std::vector<std::array<Spot, 3>> faces;
    for (const Bucket& b : mesh.buckets()) {
      const auto p = b.position.all(), n = b.normal.all();
      const auto index = b.index.all();
      for (std::size_t k = 0; k + 2 < index.size(); k += 3) {
        std::array<Spot, 3> t{};
        bool up = true;
        for (std::size_t w = 0; w < 3; ++w) {
          const std::size_t v = index[k + w] * 3;
          up = up && n[v + 2] > 0.99F;
          t[w] = {p[v], p[v + 1]};
        }
        if (up && std::abs(side(t[0], t[1], t[2])) > 1e-12) faces.push_back(t);
      }
    }
    const auto covered = [&](const Spot& q) {
      return std::any_of(faces.begin(), faces.end(), [&](const std::array<Spot, 3>& t) {
        const double u = side(t[0], t[1], q), v = side(t[1], t[2], q), w = side(t[2], t[0], q);
        return (u > -1e-9 && v > -1e-9 && w > -1e-9) || (u < 1e-9 && v < 1e-9 && w < 1e-9);
      });
    };
    int lost = 0, shut = 0;
    for (int i = 0; i < 40; ++i)
      for (int j = 0; j < 40; ++j) {
        const Spot q{(i + 0.5) / 40, (j + 0.5) / 40};
        const double far = std::max(std::abs(q.x - 0.5), std::abs(q.y - 0.5));
        if (far < 0.198 && covered(q)) ++shut;
        if (far > 0.202 + round && far < 0.498 - round && !covered(q)) ++lost;
      }
    if (lost || shut) fail(what + ": " + std::to_string(shut) + " places of its hole are shut, " + std::to_string(lost) + " of its face are missing");
  }
  notes.clear();  // those of the recipes come next
}

// ---------------------------------------------------------------- several threads

/// One number for all that a build and its mesh hold: enough to see that two are the same.
std::uint64_t trace(const Recipe& recipe, std::int64_t seed, Built& built, Mesh& mesh) {
  Ask ask;
  ask.seed = seed;
  ask.len = 3;
  ask.turn = 90;
  std::uint64_t h = 1469598103934665603u;
  const auto add = [&](std::uint64_t v) { h = (h ^ v) * 1099511628211u; };
  if (recipe.build(ask, built)) return 1;
  for (int level = 0; level < 3; ++level) {
    if (mesh.make(built, level)) return 2;
    for (const Bucket& b : mesh.buckets()) {
      for (const float v : b.position.all()) add(std::bit_cast<std::uint32_t>(v));
      for (const float v : b.uv.all()) add(std::bit_cast<std::uint32_t>(v));
      for (const std::uint32_t v : b.index.all()) add(v);
    }
  }
  return h;
}

/// The same recipes built by four threads at once give what one thread gives.
void threads(const std::vector<Recipe>& recipes) {
  std::vector<std::uint64_t> alone;
  Built built;
  Mesh mesh;
  for (const Recipe& r : recipes) alone.push_back(trace(r, 11, built, mesh));
  std::atomic<long> differ = 0;
  std::vector<std::thread> team;
  for (int t = 0; t < 4; ++t)
    team.emplace_back([&] {
      Built own;
      Mesh drawn_here;
      for (int turn = 0; turn < 3; ++turn)
        for (std::size_t k = 0; k < recipes.size(); ++k)
          if (trace(recipes[k], 11, own, drawn_here) != alone[k]) ++differ;
    });
  for (std::thread& t : team) t.join();
  if (differ) fail("four threads at once: " + std::to_string(differ) + " builds differ from one thread's");
  else std::printf("four threads at once: %zu recipes, the same as one by one\n", recipes.size());
}

// ---------------------------------------------------------------- every recipe

void recipes(const std::filesystem::path& folder) {
  std::vector<std::filesystem::path> files;
  std::error_code wrong;
  for (std::filesystem::recursive_directory_iterator it(folder, wrong), end; !wrong && it != end; it.increment(wrong))
    if (it->path().extension() == ".json") files.push_back(it->path());
  if (wrong || files.empty()) return fail(folder.string() + ": no recipes there");
  std::sort(files.begin(), files.end());
  Built built;
  Details details;
  Mesh mesh, alone;
  std::vector<Setting> settings;
  std::size_t refused = 0;
  std::vector<Recipe> some;  // for the threads
  for (const auto& file : files) {
    const std::string id = file.stem().string();
    Recipe recipe;
    if (!passed(Recipe::read(text_of(file), recipe), id)) { ++refused; continue; }
    Ask ask;  // as check_objects.py asks
    ask.seed = 7;
    if (recipe.place() == "run") { ask.len = 3; ask.turn = 90; }
    if (!passed(recipe.settle(ask, settings), id)) { ++refused; continue; }
    if (some.size() < 24) some.push_back(recipe);
    const Ask own = ask;
    for (const char* title : {"", " at its least", " at its most"}) {
      ask = own;
      if (*title)
        for (const Setting& s : settings)
          if (s.step != 0 || s.high != 0 || s.low != 0) ask.choose(s.id, title[8] == 'l' ? s.low : s.high);
      bool whole = passed(recipe.details(ask, details), id + title);
      for (const List which : {List::parts, List::corner, List::end}) {
        const std::string where = id + title + (which == List::corner ? " (corner)" : which == List::end ? " (end)" : "");
        if (!whole || !passed(recipe.build(ask, built, which), where)) { whole = false; break; }
        if (which == List::parts && built.parts.empty()) fail(where + ": nothing is left of it");
        for (int level = 0; level < 3; ++level) {
          int count = 0;
          for (const Part& p : built.parts)
            if (p.levels[0] <= level && level <= p.levels[1]) count += one(built, p, level, alone, where, false);
          if (!passed(mesh.make(built, level, details.each), where)) continue;
          if (static_cast<int>(mesh.triangles()) != count) fail(where + ": together " + std::to_string(mesh.triangles()) + " triangles, one by one " + std::to_string(count));
          ++meshes;
          drawn += count;
        }
      }
      if (!whole && !*title) { ++refused; break; }
    }
  }
  std::printf("%zu recipes (%zu refused), %ld meshes at their own, least and greatest values, %ld triangles\n", files.size(), refused, meshes, drawn);
  threads(some);
}

}  // namespace

int main(int count, char** words) {
  const std::filesystem::path root = count > 1 ? words[1] : CITY_ROOT;
  golden(count > 2 ? std::filesystem::path(words[2]) : root / "reference" / "golden.json", root);
  std::printf("golden: %ld values, %ld differ\n", seen, faults);
  cases();
  recipes(root / "objects" / "objects");
  for (const auto& [what, who] : notes) {
    std::printf("noted, %s:", what.c_str());
    for (const std::string& id : who) std::printf(" %s", id.c_str());
    std::printf("\n");
  }
  if (faults) std::printf("%ld faults\n", faults);
  else std::printf("no fault\n");
  return faults ? 1 : 0;
}
