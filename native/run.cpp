#include "run.h"

#include <algorithm>
#include <cmath>
#include <map>
#include <numbers>
#include <string>
#include <tuple>

namespace city::objects::recipes {
namespace {
constexpr double kRad = std::numbers::pi / 180, kNear = 2e-5, kFloor = 0.003, kLongest = 10;

using V3 = std::array<double, 3>;
using Corner = std::array<double, 8>;  // x y z, its way, u v
using Piece = std::vector<Corner>;

V3 cross(const V3& a, const V3& b) { return {a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]}; }
double dot(const V3& a, const V3& b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
double fold(double degrees) { return std::fmod(std::fmod(degrees + 540, 360) + 360, 360) - 180; }
double mitre(double turn) { return std::tan(std::copysign(std::min(std::abs(turn), 150.0), turn) / 2 * kRad); }

/// A flat piece cut by a line: what lies where `f` is not below nought, and the rest. Either may be empty.
template <class F>
void halves(const Piece& piece, F&& f, Piece& yes, Piece& no) {
  yes.clear();
  no.clear();
  std::vector<double> d(piece.size());
  double least = 1e300, most = -1e300;
  for (std::size_t k = 0; k < piece.size(); ++k) d[k] = f(piece[k]), least = std::min(least, d[k]), most = std::max(most, d[k]);
  if (least >= -kNear) return void(yes = piece);
  if (most <= kNear) return void(no = piece);
  for (std::size_t k = 0; k < piece.size(); ++k) {
    const std::size_t n = (k + 1) % piece.size();
    if (d[k] >= 0) yes.push_back(piece[k]);
    if (d[k] <= 0) no.push_back(piece[k]);
    if (d[k] * d[n] < 0) {
      Corner c{};
      const double t = d[k] / (d[k] - d[n]);
      for (std::size_t j = 0; j < c.size(); ++j) c[j] = piece[k][j] + (piece[n][j] - piece[k][j]) * t;
      yes.push_back(c);
      no.push_back(c);
    }
  }
  if (yes.size() < 3) yes.clear();
  if (no.size() < 3) no.clear();
}

void bow(double half, double high, std::vector<Spot>& out) {
  out.clear();
  if (high < 0.002) return;
  const double r = (half * half + high * high) / 2 / high, far = std::asin(std::min(1.0, half / r)), wide = high > half ? std::numbers::pi - far : far;
  for (int k = 1; k < 12; ++k) {
    const double t = -wide + 2 * wide * k / 12;
    out.push_back({r * std::sin(t), r * std::cos(t) - r + high});
  }
}
}  // namespace

std::vector<Place> places(std::span<const Spot> path) {
  std::vector<Spot> p;
  for (std::size_t k = 0; k < path.size(); ++k) {
    if (k == 0) {
      p.push_back(path[0]);
      continue;
    }
    const double x = path[k][0] - path[k - 1][0], z = path[k][1] - path[k - 1][1];
    const int n = std::max(1, static_cast<int>(std::ceil(std::hypot(x, z) / kLongest - 1e-6)));
    for (int i = 1; i <= n; ++i) p.push_back({path[k - 1][0] + x * i / n, path[k - 1][1] + z * i / n});
  }
  std::vector<Place> out;
  if (p.size() < 2) return out;
  const std::size_t n = p.size() - 1;
  const bool closed = p.size() > 3 && std::hypot(p[0][0] - p[n][0], p[0][1] - p[n][1]) < 0.01;
  const auto way = [&](std::size_t k) { return std::atan2(-(p[k + 1][1] - p[k][1]), p[k + 1][0] - p[k][0]) / kRad; };
  for (std::size_t k = 0; k < n; ++k) {
    const double len = std::hypot(p[k + 1][0] - p[k][0], p[k + 1][1] - p[k][1]);
    if (len > 0.05) out.push_back({List::parts, len, 0, {(p[k][0] + p[k + 1][0]) / 2, (p[k][1] + p[k + 1][1]) / 2}, way(k)});
  }
  for (std::size_t k = 1; k < n; ++k) out.push_back({List::corner, 1, fold(way(k) - way(k - 1)), p[k], way(k - 1)});
  if (closed) {
    out.push_back({List::corner, 1, fold(way(0) - way(n - 1)), p[0], way(n - 1)});
  } else {
    out.push_back({List::end, 1, 180, p[0], way(0) + 180});
    out.push_back({List::end, 1, 0, p[n], way(n - 1)});
  }
  return out;
}

std::vector<Spot> hole(std::span<const Named> cut, double y) {
  const auto of = [&](std::string_view name) {
    for (const Named& n : cut)
      if (n.name == name) return n.value;
    return 0.0;
  };
  const double w = of("w") / 2, rise = of("rise"), foot = of("foot"), top = y + of("h") - rise;
  std::vector<Spot> all{{-w, y + foot}}, arc;
  bow(w, foot, arc);
  for (const Spot& q : arc) all.push_back({q[0], y + foot - q[1]});
  all.push_back({w, y + foot});
  all.push_back({w, top});
  bow(w, rise, arc);
  for (const Spot& q : arc) all.push_back({-q[0], top + q[1]});
  all.push_back({-w, top});
  std::vector<Spot> out;
  for (std::size_t k = 0; k < all.size(); ++k) {
    const Spot& next = all[(k + 1) % all.size()];
    if (std::hypot(next[0] - all[k][0], next[1] - all[k][1]) > 1e-5) out.push_back({all[k][0], all[k][1] < kFloor ? -0.5 : all[k][1]});
  }
  return out;
}

class Run::Work {
 public:
  std::vector<Bucket> buckets;
  std::vector<Span> spans;

  Fault make(const Recipe& recipe, const Ask& ask, std::span<const Place> list, int level, std::span<Bite> bites) {
    for (Bucket& b : buckets) b.position.clear(), b.normal.clear(), b.uv.clear(), b.index.clear();
    spans.clear();
    for (Bite& b : bites) b.front = std::numeric_limits<double>::infinity(), b.back = -b.front;
    if (list.empty()) return {};
    measure(list);
    const double h0 = -list[0].yaw * kRad;
    for (std::size_t k = 0; k < list.size(); ++k) {
      Ask own = ask;
      own.len = list[k].len;
      own.turn = list[k].turn;
      if (Fault f = recipe.build(own, built_, list[k].which)) return f;
      if (Fault f = mesh_.make(built_, level)) return f;
      const double t = list[k].yaw * kRad, dx = list[k].at[0] - list[0].at[0], dz = list[k].at[1] - list[0].at[1];
      c_ = std::cos(t), s_ = std::sin(t), c0_ = std::cos(h0), s0_ = std::sin(h0);
      ox_ = dx * c0_ + dz * s0_, oz_ = -dx * s0_ + dz * c0_;
      add(list[k], k, bites);
    }
    return {};
  }

 private:
  struct Rim { double t0, t1, z0, z1; std::uint32_t bucket; int part, copy; double at(double t) const { return z0 + (z1 - z0) * (t - t0) / (t1 - t0); } };
  Built built_;
  Mesh mesh_;
  std::vector<double> from_;
  std::vector<Spot> bend_;
  double c_ = 1, s_ = 0, c0_ = 1, s0_ = 0, ox_ = 0, oz_ = 0;

  /// How far along the path each place is, and how the path bends at both ends of each straight.
  void measure(std::span<const Place> list) {
    from_.assign(list.size(), 0);
    bend_.assign(list.size(), {0, 0});
    double far = 0;
    for (std::size_t k = 0; k < list.size(); ++k)
      if (list[k].which == List::parts) from_[k] = far, far += list[k].len;
    for (std::size_t k = 0; k < list.size(); ++k) {
      const Place& p = list[k];
      if (p.which != List::parts) continue;
      const double x = std::cos(p.yaw * kRad) * p.len / 2, z = -std::sin(p.yaw * kRad) * p.len / 2;
      for (std::size_t n = 0; n < list.size(); ++n) {
        const Place& q = list[n];
        if (q.which == List::parts) continue;
        const bool starts = std::hypot(q.at[0] - p.at[0] + x, q.at[1] - p.at[1] + z) < 0.004, ends = std::hypot(q.at[0] - p.at[0] - x, q.at[1] - p.at[1] - z) < 0.004;
        if (q.which == List::corner) {
          if (starts) bend_[k][0] = q.turn;
          if (ends) bend_[k][1] = q.turn, from_[n] = from_[k] + p.len;
        } else if (starts && q.turn > 90) {
          from_[n] = from_[k];
        } else if (ends && q.turn < 90) {
          from_[n] = from_[k] + p.len;
        }
      }
    }
  }

  std::uint32_t like(const Bucket& b) {
    for (std::size_t k = 0; k < buckets.size(); ++k)
      if (buckets[k].material == b.material && buckets[k].picture == b.picture && buckets[k].both_sides == b.both_sides) return static_cast<std::uint32_t>(k);
    Bucket& made = buckets.emplace_back();
    made.material = b.material;
    made.picture = b.picture;
    made.both_sides = b.both_sides;
    return static_cast<std::uint32_t>(buckets.size() - 1);
  }
  Spot turned(double x, double z) const {
    const double X = x * c_ + z * s_, Z = -x * s_ + z * c_;
    return {X * c0_ + Z * s0_, -X * s0_ + Z * c0_};
  }
  std::uint32_t put(Bucket& to, const Corner& q) const {
    const auto n = static_cast<std::uint32_t>(to.position.size() / 3);
    const Spot p = turned(q[0], q[2]), w = turned(q[3], q[5]);
    float* const a = to.position.room(3);
    a[0] = static_cast<float>(p[0] + ox_), a[1] = static_cast<float>(q[1]), a[2] = static_cast<float>(p[1] + oz_);
    to.position.grew(3);
    float* const b = to.normal.room(3);
    b[0] = static_cast<float>(w[0]), b[1] = static_cast<float>(q[4]), b[2] = static_cast<float>(w[1]);
    to.normal.grew(3);
    float* const c = to.uv.room(2);
    c[0] = static_cast<float>(q[6]), c[1] = static_cast<float>(q[7]);
    to.uv.grew(2);
    return n;
  }
  static void three(Bucket& to, std::uint32_t a, std::uint32_t b, std::uint32_t c) {
    std::uint32_t* const i = to.index.room(3);
    i[0] = a, i[1] = b, i[2] = c;
    to.index.grew(3);
  }

  void add(const Place& place, std::size_t which, std::span<Bite> bites) {
    const bool straight = place.which == List::parts;
    const double half = straight ? place.len / 2 : 0, from = from_[which] + half, t0 = straight ? mitre(bend_[which][0]) : 0, t1 = straight ? mitre(bend_[which][1]) : 0;
    const double a = place.which == List::corner ? place.turn * kRad : 0;
    const V3 next{std::cos(a), 0, -std::sin(a)};
    std::vector<Bite*> mine;
    for (Bite& b : bites)
      if (straight && b.place == which) mine.push_back(&b);
    std::vector<std::vector<std::vector<Rim>>> rims(mine.size());
    for (std::size_t w = 0; w < mine.size(); ++w) rims[w].resize(mine[w]->outline.size());
    std::vector<char> led;
    for (const Part& p : built_.parts) {
      if (static_cast<std::size_t>(p.part) >= led.size()) led.resize(static_cast<std::size_t>(p.part) + 1, 0);
      if (p.joined || (p.shape == Shape::shell && !p.points.empty() && p.picture.empty() && !p.fit)) led[static_cast<std::size_t>(p.part)] = 1;
    }
    std::vector<Piece> left, kept;
    Piece yes, no, rest;
    for (const Span& s : mesh_.spans()) {
      const Bucket& b = mesh_.buckets()[s.bucket];
      const std::uint32_t number = like(b);
      Bucket& to = buckets[number];
      const std::size_t start = to.index.size();
      std::map<std::tuple<std::uint32_t, double, double>, std::uint32_t> known;
      const bool is_led = led[static_cast<std::size_t>(s.part)] && from != 0;
      for (std::size_t i = s.from; i < s.to; i += 3) {
        const std::array<std::uint32_t, 3> ids{b.index[i], b.index[i + 1], b.index[i + 2]};
        Piece tri(3);
        for (std::size_t k = 0; k < 3; ++k) {
          const std::size_t v = ids[k];
          tri[k] = {b.position[v * 3], b.position[v * 3 + 1], b.position[v * 3 + 2], b.normal[v * 3], b.normal[v * 3 + 1], b.normal[v * 3 + 2], b.uv[v * 2], b.uv[v * 2 + 1]};
        }
        double U = 0, V = 0;
        if (is_led) {  // how the texture runs along the path
          const V3 e{tri[1][0] - tri[0][0], tri[1][1] - tri[0][1], tri[1][2] - tri[0][2]}, f{tri[2][0] - tri[0][0], tri[2][1] - tri[0][1], tri[2][2] - tri[0][2]}, n = cross(e, f);
          const double area = dot(n, n);
          if (area > 1e-16) {
            const V3 way = std::abs(tri[0][3] * next[0] + tri[0][5] * next[2]) < std::abs(tri[0][3]) ? next : V3{1, 0, 0};
            const double p = dot(cross(f, n), way) / area, q = dot(cross(n, e), way) / area;
            U = rounded((tri[1][6] - tri[0][6]) * p + (tri[2][6] - tri[0][6]) * q) * from;
            V = rounded((tri[1][7] - tri[0][7]) * p + (tri[2][7] - tri[0][7]) * q) * from;
          }
        }
        left.assign(1, tri);
        bool cut = false;
        if (!s.as_is) {
          for (const int end : {1, 0}) {
            const double slope = end ? t1 : t0;
            if (slope == 0) continue;
            kept.clear();
            for (const Piece& p : left) {
              halves(p, [&](const Corner& q) { return half + q[2] * slope + (end ? -q[0] : q[0]); }, yes, no);
              if (!no.empty()) cut = true;
              if (!yes.empty()) kept.push_back(yes);
            }
            left.swap(kept);
          }
          for (std::size_t w = 0; w < mine.size(); ++w) {
            const std::vector<Spot>& line = mine[w]->outline;
            kept.clear();
            for (const Piece& p : left) {
              const std::size_t before = kept.size();
              rest = p;
              for (std::size_t j = 0; j < line.size() && !rest.empty(); ++j) {
                const Spot &o = line[j], &z = line[(j + 1) % line.size()];
                const double ex = z[0] - o[0], ey = z[1] - o[1], l = std::hypot(ex, ey);
                halves(rest, [&](const Corner& q) { return (ex * (q[1] - o[1]) - ey * (q[0] - o[0])) / l; }, yes, no);
                if (!no.empty()) kept.push_back(no);
                rest = yes;
              }
              if (rest.empty()) {
                kept.resize(before);
                kept.push_back(p);
                continue;
              }
              cut = true;
              note(line, rest, rims[w], number, s);
            }
            left.swap(kept);
          }
        }
        if (left.empty()) continue;
        if (!cut) {
          std::array<std::uint32_t, 3> n{};
          for (std::size_t k = 0; k < 3; ++k) {
            const auto [it, fresh] = known.try_emplace({ids[k], U, V}, 0u);
            if (fresh) {
              tri[k][6] += U, tri[k][7] += V;
              it->second = put(to, tri[k]);
            }
            n[k] = it->second;
          }
          three(to, n[0], n[1], n[2]);
          continue;
        }
        for (Piece& p : left) {
          std::uint32_t first = 0, last = 0;
          for (std::size_t k = 0; k < p.size(); ++k) {
            p[k][6] += U, p[k][7] += V;
            const std::uint32_t n = put(to, p[k]);
            if (k == 0) first = n;
            if (k > 1) three(to, first, last, n);
            last = n;
          }
        }
      }
      if (to.index.size() > start) spans.push_back({s.part, s.copy, s.as_is, s.more && !spans.empty() && spans.back().part == s.part && spans.back().copy == s.copy, number, start, to.index.size(), s.bough});
    }
    for (std::size_t w = 0; w < mine.size(); ++w)
      for (std::size_t j = 0; j < mine[w]->outline.size(); ++j) reveal(*mine[w], j, rims[w][j], from);
  }

  static void note(const std::vector<Spot>& line, const Piece& piece, std::vector<std::vector<Rim>>& rims, std::uint32_t bucket, const Span& s) {
    for (std::size_t j = 0; j < line.size(); ++j) {
      const Spot &o = line[j], &z = line[(j + 1) % line.size()];
      const double ex = z[0] - o[0], ey = z[1] - o[1], l = std::hypot(ex, ey);
      const auto off = [&](const Corner& q) { return std::abs(ex * (q[1] - o[1]) - ey * (q[0] - o[0])) / l; };
      const auto along = [&](const Corner& q) { return ((q[0] - o[0]) * ex + (q[1] - o[1]) * ey) / l / l; };
      for (std::size_t k = 0; k < piece.size(); ++k) {
        const Corner &p = piece[k], &q = piece[(k + 1) % piece.size()];
        if (off(p) >= 1e-4 || off(q) >= 1e-4) continue;
        const double a = along(p), b = along(q);
        if (std::abs(a - b) <= 1e-5) continue;
        rims[j].push_back({std::min(a, b), std::max(a, b), a < b ? p[2] : q[2], a < b ? q[2] : p[2], bucket, s.part, s.copy});
      }
    }
  }

  /// One side of a hole, from the wall's outer face to its inner one.
  void reveal(Bite& bite, std::size_t j, const std::vector<Rim>& rims, double from) {
    const Spot &o = bite.outline[j], &z = bite.outline[(j + 1) % bite.outline.size()];
    const double ex = z[0] - o[0], ey = z[1] - o[1], l = std::hypot(ex, ey);
    if (rims.empty() || (o[1] < kFloor && z[1] < kFloor)) return;
    std::vector<double> stops;
    for (const Rim& r : rims) stops.push_back(rounded(r.t0 * 1e4) / 1e4), stops.push_back(rounded(r.t1 * 1e4) / 1e4);
    std::sort(stops.begin(), stops.end());
    stops.erase(std::unique(stops.begin(), stops.end()), stops.end());
    for (std::size_t k = 0; k + 1 < stops.size(); ++k) {
      const double t0 = stops[k], t1 = stops[k + 1], mid = (t0 + t1) / 2;
      const Rim *front = nullptr, *back = nullptr;
      for (const Rim& r : rims) {
        if (r.t0 >= mid || r.t1 <= mid) continue;
        if (!front || r.at(mid) > front->at(mid)) front = &r;
        if (!back || r.at(mid) < back->at(mid)) back = &r;
      }
      if (!front || front->at(mid) - back->at(mid) < 0.003) continue;
      Bucket& to = buckets[front->bucket];
      const std::size_t start = to.index.size();
      const bool flat = std::abs(ex) > std::abs(ey);
      std::array<std::uint32_t, 4> n{};
      for (std::size_t c = 0; c < 4; ++c) {
        const double t = c == 0 || c == 3 ? t0 : t1, deep = (c < 2 ? front : back)->at(t), x = o[0] + ex * t, y = o[1] + ey * t;
        if (c < 2) bite.front = std::min(bite.front, deep);
        else bite.back = std::max(bite.back, deep);
        n[c] = put(to, {x, y, deep, -ey / l, ex / l, 0, flat ? x + from : deep, flat ? deep : y});
      }
      three(to, n[0], n[1], n[2]);
      three(to, n[0], n[2], n[3]);
      spans.push_back({front->part, front->copy, false, false, front->bucket, start, to.index.size()});
    }
  }
};

Run::Run() : work_(std::make_unique<Work>()) {}
Run::~Run() = default;
Run::Run(Run&&) noexcept = default;
Run& Run::operator=(Run&&) noexcept = default;
Fault Run::make(const Recipe& recipe, const Ask& ask, std::span<const Place> places, int level, std::span<Bite> bites) { return work_->make(recipe, ask, places, level, bites); }
std::span<const Bucket> Run::buckets() const { return work_->buckets; }
std::span<const Span> Run::spans() const { return work_->spans; }
std::size_t Run::triangles() const {
  std::size_t n = 0;
  for (const Bucket& b : work_->buckets) n += b.index.size() / 3;
  return n;
}

}  // namespace city::objects::recipes
