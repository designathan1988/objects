#include "finish.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <string>
#include <utility>

namespace city::objects::recipes {
namespace {

using V3 = std::array<double, 3>;
constexpr double kFar = std::numeric_limits<double>::infinity();

double dot(const V3& a, const V3& b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
double length(const V3& a) { return std::sqrt(dot(a, a)); }

// ------------------------------------------------------------------ chance: one lattice for every program
double chance(std::int32_t x, std::int32_t y, std::int32_t z) {
  std::uint32_t h = static_cast<std::uint32_t>(x) * 374761393U + static_cast<std::uint32_t>(y) * 668265263U + static_cast<std::uint32_t>(z) * 1440662683U;
  h = (h ^ (h >> 13)) * 1274126177U;
  h ^= h >> 16;
  return h / 4294967296.0;
}
/// Smooth chance between -1 and 1 at a point of space.
double noise(double x, double y, double z) {
  const double i = std::floor(x), j = std::floor(y), k = std::floor(z);
  double a = x - i, b = y - j, c = z - k;
  a = a * a * (3 - 2 * a);
  b = b * b * (3 - 2 * b);
  c = c * c * (3 - 2 * c);
  const auto I = static_cast<std::int32_t>(i), J = static_cast<std::int32_t>(j), K = static_cast<std::int32_t>(k);
  const auto mix = [](double p, double q, double t) { return p + (q - p) * t; };
  const auto level = [&](std::int32_t d) { return mix(mix(chance(I, J, K + d), chance(I + 1, J, K + d), a), mix(chance(I, J + 1, K + d), chance(I + 1, J + 1, K + d), a), b); };
  return 2 * mix(level(0), level(1), c) - 1;
}
/// How far an old surface has gone from where it was built, at a point: the same for whatever stands there.
V3 bend(double a, double x, double y, double z) {
  const auto low = [&](double q) { return noise(x * 0.55 + q, y * 0.55 - q, z * 0.55 + 2 * q); };
  const auto mid = [&](double q) { return noise(x * 2.3 - q, y * 2.3 + q, z * 2.3); };
  const auto fine = [&](double q) { return noise(x * 7.1 + q, y * 7.1, z * 7.1 - q); };
  return {a * (low(11.3) + 0.6 * mid(4.7) + 0.35 * fine(9.1)), 0.5 * a * (low(23.9) + 0.6 * mid(8.3)), a * (low(37.1) + 0.6 * mid(15.7) + 0.35 * fine(2.9))};
}

// ------------------------------------------------------------------ a table from a key to a number
class Table {
 public:
  void clear(std::size_t expected) {
    std::size_t room = 64;
    while (room < expected * 2) room *= 2;
    if (keys_.size() < room) {
      keys_.assign(room, kNone);
      values_.resize(room);
    } else {
      std::fill_n(keys_.begin(), room, kNone);  // of a great table only what is needed: most parts are small
    }
    mask_ = room - 1;
    count_ = 0;
  }
  int* find(std::uint64_t key) {
    for (std::size_t k = spread(key) & mask_;; k = (k + 1) & mask_) {
      if (keys_[k] == key) return &values_[k];
      if (keys_[k] == kNone) return nullptr;
    }
  }
  /// Its place, new and `fresh` where there was none.
  int& at(std::uint64_t key, int fresh) {
    if (count_ * 10 > (mask_ + 1) * 6) grow();
    for (std::size_t k = spread(key) & mask_;; k = (k + 1) & mask_) {
      if (keys_[k] == key) return values_[k];
      if (keys_[k] == kNone) {
        keys_[k] = key;
        values_[k] = fresh;
        ++count_;
        return values_[k];
      }
    }
  }

 private:
  static constexpr std::uint64_t kNone = ~std::uint64_t{0};
  static std::size_t spread(std::uint64_t x) {
    x ^= x >> 31;
    x *= 0x9E3779B97F4A7C15ULL;
    return static_cast<std::size_t>(x ^ (x >> 29));
  }
  void grow() {
    const std::size_t was = mask_ + 1;
    std::vector<std::uint64_t> keys(was * 2, kNone);
    std::vector<int> values(keys.size());
    keys.swap(keys_);
    values.swap(values_);
    mask_ = keys_.size() - 1;
    count_ = 0;
    for (std::size_t k = 0; k < was; ++k)
      if (keys[k] != kNone) at(keys[k], values[k]);
  }
  std::vector<std::uint64_t> keys_;
  std::vector<int> values_;
  std::size_t mask_ = 0, count_ = 0;
};

// ------------------------------------------------------------------ rays
/// All triangles of an object in a tree of boxes.
class Rays {
 public:
  std::vector<float> t;  // nine numbers each
  void build() {
    const int n = static_cast<int>(t.size() / 9);
    order_.resize(static_cast<std::size_t>(n));
    mid_.resize(static_cast<std::size_t>(n) * 3);
    for (int i = 0; i < n; ++i) {
      order_[static_cast<std::size_t>(i)] = i;
      for (std::size_t k = 0; k < 3; ++k) {
        const std::size_t q = static_cast<std::size_t>(i) * 9 + k;
        mid_[static_cast<std::size_t>(i) * 3 + k] = (t[q] + t[q + 3] + t[q + 6]) / 3;
      }
    }
    nodes_.clear();
    if (n) grow(0, n);
  }
  /// Is there anything on the way from o along d, nearer than `far`?
  bool blocked(const V3& o, const V3& d, double far) const {
    if (nodes_.empty()) return false;
    double inverse[3];
    for (std::size_t k = 0; k < 3; ++k) inverse[k] = 1 / (d[k] != 0 ? d[k] : 1e-12);
    int stack[128], top = 0;
    stack[top++] = 0;
    while (top) {
      const Node& b = nodes_[static_cast<std::size_t>(stack[--top])];
      double lo = -kFar, hi = kFar;
      for (std::size_t k = 0; k < 3; ++k) {
        const double p = (b.low[k] - o[k]) * inverse[k], q = (b.high[k] - o[k]) * inverse[k];
        lo = std::max(lo, std::min(p, q));
        hi = std::min(hi, std::max(p, q));
      }
      if (hi < 0 || lo > hi || lo > far) continue;
      if (b.right >= 0) {
        stack[top++] = b.right;
        stack[top++] = b.from;  // the left one
        continue;
      }
      for (int w = b.from; w < b.to; ++w) {
        const float* const q = t.data() + static_cast<std::size_t>(order_[static_cast<std::size_t>(w)]) * 9;
        const double ux = double{q[3]} - q[0], uy = double{q[4]} - q[1], uz = double{q[5]} - q[2], vx = double{q[6]} - q[0], vy = double{q[7]} - q[1], vz = double{q[8]} - q[2];
        const double px = d[1] * vz - d[2] * vy, py = d[2] * vx - d[0] * vz, pz = d[0] * vy - d[1] * vx, det = ux * px + uy * py + uz * pz;
        if (std::fabs(det) < 1e-14) continue;
        const double k = 1 / det, sx = o[0] - q[0], sy = o[1] - q[1], sz = o[2] - q[2], r = (sx * px + sy * py + sz * pz) * k;
        if (r < 0 || r > 1) continue;
        const double cx = sy * uz - sz * uy, cy = sz * ux - sx * uz, cz = sx * uy - sy * ux, s = (d[0] * cx + d[1] * cy + d[2] * cz) * k;
        if (s < 0 || r + s > 1) continue;
        const double at = (vx * cx + vy * cy + vz * cz) * k;
        if (at > 0 && at < far) return true;
      }
    }
    return false;
  }

 private:
  struct Node {
    float low[3], high[3];
    int from = 0, to = 0, right = -1;  // of a branch `from` is its left child
  };
  int grow(int from, int to) {
    const int me = static_cast<int>(nodes_.size());
    Node b;
    float low[3], high[3];
    for (std::size_t k = 0; k < 3; ++k) {
      b.low[k] = low[k] = 1e9F;
      b.high[k] = high[k] = -1e9F;
    }
    for (int q = from; q < to; ++q) {
      const std::size_t i = static_cast<std::size_t>(order_[static_cast<std::size_t>(q)]);
      for (std::size_t k = 0; k < 3; ++k) {
        for (std::size_t w = 0; w < 3; ++w) {
          b.low[k] = std::min(b.low[k], t[i * 9 + w * 3 + k]);
          b.high[k] = std::max(b.high[k], t[i * 9 + w * 3 + k]);
        }
        low[k] = std::min(low[k], mid_[i * 3 + k]);
        high[k] = std::max(high[k], mid_[i * 3 + k]);
      }
    }
    b.from = from;
    b.to = to;
    nodes_.push_back(b);
    if (to - from <= 4) return me;
    std::size_t axis = 0;
    for (std::size_t k = 1; k < 3; ++k)
      if (high[k] - low[k] > high[axis] - low[axis]) axis = k;
    const float cut = (low[axis] + high[axis]) / 2;
    int i = from, j = to - 1;
    while (i <= j) {
      if (mid_[static_cast<std::size_t>(order_[static_cast<std::size_t>(i)]) * 3 + axis] < cut) ++i;
      else std::swap(order_[static_cast<std::size_t>(i)], order_[static_cast<std::size_t>(j--)]);
    }
    if (i == from || i == to) i = (from + to) / 2;
    const int left = grow(from, i), right = grow(i, to);
    nodes_[static_cast<std::size_t>(me)].from = left;
    nodes_[static_cast<std::size_t>(me)].right = right;
    return me;
  }
  std::vector<int> order_;
  std::vector<float> mid_;
  std::vector<Node> nodes_;
};

// ------------------------------------------------------------------ the mesh of one part, or of one body, while it is worked on
struct Corner { double n[3], u, v; };
struct Edge {
  int a, b, t, k, u = -1, j = 0, many = 1;  // it runs a -> b in triangle t, whose corner k it leaves
  bool sharp = false, border = false, convex = false, free = false;
};
std::uint64_t key_of(int a, int b) { return a < b ? static_cast<std::uint64_t>(a) << 32 | static_cast<std::uint32_t>(b) : static_cast<std::uint64_t>(b) << 32 | static_cast<std::uint32_t>(a); }

struct Shape_ {
  std::vector<V3> P;                  // points
  std::vector<std::array<int, 3>> T;  // triangles
  std::vector<std::array<Corner, 3>> C;
  std::vector<int> own;    // whose span
  std::vector<char> strip;  // it belongs to an edge that was taken off
};
struct Body : Shape_ {
  std::vector<Edge> edges;
  std::vector<char> on_edge;  // of the points of strips
  std::vector<double> broken;
  std::vector<V3> stood;  // where a point of a break stood before; `has_stood`
  std::vector<char> has_stood;
  bool carried = false, worked = false;
  double wide = 0, least = kFar, area = 0;
};

double normal_of(const Shape_& g, std::size_t t, V3& out) {
  const V3 &a = g.P[static_cast<std::size_t>(g.T[t][0])], &b = g.P[static_cast<std::size_t>(g.T[t][1])], &c = g.P[static_cast<std::size_t>(g.T[t][2])];
  const double x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2], u = c[0] - a[0], v = c[1] - a[1], w = c[2] - a[2];
  const double nx = y * w - z * v, ny = z * u - x * w, nz = x * v - y * u, l = std::sqrt(nx * nx + ny * ny + nz * nz), k = l > 0 ? l : 1;
  out = {nx / k, ny / k, nz / k};
  return l / 2;
}
Corner between(const Corner& a, const Corner& b) {
  Corner c{};
  double l = 0;
  for (std::size_t k = 0; k < 3; ++k) {
    c.n[k] = a.n[k] + b.n[k];
    l += c.n[k] * c.n[k];
  }
  l = l > 0 ? std::sqrt(l) : 1;
  for (double& x : c.n) x /= l;
  c.u = (a.u + b.u) / 2;
  c.v = (a.v + b.v) / 2;
  return c;
}

const std::array<std::array<double, 4>, 16>& spread() {
  static const auto made = [] {
    std::array<std::array<double, 4>, 16> s{};
    for (std::size_t i = 0; i < 16; ++i) {
      const double r = std::sqrt((static_cast<double>(i) + 0.5) / 16), a = static_cast<double>(i) * 2.399963, q = static_cast<double>(i) * 0.618034;
      s[i] = {r * std::cos(a), r * std::sin(a), std::sqrt(1 - r * r), 0.12 + 1.3 * (q - std::floor(q))};
    }
    return s;
  }();
  return made;
}
const std::array<V3, 6>& sky() {
  static const auto made = [] {
    std::array<V3, 6> s{};
    const double at[6][2] = {{0, 0}, {0.45, 0.0}, {-0.22, 0.39}, {-0.22, -0.39}, {0.25, 0.75}, {-0.75, -0.1}};
    for (std::size_t i = 0; i < 6; ++i) {
      const double l = std::sqrt(at[i][0] * at[i][0] + 1 + at[i][1] * at[i][1]);
      s[i] = {at[i][0] / l, 1 / l, at[i][1] / l};
    }
    return s;
  }();
  return made;
}

}  // namespace

double Wear::usual_round(std::string_view finish) {
  constexpr std::pair<std::string_view, double> usual[] = {{"wood", 0.0025}, {"metal", 0.0015}, {"stone", 0.006}, {"concrete", 0.012}, {"brick", 0.006}, {"plaster", 0.008}, {"stucco", 0.010}, {"ceramic", 0.003}, {"porcelain", 0.004},
                                                           {"laminate", 0.0015}, {"panel", 0.002}, {"terrazzo", 0.004}, {"paint", 0.002}, {"emulsion", 0.006}, {"slate", 0.002}, {"roofing", 0.003}, {"tile", 0.002}};
  for (const auto& [name, r] : usual)
    if (name == finish) return r;
  return 0;
}

class Finisher::Work {
 public:
  std::vector<Bucket> made;
  std::size_t used = 0;

  void make(std::span<const Bucket> from, std::span<const Span> spans, const std::function<Wear(std::string_view)>& of, const Want& want) {
    from_ = from;
    want_ = want;
    used = 0;
    wears_.clear();
    double count = 0;
    rays_.t.clear();
    for (const Bucket& b : from) {
      wears_.push_back(of(std::string_view(b.material).substr(0, b.material.find('#'))));
      count += static_cast<double>(b.index.size() / 3);
      if (b.both_sides) continue;  // leaves let the sky through
      for (const std::uint32_t i : b.index.all())
        for (std::size_t k = 0; k < 3; ++k) rays_.t.push_back(b.position[i * std::size_t{3} + k]);
      if (used == made.size()) made.emplace_back();
    }
    while (made.size() < from.size()) made.emplace_back();
    used = from.size();
    for (std::size_t k = 0; k < from.size(); ++k) {
      Bucket& b = made[k];
      b.material = from[k].material;
      b.picture = from[k].picture;
      b.both_sides = from[k].both_sides;
      b.moving = from[k].moving;
      b.which = from[k].which;
      b.position.clear();
      b.normal.clear();
      b.uv.clear();
      b.index.clear();
      b.colour.clear();
    }
    rays_.build();
    sort_out(spans);
    double room = want.most - count;
    room = take_edges(room);
    cut_faces(room);
    set_down();
    std::size_t kept = 0;
    for (std::size_t k = 0; k < used; ++k)
      if (!made[k].index.empty()) {
        if (k != kept) std::swap(made[k], made[kept]);
        ++kept;
      }
    used = kept;
  }

 private:
  struct Job {
    std::vector<Span> spans;
    Wear wear;
    double size = 0;
    V3 lo{}, hi{};
    bool as_is = false, many = false;
    Body body;
  };

  static constexpr double kCell = 1e-4;  // points nearer than a third of this are one

  // ---- which triangles are finished together
  void gather(const std::vector<Span>& spans, Shape_& g) {
    g.P.clear();
    g.T.clear();
    g.C.clear();
    g.own.clear();
    g.strip.clear();
    cells_.clear(256);
    chain_.clear();
    int which = 0;
    for (const Span& s : spans) {
      const Bucket& b = from_[s.bucket];
      for (std::size_t i = s.from; i < s.to; i += 3) {
        std::array<int, 3> ids{};
        std::array<Corner, 3> cs{};
        for (std::size_t k = 0; k < 3; ++k) {
          const std::size_t v = b.index[i + k];
          ids[k] = point(g, {b.position[v * 3], b.position[v * 3 + 1], b.position[v * 3 + 2]});
          cs[k] = {{b.normal[v * 3], b.normal[v * 3 + 1], b.normal[v * 3 + 2]}, b.uv[v * 2], b.uv[v * 2 + 1]};
        }
        if (ids[0] == ids[1] || ids[1] == ids[2] || ids[0] == ids[2]) continue;
        g.T.push_back(ids);
        g.C.push_back(cs);
        g.own.push_back(which);
        g.strip.push_back(0);
      }
      ++which;
    }
  }
  static std::uint64_t cell(std::int64_t i, std::int64_t j, std::int64_t k) {
    return (static_cast<std::uint64_t>(i) * 73856093ULL ^ static_cast<std::uint64_t>(j) * 19349669083ULL ^ static_cast<std::uint64_t>(k) * 83492791000003ULL) >> 1;
  }
  int point(Shape_& g, const V3& p) {
    std::int64_t lo[3], hi[3], in[3];
    for (std::size_t k = 0; k < 3; ++k) {
      const double c = p[k] / kCell;
      lo[k] = static_cast<std::int64_t>(std::floor(c - 0.34));
      hi[k] = static_cast<std::int64_t>(std::floor(c + 0.34));
      in[k] = static_cast<std::int64_t>(std::floor(c));
    }
    for (std::int64_t i = lo[0]; i <= hi[0]; ++i)
      for (std::int64_t j = lo[1]; j <= hi[1]; ++j)
        for (std::int64_t k = lo[2]; k <= hi[2]; ++k)
          if (const int* first = cells_.find(cell(i, j, k)))
            for (int v = *first; v >= 0; v = chain_[static_cast<std::size_t>(v)]) {
              const V3& q = g.P[static_cast<std::size_t>(v)];
              if (std::fabs(q[0] - p[0]) + std::fabs(q[1] - p[1]) + std::fabs(q[2] - p[2]) < kCell * 0.6) return v;
            }
    const int v = static_cast<int>(g.P.size());
    g.P.push_back(p);
    int& first = cells_.at(cell(in[0], in[1], in[2]), -1);
    chain_.push_back(first);
    first = v;
    return v;
  }
  /// How many triangles each edge has: `count_` by its key.
  void counted(const Shape_& g) {
    count_.clear(g.T.size() * 2);
    for (const auto& t : g.T)
      for (std::size_t k = 0; k < 3; ++k) ++count_.at(key_of(t[k], t[(k + 1) % 3]), 0);
  }
  bool is_open(const Shape_& g) {
    counted(g);
    for (const auto& t : g.T)
      for (std::size_t k = 0; k < 3; ++k)
        if (*count_.find(key_of(t[k], t[(k + 1) % 3])) == 1) return true;
    return false;
  }

  void sort_out(std::span<const Span> spans) {
    jobs_.clear();
    for (const Span& s : spans) {
      if (!s.more || jobs_.empty()) {
        jobs_.emplace_back();
        jobs_.back().as_is = s.as_is;
        jobs_.back().wear = wears_[s.bucket];
      }
      jobs_.back().spans.push_back(s);
    }
    for (Job& j : jobs_) {
      V3 lo{1e9, 1e9, 1e9}, hi{-1e9, -1e9, -1e9};
      for (const Span& s : j.spans) {
        const Bucket& b = from_[s.bucket];
        for (std::size_t i = s.from; i < s.to; ++i)
          for (std::size_t k = 0; k < 3; ++k) {
            const double v = b.position[b.index[i] * std::size_t{3} + k];
            lo[k] = std::min(lo[k], v);
            hi[k] = std::max(hi[k], v);
          }
      }
      j.size = j.as_is ? 0 : length({hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]});
      j.lo = lo;
      j.hi = hi;
    }
    // open pieces of old materials that move together are one body: wall and roof break together, whatever each is made of
    std::vector<std::pair<std::string, std::size_t>> bodies;
    std::vector<char> gone(jobs_.size(), 0);
    for (std::size_t n = 0; n < jobs_.size(); ++n) {
      Job& j = jobs_[n];
      if (j.as_is || !j.wear.masks || j.spans.size() != 1) continue;
      gather(j.spans, probe_);
      if (!is_open(probe_)) continue;
      const Bucket& b = from_[j.spans[0].bucket];
      std::string key = j.wear.chip > 0 ? std::string() : b.material;
      key += '|' + b.picture + '|' + (b.both_sides ? '1' : '0') + '|' + b.moving + '|' + std::to_string(b.which);
      const auto found = std::find_if(bodies.begin(), bodies.end(), [&](const auto& q) { return q.first == key; });
      if (found == bodies.end()) {
        bodies.emplace_back(std::move(key), n);
        continue;
      }
      Job& all = jobs_[found->second];
      all.wear.round = std::max(all.wear.round, j.wear.round);
      all.wear.chip = std::max(all.wear.chip, j.wear.chip);
      all.wear.uneven = std::max(all.wear.uneven, j.wear.uneven);
      all.spans.push_back(j.spans[0]);
      all.size = std::max(all.size, j.size);
      for (std::size_t k = 0; k < 3; ++k) {
        all.lo[k] = std::min(all.lo[k], j.lo[k]);
        all.hi[k] = std::max(all.hi[k], j.hi[k]);
      }
      all.many = true;
      gone[n] = 1;
    }
    std::size_t kept = 0;
    for (std::size_t n = 0; n < jobs_.size(); ++n)
      if (!gone[n]) {
        if (kept != n) jobs_[kept] = std::move(jobs_[n]);
        ++kept;
      }
    jobs_.resize(kept);
    by_.clear();
    for (Job& j : jobs_)
      if (!j.as_is) by_.push_back(&j);
    std::stable_sort(by_.begin(), by_.end(), [](const Job* a, const Job* b) { return a->size > b->size; });
  }

  /// Pieces of one wall become one body: an edge gets the corners of its neighbours that lie on it, so that both sides share every point.
  void knit(Shape_& g) {
    for (int round = 0; round < 3; ++round) {
      counted(g);
      ends_.clear();
      std::vector<char> is_end(g.P.size(), 0);
      const std::size_t n = g.T.size();
      for (const auto& t : g.T)
        for (std::size_t k = 0; k < 3; ++k)
          if (*count_.find(key_of(t[k], t[(k + 1) % 3])) == 1) is_end[static_cast<std::size_t>(t[k])] = is_end[static_cast<std::size_t>(t[(k + 1) % 3])] = 1;
      for (std::size_t v = 0; v < is_end.size(); ++v)
        if (is_end[v]) ends_.push_back(static_cast<int>(v));
      if (ends_.empty()) return;
      std::sort(ends_.begin(), ends_.end(), [&](int a, int b) { return g.P[static_cast<std::size_t>(a)][0] < g.P[static_cast<std::size_t>(b)][0]; });
      bool cut = false;
      std::vector<std::pair<double, int>> on;
      for (std::size_t t = 0; t < n; ++t)
        for (std::size_t k = 0; k < 3; ++k) {
          const std::array<int, 3> v = {g.T[t][k], g.T[t][(k + 1) % 3], g.T[t][(k + 2) % 3]};
          const std::array<Corner, 3> c = {g.C[t][k], g.C[t][(k + 1) % 3], g.C[t][(k + 2) % 3]};
          const V3 a = g.P[static_cast<std::size_t>(v[0])], b = g.P[static_cast<std::size_t>(v[1])], d = {b[0] - a[0], b[1] - a[1], b[2] - a[2]};
          const double l2 = dot(d, d), l = std::sqrt(l2), lo = std::min(a[0], b[0]) - 3e-4, hi = std::max(a[0], b[0]) + 3e-4;
          on.clear();
          for (auto i = std::lower_bound(ends_.begin(), ends_.end(), lo, [&](int q, double x) { return g.P[static_cast<std::size_t>(q)][0] < x; }); i != ends_.end() && g.P[static_cast<std::size_t>(*i)][0] <= hi; ++i) {
            if (*i == v[0] || *i == v[1]) continue;
            const V3& q = g.P[static_cast<std::size_t>(*i)];
            const V3 e = {q[0] - a[0], q[1] - a[1], q[2] - a[2]};
            const double f = dot(e, d) / l2;
            if (f * l < 5e-4 || (1 - f) * l < 5e-4) continue;
            if (length({e[0] - d[0] * f, e[1] - d[1] * f, e[2] - d[2] * f}) < 3e-4) on.emplace_back(f, *i);
          }
          if (on.empty()) continue;
          std::stable_sort(on.begin(), on.end(), [](const auto& x, const auto& y) { return x.first < y.first; });
          cut = true;
          const auto corner = [&](double f) {
            Corner q = c[0];
            for (std::size_t w = 0; w < 3; ++w) q.n[w] += (c[1].n[w] - c[0].n[w]) * f;
            q.u += (c[1].u - c[0].u) * f;
            q.v += (c[1].v - c[0].v) * f;
            return q;
          };
          on.emplace_back(1, v[1]);
          double was = 0;
          int last = v[0];
          bool first = true;
          for (const auto& [f, q] : on) {
            const std::array<int, 3> ids = {last, q, v[2]};
            const std::array<Corner, 3> cs = {corner(was), corner(f), c[2]};
            if (first) {
              g.T[t] = ids;
              g.C[t] = cs;
            } else {
              g.T.push_back(ids);
              g.C.push_back(cs);
              g.own.push_back(g.own[t]);
              g.strip.push_back(0);
            }
            first = false;
            was = f;
            last = q;
          }
          break;  // a triangle is cut along one edge a round
        }
      if (!cut) return;
    }
  }

  // ---- the edges where the light breaks
  void creases(Body& g) {
    g.edges.clear();
    find_.clear(g.T.size() * 2);
    for (std::size_t t = 0; t < g.T.size(); ++t)
      for (std::size_t k = 0; k < 3; ++k) {
        const int a = g.T[t][k], b = g.T[t][(k + 1) % 3];
        int& at = find_.at(key_of(a, b), -1);
        if (at < 0) {
          at = static_cast<int>(g.edges.size());
          g.edges.push_back({a, b, static_cast<int>(t), static_cast<int>(k)});
        } else {
          Edge& e = g.edges[static_cast<std::size_t>(at)];
          ++e.many;
          e.u = static_cast<int>(t);
          e.j = static_cast<int>(k);
        }
      }
    V3 A{}, B{};
    for (Edge& e : g.edges) {
      if (e.many != 2) {
        e.border = true;
        continue;
      }
      const std::size_t t = static_cast<std::size_t>(e.t), u = static_cast<std::size_t>(e.u);
      normal_of(g, t, A);
      normal_of(g, u, B);
      if (dot(A, B) > 0.90) continue;
      const auto corner = [&](std::size_t q, int v) -> const Corner& {
        for (std::size_t k = 0; k < 3; ++k)
          if (g.T[q][k] == v) return g.C[q][k];
        return g.C[q][0];
      };
      int alike = 0;  // a round thing drawn with few sides is not sharp: its two faces share the way they look
      for (const int v : {e.a, e.b}) {
        const Corner &x = corner(t, v), &y = corner(u, v);
        if (x.n[0] * y.n[0] + x.n[1] * y.n[1] + x.n[2] * y.n[2] > 0.94) ++alike;
      }
      if (alike == 2) continue;
      e.sharp = true;
      const V3 &o = g.P[static_cast<std::size_t>(g.T[u][static_cast<std::size_t>(e.j + 2) % 3])], &a = g.P[static_cast<std::size_t>(e.a)], &b = g.P[static_cast<std::size_t>(e.b)];
      e.convex = (o[0] - a[0]) * A[0] + (o[1] - a[1]) * A[1] + (o[2] - a[2]) * A[2] < -1e-6;
      if (!e.convex) continue;
      e.free = true;
      const V3 mid = {(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2};
      if (want_.grounded && mid[1] < 0.012 && std::min(A[1], B[1]) < -0.7) {
        e.free = false;
        continue;
      }
      // does another part carry the face on, or lie against it? then this is a joint in a surface, not an edge
      for (int way = 0; way < 2 && e.free; ++way) {
        const V3 &F = way ? B : A, &G = way ? A : B;
        const double s = 0.007, up = 0.0045;
        if (rays_.blocked({mid[0] + G[0] * s + F[0] * up, mid[1] + G[1] * s + F[1] * up, mid[2] + G[2] * s + F[2] * up}, {-F[0], -F[1], -F[2]}, up * 2)) {
          e.free = false;
          g.carried = true;
        }
      }
    }
  }
  const Edge& edge(const Body& g, int a, int b) { return g.edges[static_cast<std::size_t>(*find_.find(key_of(a, b)))]; }

  // ---- cuts every edge that is too long in two, over and over, never leaving a gap
  /// `step` for the sharp edges alone (`only_sharp_`), or for all.
  void split(Body& g, double step, bool sharp_only, int rounds, double room) {
    std::vector<int> middle;
    double slack = 1;
    int tries = 0;
    for (int round = 0; round < rounds; ++round) {
      const std::size_t n = g.T.size();
      const auto far = [&](int a, int b) { const V3 &p = g.P[static_cast<std::size_t>(a)], &q = g.P[static_cast<std::size_t>(b)]; return length({p[0] - q[0], p[1] - q[1], p[2] - q[2]}); };
      find_.clear(n * 2);
      middle.clear();
      keys_.clear();
      double added = 0;
      for (std::size_t t = 0; t < n; ++t)
        for (std::size_t k = 0; k < 3; ++k) {
          const int a = g.T[t][k], b = g.T[t][(k + 1) % 3];
          const std::uint64_t key = key_of(a, b);
          int& at = find_.at(key, -1);
          if (at < 0) {
            at = static_cast<int>(middle.size());
            const bool counts = !sharp_only || sharp_.find(key);
            middle.push_back(counts && far(a, b) > step * slack ? -2 : -1);
            keys_.push_back({std::min(a, b), std::max(a, b)});
          }
          if (middle[static_cast<std::size_t>(at)] == -2) ++added;
        }
      if (added == 0) return;
      if (static_cast<double>(n) + added > room) {  // what fits: the longest ones alone
        if (tries++ > 7) return;
        slack *= 1.3;
        --round;
        continue;
      }
      std::vector<char> in_strip;
      if (!g.on_edge.empty()) {
        in_strip.assign(middle.size(), 0);
        for (std::size_t t = 0; t < n; ++t)
          if (g.strip[t])
            for (std::size_t k = 0; k < 3; ++k) in_strip[static_cast<std::size_t>(*find_.find(key_of(g.T[t][k], g.T[t][(k + 1) % 3])))] = 1;
      }
      for (std::size_t q = 0; q < middle.size(); ++q) {
        if (middle[q] != -2) continue;
        const auto [a, b] = keys_[q];
        const int at = static_cast<int>(g.P.size());
        const V3 p = g.P[static_cast<std::size_t>(a)], r = g.P[static_cast<std::size_t>(b)];
        g.P.push_back({(p[0] + r[0]) / 2, (p[1] + r[1]) / 2, (p[2] + r[2]) / 2});
        middle[q] = at;
        if (sharp_only) {
          sharp_.at(key_of(a, at), 1);
          sharp_.at(key_of(at, b), 1);
        }
        if (!in_strip.empty()) {
          g.on_edge.push_back(in_strip[q]);
          g.broken.push_back(in_strip[q] ? (g.broken[static_cast<std::size_t>(a)] + g.broken[static_cast<std::size_t>(b)]) / 2 : 0);
          g.has_stood.push_back(0);
          g.stood.push_back({});
        }
      }
      for (std::size_t t = 0; t < n; ++t) {
        const std::array<int, 3> v = g.T[t];
        const std::array<Corner, 3> c = g.C[t];
        int m[3], many = 0;
        for (std::size_t k = 0; k < 3; ++k) {
          m[k] = middle[static_cast<std::size_t>(*find_.find(key_of(v[k], v[(k + 1) % 3])))];
          if (m[k] >= 0) ++many;
        }
        if (!many) continue;
        const auto put = [&](bool here, std::array<int, 3> ids, const std::array<Corner, 3>& cs) {
          if (here) {
            g.T[t] = ids;
            g.C[t] = cs;
          } else {
            g.T.push_back(ids);
            g.C.push_back(cs);
            g.own.push_back(g.own[t]);
            g.strip.push_back(g.strip[t]);
          }
        };
        if (many == 3) {
          const Corner h0 = between(c[0], c[1]), h1 = between(c[1], c[2]), h2 = between(c[2], c[0]);
          put(true, {m[0], m[1], m[2]}, {h0, h1, h2});
          put(false, {v[0], m[0], m[2]}, {c[0], h0, h2});
          put(false, {m[0], v[1], m[1]}, {h0, c[1], h1});
          put(false, {m[2], m[1], v[2]}, {h2, h1, c[2]});
        } else if (many == 1) {
          const std::size_t k = m[0] >= 0 ? 0 : m[1] >= 0 ? 1 : 2, i = (k + 1) % 3, j = (k + 2) % 3;
          const Corner h = between(c[k], c[i]);
          put(true, {v[k], m[k], v[j]}, {c[k], h, c[j]});
          put(false, {m[k], v[i], v[j]}, {h, c[i], c[j]});
        } else {
          const std::size_t k = m[0] < 0 ? 0 : m[1] < 0 ? 1 : 2, i = (k + 1) % 3, j = (k + 2) % 3;  // v[k] v[i] is the whole edge
          const Corner h1 = between(c[i], c[j]), h2 = between(c[j], c[k]);
          put(true, {m[i], v[j], m[j]}, {h1, c[j], h2});
          if (far(v[k], m[i]) < far(v[i], m[j])) {
            put(false, {v[k], v[i], m[i]}, {c[k], c[i], h1});
            put(false, {v[k], m[i], m[j]}, {c[k], h1, h2});
          } else {
            put(false, {v[k], v[i], m[j]}, {c[k], c[i], h2});
            put(false, {v[i], m[i], m[j]}, {c[i], h1, h2});
          }
        }
      }
    }
  }

  /// Needles make light and dirt run in streaks: inside a plane face the longer diagonal gives way to the shorter one (Delaunay), as long as that mends anything.
  void relax(Body& g, int passes) {
    struct Pair { int t, k, u, j, many; };
    std::vector<Pair> pairs;
    std::vector<char> done;
    const auto near = [](const Corner& x, const Corner& y) { return std::fabs(x.n[0] - y.n[0]) + std::fabs(x.n[1] - y.n[1]) + std::fabs(x.n[2] - y.n[2]) + std::fabs(x.u - y.u) + std::fabs(x.v - y.v) < 2e-3; };
    for (int pass = 0; pass < passes; ++pass) {
      const std::size_t n = g.T.size();
      find_.clear(n * 2);
      pairs.clear();
      for (std::size_t t = 0; t < n; ++t)
        for (std::size_t k = 0; k < 3; ++k) {
          int& at = find_.at(key_of(g.T[t][k], g.T[t][(k + 1) % 3]), -1);
          if (at < 0) {
            at = static_cast<int>(pairs.size());
            pairs.push_back({static_cast<int>(t), static_cast<int>(k), -1, 0, 1});
          } else {
            Pair& p = pairs[static_cast<std::size_t>(at)];
            p.u = static_cast<int>(t);
            p.j = static_cast<int>(k);
            ++p.many;
          }
        }
      done.assign(n, 0);
      bool turned = false;
      for (const Pair& p : pairs) {
        if (p.many != 2) continue;
        const std::size_t t = static_cast<std::size_t>(p.t), u = static_cast<std::size_t>(p.u), k = static_cast<std::size_t>(p.k), j = static_cast<std::size_t>(p.j);
        if (done[t] || done[u] || g.own[t] != g.own[u] || g.strip[t] != g.strip[u]) continue;
        const int a = g.T[t][k], b = g.T[t][(k + 1) % 3], c = g.T[t][(k + 2) % 3], d = g.T[u][(j + 2) % 3];
        if (c == d || g.T[u][j] != b) continue;
        const auto v = [&](int x, int y) { const V3 &q = g.P[static_cast<std::size_t>(x)], &r = g.P[static_cast<std::size_t>(y)]; return V3{r[0] - q[0], r[1] - q[1], r[2] - q[2]}; };
        const auto turn = [&](int x, int y, int z) { const V3 q = v(x, y), r = v(x, z); const double l = length(q) * length(r); return std::acos(std::clamp(dot(q, r) / (l > 0 ? l : 1), -1.0, 1.0)); };
        if (turn(c, a, b) + turn(d, a, b) < 3.14159265358979323846 + 1e-3) continue;
        V3 A{}, B{};
        normal_of(g, t, A);
        normal_of(g, u, B);
        if (dot(A, B) < 0.9995 || !near(g.C[t][k], g.C[u][(j + 1) % 3]) || !near(g.C[t][(k + 1) % 3], g.C[u][j])) continue;
        const auto fits = [&](int x, int y, int z) { const V3 q = v(x, y), r = v(x, z); return (q[1] * r[2] - q[2] * r[1]) * A[0] + (q[2] * r[0] - q[0] * r[2]) * A[1] + (q[0] * r[1] - q[1] * r[0]) * A[2] > 1e-9; };
        if (!fits(a, d, c) || !fits(d, b, c) || find_.find(key_of(c, d))) continue;  // the quad must bulge at both ends
        const Corner ca = g.C[t][k], cb = g.C[t][(k + 1) % 3], cc = g.C[t][(k + 2) % 3], cd = g.C[u][(j + 2) % 3];
        g.T[t] = {a, d, c};
        g.C[t] = {ca, cd, cc};
        g.T[u] = {d, b, c};
        g.C[u] = {cd, cb, cc};
        done[t] = done[u] = 1;
        turned = true;
      }
      if (!turned) return;
    }
  }

  // ---- takes every free edge off
  struct Sector { int from, to, from_t, to_t, at, first; bool moved; V3 d; };  // edges by their number, triangles, the point it goes to, its first corner
  struct How { double wide, chip, slow; bool old; };
  static double width_at(const How& h, const V3& p) {
    if (!h.old) return h.wide;
    const double x = p[0], y = p[1], z = p[2], where = noise(x * h.slow * 0.6 + 8.3, y * h.slow * 0.6, z * h.slow * 0.6 + 3.9);
    const double a = noise(x * 1.9 + 3.1, y * 1.9, z * 1.9), b = noise(x * 5.7, y * 5.7 + 7.7, z * 5.7), c = noise(x * 17 + 5.5, y * 17, z * 17);
    const double k = std::max(0.0, where * 0.95 + a * 0.42 + b * 0.38 + c * 0.16 - 0.10);
    return h.wide * (1 + 0.35 * c) + h.chip * std::min(1.15, 1.5 * k * k + 0.45 * k);
  }
  static double fold_at(const V3& p) { return 0.42 - 0.5 * std::max(0.0, noise(p[0] * 9 + 2.2, p[1] * 9, p[2] * 9)) - 0.18 * noise(p[0] * 23, p[1] * 23 + 1.3, p[2] * 23); }

  void round_off(Body& g, const How& how) {
    const std::size_t n = g.T.size(), points = g.P.size();
    normals_.resize(n);
    for (std::size_t t = 0; t < n; ++t) normal_of(g, t, normals_[t]);
    // the corners round each point of a free edge
    std::vector<int> about(points, -1);
    std::vector<int> order;
    for (const Edge& e : g.edges)
      if (e.free)
        for (const int v : {e.a, e.b})
          if (about[static_cast<std::size_t>(v)] < 0) {
            about[static_cast<std::size_t>(v)] = static_cast<int>(order.size());
            order.push_back(v);
          }
    if (order.empty()) return;
    std::vector<std::vector<int>> round(order.size());
    for (std::size_t t = 0; t < n; ++t)
      for (std::size_t k = 0; k < 3; ++k) {
        const int at = about[static_cast<std::size_t>(g.T[t][k])];
        if (at >= 0) round[static_cast<std::size_t>(at)].push_back(static_cast<int>(t * 3 + k));
      }
    std::vector<int> sharp(points, 0);
    for (const Edge& e : g.edges)
      if (e.sharp) {
        ++sharp[static_cast<std::size_t>(e.a)];
        ++sharp[static_cast<std::size_t>(e.b)];
      }
    std::vector<V3> places = g.P;
    std::vector<double> broken(points, 0);
    g.broken.assign(points, 0);
    g.on_edge.assign(points, 0);
    g.has_stood.assign(points, 0);
    g.stood.assign(points, V3{});
    const std::vector<std::array<int, 3>> T0 = g.T;
    const std::vector<std::array<Corner, 3>> C0 = g.C;
    std::vector<std::vector<Sector>> rings(order.size());
    std::vector<const Sector*> sector_of;
    std::vector<std::pair<int, std::pair<int, int>>> goes;  // corner, (ring, sector)
    std::vector<int> left, sector;
    const auto number = [&](int a, int b) { return *find_.find(key_of(a, b)); };
    for (std::size_t o = 0; o < order.size(); ++o) {
      const int v = order[o];
      const V3 at = g.P[static_cast<std::size_t>(v)];
      const auto next = [&](int c) { return number(v, T0[static_cast<std::size_t>(c / 3)][static_cast<std::size_t>(c % 3 + 2) % 3]); };
      const auto before = [&](int c) { return number(v, T0[static_cast<std::size_t>(c / 3)][static_cast<std::size_t>(c % 3 + 1) % 3]); };
      const auto far = [&](const Edge& e) { const V3 &p = g.P[static_cast<std::size_t>(e.a)], &q = g.P[static_cast<std::size_t>(e.b)]; return length({p[0] - q[0], p[1] - q[1], p[2] - q[2]}); };
      const auto across = [&](const Edge& e, int t) {
        const int u = e.t == t ? e.u : e.t;
        if (u < 0 || e.many != 2) return -1;
        for (int k = 0; k < 3; ++k)
          if (T0[static_cast<std::size_t>(u)][static_cast<std::size_t>(k)] == v) return u * 3 + k;
        return -1;
      };
      left = round[o];
      double least = kFar;
      for (const int c : left)
        for (const int q : {next(c), before(c)}) {
          const Edge& e = g.edges[static_cast<std::size_t>(q)];
          if (e.sharp || e.border) least = std::min(least, far(e));
        }
      double w = std::min(width_at(how, at), g.least < kFar ? g.least * 0.42 : kFar);
      broken[static_cast<std::size_t>(v)] = g.wide > 0 ? std::clamp(w / g.wide - 1.5, 0.0, 1.0) : 0;
      std::vector<Sector>& ring = rings[o];
      const auto drop = [&](int c) { left.erase(std::remove(left.begin(), left.end(), c), left.end()); };
      std::vector<std::vector<int>> members;
      while (!left.empty()) {
        const int first = left[0];
        int start = first;
        for (int guard = 0;;) {
          const Edge& e = g.edges[static_cast<std::size_t>(before(start))];
          if (e.sharp || e.many != 2) break;
          const int c = across(e, start / 3);
          if (c < 0 || c == first || guard++ > 64) break;
          start = c;
        }
        sector.clear();
        for (int c = start;;) {
          sector.push_back(c);
          drop(c);
          const Edge& e = g.edges[static_cast<std::size_t>(next(c))];
          if (e.sharp || e.many != 2) break;
          const int d = across(e, c / 3);
          if (d < 0 || d == start || std::find(sector.begin(), sector.end(), d) != sector.end()) break;
          c = d;
        }
        drop(first);
        ring.push_back({before(start), next(sector.back()), start / 3, sector.back() / 3, v, start, false, {}});
        members.push_back(sector);
      }
      double steep = 1;  // a shallow edge must go back further to lose as much of its depth
      for (const Sector& s : ring) {
        const Edge& e = g.edges[static_cast<std::size_t>(s.from)];
        if (e.free) steep = std::min(steep, std::sqrt(std::max(0.02, (1 - dot(normals_[static_cast<std::size_t>(e.t)], normals_[static_cast<std::size_t>(e.u)])) / 2)) / 0.707);
      }
      if (g.wide > 0 && w > g.wide * 1.6) w = std::min(w / std::max(0.36, steep), std::max(w, least * 0.6));
      struct In { V3 d, m; double l; bool free, still; };
      const auto inward = [&](int q, int t) {
        const Edge& e = g.edges[static_cast<std::size_t>(q)];
        const int other = e.a == v ? e.b : e.a;
        const V3 &p = g.P[static_cast<std::size_t>(other)], &N = normals_[static_cast<std::size_t>(t)];
        V3 d = {p[0] - at[0], p[1] - at[1], p[2] - at[2]};
        double l = length(d);
        if (l == 0) l = 1;
        for (double& x : d) x /= l;
        V3 m = {N[1] * d[2] - N[2] * d[1], N[2] * d[0] - N[0] * d[2], N[0] * d[1] - N[1] * d[0]};
        const auto& tt = T0[static_cast<std::size_t>(t)];
        const V3& r = g.P[static_cast<std::size_t>(tt[0] + tt[1] + tt[2] - v - other)];
        if (dot(m, {r[0] - at[0], r[1] - at[1], r[2] - at[2]}) < 0)
          for (double& x : m) x = -x;
        return In{d, m, l, e.free, !e.sharp && e.many == 2};
      };
      for (std::size_t q = 0; q < ring.size(); ++q) {
        Sector& s = ring[q];
        const In a = inward(s.from, s.from_t), b = inward(s.to, s.to_t);
        V3 d{};
        if (s.from == s.to || (a.still && b.still)) {
        } else if (a.free && b.free) {
          const double k = dot(a.m, b.m), f = k > 0.985 ? w / 2 : w / std::max(0.35, 1 + k);
          for (std::size_t i = 0; i < 3; ++i) d[i] = (a.m[i] + b.m[i]) * f;
        } else if (a.free || b.free) {
          const In &f = a.free ? a : b, &h = a.free ? b : a;
          if (h.still)
            for (std::size_t i = 0; i < 3; ++i) d[i] = f.m[i] * w;
          else
            for (std::size_t i = 0; i < 3; ++i) d[i] = h.d[i] * std::min(w, h.l * 0.45);
        }
        if (length(d) >= 1e-6) {
          s.moved = true;
          s.d = d;
          s.at = static_cast<int>(places.size());
          places.push_back({at[0] + d[0], at[1] + d[1], at[2] + d[2]});
          g.broken.push_back(broken[static_cast<std::size_t>(v)]);
          g.on_edge.push_back(0);
          g.has_stood.push_back(0);
          g.stood.push_back({});
        } else {
          g.broken[static_cast<std::size_t>(v)] = broken[static_cast<std::size_t>(v)];
        }
        // texture follows the corner where it went
        if (!s.moved) continue;
        for (const int c : members[q]) {
          const std::size_t t = static_cast<std::size_t>(c / 3), k = static_cast<std::size_t>(c % 3);
          const V3 &p0 = g.P[static_cast<std::size_t>(T0[t][0])], &p1 = g.P[static_cast<std::size_t>(T0[t][1])], &p2 = g.P[static_cast<std::size_t>(T0[t][2])];
          const V3 e1 = {p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]}, e2 = {p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]};
          const double aa = dot(e1, e1), ab = dot(e1, e2), bb = dot(e2, e2), under = aa * bb - ab * ab, det = under != 0 ? under : 1, x = dot(d, e1), y = dot(d, e2), r = (x * bb - y * ab) / det, f = (y * aa - x * ab) / det;
          g.T[t][k] = s.at;
          g.C[t][k].u += r * (C0[t][1].u - C0[t][0].u) + f * (C0[t][2].u - C0[t][0].u);
          g.C[t][k].v += r * (C0[t][1].v - C0[t][0].v) + f * (C0[t][2].v - C0[t][0].v);
        }
      }
    }
    std::vector<int> mids(points, -1);
    const auto corner_at = [&](int t, int v) {
      for (int k = 0; k < 3; ++k)
        if (T0[static_cast<std::size_t>(t)][static_cast<std::size_t>(k)] == v) return t * 3 + k;
      return -1;
    };
    const auto C_ = [&](const std::vector<std::array<Corner, 3>>& from, int c) -> const Corner& { return from[static_cast<std::size_t>(c / 3)][static_cast<std::size_t>(c % 3)]; };
    const auto T_ = [&](int c) { return g.T[static_cast<std::size_t>(c / 3)][static_cast<std::size_t>(c % 3)]; };
    const auto tri = [&](int a, int b, int c, const Corner& x, const Corner& y, const Corner& z, int own) {
      if (a == b || b == c || a == c) return;
      g.T.push_back({a, b, c});
      g.C.push_back({x, y, z});
      g.own.push_back(own);
      g.strip.push_back(1);
    };
    const auto far = [&](int a, int b) { const V3 &p = places[static_cast<std::size_t>(a)], &q = places[static_cast<std::size_t>(b)]; return length({p[0] - q[0], p[1] - q[1], p[2] - q[2]}); };
    // the strip along each edge; where it is broken a row of points in its middle lies deeper
    for (const Edge& e : g.edges) {
      if (!e.free) continue;
      const int a1 = corner_at(e.t, e.a), a2 = corner_at(e.t, e.b), b1 = corner_at(e.u, e.a), b2 = corner_at(e.u, e.b);
      if (std::min({a1, a2, b1, b2}) < 0) continue;
      const int p = T_(a1), q = T_(a2), r = T_(b1), s = T_(b2);
      const bool from_t = g.own[static_cast<std::size_t>(e.t)] <= g.own[static_cast<std::size_t>(e.u)];
      const int own = g.own[static_cast<std::size_t>(from_t ? e.t : e.u)];
      for (const int v : {p, q, r, s}) g.on_edge[static_cast<std::size_t>(v)] = 1;
      // its picture runs on from the one side all along
      const auto carry = [&](int near, int other, int v) {
        Corner c = C_(g.C, other);
        const Corner &now = C_(g.C, near), &was = C_(C0, near);
        const double wide = far(T_(near), T_(other));
        const V3 &x = places[static_cast<std::size_t>(T_(near))], &y = g.P[static_cast<std::size_t>(v)];
        double gone = length({x[0] - y[0], x[1] - y[1], x[2] - y[2]});
        if (gone == 0) gone = 1;
        c.u = now.u + (was.u - now.u) * wide / gone;
        c.v = now.v + (was.v - now.v) * wide / gone;
        return c;
      };
      const Corner c1 = from_t ? C_(g.C, a1) : carry(b1, a1, e.a), c2 = from_t ? C_(g.C, a2) : carry(b2, a2, e.b), d1 = from_t ? carry(a1, b1, e.a) : C_(g.C, b1), d2 = from_t ? carry(a2, b2, e.b) : C_(g.C, b2);
      const auto mid = [&](int v, int x, int y) {
        int& k = mids[static_cast<std::size_t>(v)];
        if (k >= 0) return k;
        const V3 at = g.P[static_cast<std::size_t>(v)], a = places[static_cast<std::size_t>(x)], b = places[static_cast<std::size_t>(y)];
        const double f = fold_at(at);
        V3 m{};
        for (std::size_t i = 0; i < 3; ++i) {
          const double half = (a[i] + b[i]) / 2;
          m[i] = half + (at[i] - half) * f;
        }
        k = static_cast<int>(places.size());
        places.push_back(m);
        g.broken.push_back(broken[static_cast<std::size_t>(v)]);
        g.on_edge.push_back(1);
        g.has_stood.push_back(1);
        g.stood.push_back(at);
        return k;
      };
      const int m1 = !how.old || sharp[static_cast<std::size_t>(e.a)] > 2 ? -1 : mid(e.a, p, r), m2 = !how.old || sharp[static_cast<std::size_t>(e.b)] > 2 ? -1 : mid(e.b, q, s);
      const Corner h1 = between(c1, d1), h2 = between(c2, d2);
      if (m1 >= 0 && m2 >= 0) {
        tri(q, p, m1, c2, c1, h1, own);
        tri(q, m1, m2, c2, h1, h2, own);
        tri(m2, m1, r, h2, h1, d1, own);
        tri(m2, r, s, h2, d1, d2, own);
      } else if (m1 >= 0) {
        tri(q, p, m1, c2, c1, h1, own);
        tri(q, m1, s, c2, h1, d2, own);
        tri(m1, r, s, h1, d1, d2, own);
      } else if (m2 >= 0) {
        tri(q, p, m2, c2, c1, h2, own);
        tri(p, r, m2, c1, d1, h2, own);
        tri(m2, r, s, h2, d1, d2, own);
      } else {
        tri(q, p, r, c2, c1, d1, own);
        tri(q, r, s, c2, d1, d2, own);
      }
    }
    // the corner that is left open where three and more meet
    for (const std::vector<Sector>& ring : rings) {
      if (ring.size() < 3) continue;
      std::vector<const Sector*> in{&ring[0]}, rest;
      for (std::size_t k = 1; k < ring.size(); ++k) rest.push_back(&ring[k]);
      while (!rest.empty()) {
        const auto found = std::find_if(rest.begin(), rest.end(), [&](const Sector* s) { return s->from == in.back()->to; });
        if (found == rest.end()) break;
        in.push_back(*found);
        rest.erase(found);
      }
      if (in.size() < 3) continue;
      for (const Sector* s : in) g.on_edge[static_cast<std::size_t>(s->at)] = 1;
      for (std::size_t k = 1; k + 1 < in.size(); ++k) tri(in[0]->at, in[k]->at, in[k + 1]->at, C_(g.C, in[0]->first), C_(g.C, in[k]->first), C_(g.C, in[k + 1]->first), g.own[static_cast<std::size_t>(in[0]->first / 3)]);
    }
    g.P.swap(places);
  }

  // ---- first the edges: the greatest parts first, as long as there is room
  double take_edges(double room) {
    for (Job* const jp : by_) {
      Job& j = *jp;
      Body& g = j.body;
      g = Body{};
      gather(j.spans, g);
      if (j.many) {
        knit(g);
        double raw = 0;
        for (const Span& s : j.spans) raw += static_cast<double>((s.to - s.from) / 3);
        if (static_cast<double>(g.T.size()) - raw > std::max(0.0, room)) gather(j.spans, g);  // there is no room for that
      }
      creases(g);
      if (j.many) g.carried = true;
      g.worked = true;
      double was = 0;
      for (const Span& s : j.spans) was += static_cast<double>((s.to - s.from) / 3);
      const double before = static_cast<double>(g.T.size());
      room -= before - was;
      const bool old = j.wear.chip > 0;
      const auto far = [&](const Edge& e) { const V3 &p = g.P[static_cast<std::size_t>(e.a)], &q = g.P[static_cast<std::size_t>(e.b)]; return length({p[0] - q[0], p[1] - q[1], p[2] - q[2]}); };
      double free = 0, run = 0;
      for (const Edge& e : g.edges)
        if (e.free) {
          ++free;
          run += far(e);
        }
      g.wide = j.wear.round;
      if (free == 0 || g.wide <= 0 || want_.level == 2 || (want_.level == 1 && !(old && j.size > 4)) || room < free * (old ? 6 : 4)) continue;
      const Shape_ whole = g;
      double coarse = 1;
      for (int go = 0; go < 3; ++go, coarse *= 2.2) {
        double thin = kFar;  // thin things keep their body: never more than two fifths of the thinnest side
        for (const Edge& e : g.edges)
          if (e.sharp || e.border) thin = std::min(thin, far(e));
        g.least = thin;
        if (old) {
          const double step = coarse * std::max({want_.level ? 0.45 : 0.10, std::min(0.5, j.size / 40), run * 8 / (room * 0.5)});
          sharp_.clear(g.edges.size());
          for (const Edge& e : g.edges)
            if (e.free) sharp_.at(key_of(e.a, e.b), 1);
          split(g, step, true, 8, before + room * 0.3);
          creases(g);
          g.least = thin;
        }
        const double across = std::min({j.hi[0] - j.lo[0], j.hi[1] - j.lo[1], j.hi[2] - j.lo[2]}), slight = std::clamp(across / 0.8, 0.25, 1.0);  // a thin body loses little pieces
        const double great = std::clamp(std::min(j.size / 4.5, across / 1.5), 1.0, 3.2);  // what breaks off a great body is greater: here a third of its edges is gone, there they stand
        round_off(g, {g.wide, j.wear.chip * great * slight, 1.1 / great, old});
        if (static_cast<double>(g.T.size()) - before <= room) break;
        static_cast<Shape_&>(g) = whole;  // too much: coarser, and at last as it was
        g.on_edge.clear();
        g.broken.clear();
        g.has_stood.clear();
        g.stood.clear();
        creases(g);
        if (!old) break;
      }
      room -= static_cast<double>(g.T.size()) - before;
    }
    return room;
  }

  // ---- then broad old faces, with what room there is: so fine that it just fills it
  void cut_faces(double room) {
    if (want_.level > 1) return;
    double area = 0;
    V3 n{};
    for (Job* const j : by_) {
      if (!(j->wear.uneven > 0 || j->wear.masks)) continue;
      for (std::size_t t = 0; t < j->body.T.size(); ++t) j->body.area += normal_of(j->body, t, n);
      area += j->body.area;
    }
    if (area <= 0 || room <= 60) return;
    const double cell = std::min(1.4, std::max(want_.level ? 0.5 : 0.09, std::sqrt(4.6 * area / room)));
    for (Job* const j : by_) {
      if (!(j->wear.uneven > 0 || j->wear.masks)) continue;
      const double now = static_cast<double>(j->body.T.size()), share = std::max(0.0, room) * std::max(j->body.area / area, 0.02) * 1.25;
      const double own = std::min(1.4, std::max(cell, std::min(want_.level ? 0.9 : 0.35, j->size / 24)));  // no finer than the eye asks of so great a body: the game shows thousands at once
      const int rounds = std::min(6, static_cast<int>(std::ceil(std::log2(std::max(1.0, j->size / own)))) + 1);
      relax(j->body, 5);
      split(j->body, own, false, rounds, now + std::min(share, room));
      relax(j->body, 3);
      room -= static_cast<double>(j->body.T.size()) - now;
    }
  }

  // ---- and everything into its bucket
  /// The room all leaves of the object fill together.
  void find_crown() {
    V3 low = {1e9, 1e9, 1e9}, high = {-1e9, -1e9, -1e9};
    for (const Job& j : jobs_) {
      if (!j.as_is) continue;
      for (const Span& s : j.spans) {
        if (!wears_[s.bucket].crown) continue;
        const Bucket& a = from_[s.bucket];
        for (std::size_t i = s.from; i < s.to; ++i)
          for (std::size_t k = 0; k < 3; ++k) {
            const double v = a.position.data()[a.index[i] * std::size_t{3} + k];
            low[k] = std::min(low[k], v);
            high[k] = std::max(high[k], v);
          }
      }
    }
    if (high[0] < low[0]) return;
    for (std::size_t k = 0; k < 3; ++k) {
      middle_[k] = (low[k] + high[k]) / 2;
      half_[k] = std::max(0.02, (high[k] - low[k]) / 2);
    }
  }
  void set_down() {
    find_crown();
    const Job* lead = nullptr;
    for (const Job* const j : by_)
      if (j->wear.uneven > 0 && (j->many || j->size > 2)) {
        lead = j;
        break;
      }
    for (Job& j : jobs_) {
      if (j.as_is) {
        copy(j);
        continue;
      }
      Body& g = j.body;
      const double mine = g.carried ? 0.5 : chance(j.spans[0].part * 7 + 1, j.spans[0].copy + 3, static_cast<std::int32_t>(want_.seed));
      const bool leans = j.wear.uneven > 0 && want_.level < 2;
      still_ = g.P;
      if (leans) {
        for (V3& p : g.P) {
          if (want_.grounded && p[1] < 0.004) continue;
          const V3 to = bend(j.wear.uneven, p[0], p[1], p[2]);
          for (std::size_t k = 0; k < 3; ++k) p[k] += to[k];
        }
        lean(g, j.wear.uneven);
      } else if (j.wear.uneven <= 0 && lead && j.size < 4 && want_.level < 2) {  // light things that hang on an old wall move with it
        V3 c{};
        for (const V3& p : g.P)
          for (std::size_t k = 0; k < 3; ++k) c[k] += p[k] / static_cast<double>(g.P.size());
        const V3 to = bend(lead->wear.uneven, c[0], c[1], c[2]);
        for (V3& p : g.P)
          for (std::size_t k = 0; k < 3; ++k) p[k] += to[k];
        still_ = g.P;
      }
      if (j.wear.chip > 0 && !g.broken.empty()) break_up(g);
      lay_down(j, mine);
    }
  }
  /// Where the surface was moved, the way it looks leans with it: a sum over the place alone, so that the next piece of the same wall leans alike.
  void lean(Body& g, double uneven) {
    struct Known { V3 n, to; int next; };
    std::vector<Known> known;
    std::vector<int> first(g.P.size(), -1);
    const double h = 0.03;
    for (std::size_t t = 0; t < g.T.size(); ++t)
      for (std::size_t k = 0; k < 3; ++k) {
        Corner& c = g.C[t][k];
        const V3 n = {c.n[0], c.n[1], c.n[2]};
        int& head = first[static_cast<std::size_t>(g.T[t][k])];
        int at = head;
        while (at >= 0 && std::fabs(known[static_cast<std::size_t>(at)].n[0] - n[0]) + std::fabs(known[static_cast<std::size_t>(at)].n[1] - n[1]) + std::fabs(known[static_cast<std::size_t>(at)].n[2] - n[2]) > 0.01) at = known[static_cast<std::size_t>(at)].next;
        if (at < 0) {
          const V3 p = still_[static_cast<std::size_t>(g.T[t][k])];
          V3 slope{};
          for (std::size_t i = 0; i < 3; ++i) {
            V3 a = p, b = p;
            a[i] += h;
            b[i] -= h;
            slope[i] = (dot(bend(uneven, a[0], a[1], a[2]), n) - dot(bend(uneven, b[0], b[1], b[2]), n)) / (2 * h);
          }
          const double f = dot(slope, n);
          V3 to = {n[0] - slope[0] + f * n[0], n[1] - slope[1] + f * n[1], n[2] - slope[2] + f * n[2]};
          double l = length(to);
          if (l == 0) l = 1;
          for (double& x : to) x /= l;
          at = static_cast<int>(known.size());
          known.push_back({n, to, head});
          head = at;
        }
        for (std::size_t i = 0; i < 3; ++i) c.n[i] = known[static_cast<std::size_t>(at)].to[i];
      }
  }
  /// A break is as it lies: its faces look their own way; a rounded edge looks the way of both its neighbours.
  void break_up(Body& g) {
    std::vector<V3> sum(g.P.size(), V3{});
    V3 n{};
    for (std::size_t t = 0; t < g.T.size(); ++t) {
      if (!g.strip[t]) continue;
      const double area = normal_of(g, t, n);
      for (const int v : g.T[t])
        for (std::size_t i = 0; i < 3; ++i) sum[static_cast<std::size_t>(v)][i] += n[i] * area;
    }
    for (std::size_t t = 0; t < g.T.size(); ++t) {
      if (!g.strip[t]) continue;
      for (std::size_t k = 0; k < 3; ++k) {
        const std::size_t v = static_cast<std::size_t>(g.T[t][k]);
        const double b = g.broken[v];
        if (b <= 0) continue;
        double l = length(sum[v]);
        if (l == 0) l = 1;
        V3 m{};
        for (std::size_t i = 0; i < 3; ++i) m[i] = g.C[t][k].n[i] * (1 - b) + sum[v][i] / l * b;
        l = length(m);
        if (l == 0) l = 1;
        for (std::size_t i = 0; i < 3; ++i) g.C[t][k].n[i] = m[i] / l;
      }
    }
  }
  void lay_down(const Job& j, double mine) {
    const Body& g = j.body;
    struct Light { int x, y, z, next; double open, sky; };
    struct Put { std::uint32_t bucket; bool strip; Corner c; std::uint32_t at; int next; };
    std::vector<Light> lights;
    std::vector<Put> puts;
    std::vector<int> lit(g.P.size(), -1), laid(g.P.size(), -1);
    const auto rounded = [](double x) { return static_cast<int>(std::floor(x * 2 + 0.5)); };
    for (std::size_t t = 0; t < g.T.size(); ++t) {
      const std::uint32_t bucket = j.spans[static_cast<std::size_t>(g.own[t])].bucket;
      Bucket& b = made[bucket];
      const bool strip = g.strip[t] != 0;
      for (std::size_t k = 0; k < 3; ++k) {
        const std::size_t v = static_cast<std::size_t>(g.T[t][k]);
        const Corner& c = g.C[t][k];
        int at = laid[v];
        while (at >= 0) {
          const Put& p = puts[static_cast<std::size_t>(at)];
          if (p.bucket == bucket && p.strip == strip && std::fabs(p.c.n[0] - c.n[0]) + std::fabs(p.c.n[1] - c.n[1]) + std::fabs(p.c.n[2] - c.n[2]) < 1.5e-3 && std::fabs(p.c.u - c.u) + std::fabs(p.c.v - c.v) < 1.5e-4) break;
          at = p.next;
        }
        if (at < 0) {
          int light = lit[v];
          const int x = rounded(c.n[0]), y = rounded(c.n[1]), z = rounded(c.n[2]);
          while (light >= 0 && !(lights[static_cast<std::size_t>(light)].x == x && lights[static_cast<std::size_t>(light)].y == y && lights[static_cast<std::size_t>(light)].z == z)) light = lights[static_cast<std::size_t>(light)].next;
          if (light < 0) {
            Light l{x, y, z, lit[v], 1, 1};
            if (j.wear.masks) look(g.has_stood.empty() || !g.has_stood[v] ? still_[v] : g.stood[v], {c.n[0], c.n[1], c.n[2]}, l.open, l.sky);
            light = static_cast<int>(lights.size());
            lights.push_back(l);
            lit[v] = light;
          }
          const Light& l = lights[static_cast<std::size_t>(light)];
          const std::uint32_t place = static_cast<std::uint32_t>(b.position.size() / 3);
          float* const p = b.position.room(3);
          float* const n = b.normal.room(3);
          for (std::size_t i = 0; i < 3; ++i) {
            p[i] = static_cast<float>(g.P[v][i]);
            n[i] = static_cast<float>(c.n[i]);
          }
          b.position.grew(3);
          b.normal.grew(3);
          float* const u = b.uv.room(2);
          u[0] = static_cast<float>(c.u);
          u[1] = static_cast<float>(c.v);
          b.uv.grew(2);
          std::uint8_t* const m = b.colour.room(4);
          m[0] = static_cast<std::uint8_t>(l.open * 255);
          m[1] = strip && !g.on_edge.empty() && g.on_edge[v] ? static_cast<std::uint8_t>(255 * (0.35 + 0.65 * g.broken[v])) : 0;  // a break is bare, a rounded edge only rubbed
          m[2] = static_cast<std::uint8_t>(l.sky * 255);
          m[3] = static_cast<std::uint8_t>(mine * 255);
          b.colour.grew(4);
          at = static_cast<int>(puts.size());
          puts.push_back({bucket, strip, c, place, laid[v]});
          laid[v] = at;
        }
        std::uint32_t* const i = b.index.room(1);
        *i = puts[static_cast<std::size_t>(at)].at;
        b.index.grew(1);
      }
    }
  }
  /// How open a point is, and how much sky stands over it.
  void look(const V3& p, const V3& n, double& open, double& over) const {
    const V3 at = {p[0] + n[0] * 0.02, p[1] + n[1] * 0.02, p[2] + n[2] * 0.02};
    V3 a = std::fabs(n[1]) < 0.9 ? V3{-n[2], 0, n[0]} : V3{0, n[2], -n[1]};
    double l = length(a);
    if (l == 0) l = 1;
    for (double& x : a) x /= l;
    const V3 b = {n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]};
    int free = 0;
    for (const auto& [r, q, h, far] : spread()) {
      const V3 d = {a[0] * r + b[0] * q + n[0] * h, a[1] * r + b[1] * q + n[1] * h, a[2] * r + b[2] * q + n[2] * h};
      if ((want_.grounded && d[1] < 0 && at[1] + d[1] * far < 0) || rays_.blocked(at, d, far)) continue;
      ++free;
    }
    int seen = 0;
    for (const V3& d : sky())
      if (!rays_.blocked({at[0] + n[0] * 0.03, at[1] + n[1] * 0.03 + 0.01, at[2] + n[2] * 0.03}, {d[0] + n[0] * 0.25, d[1], d[2] + n[2] * 0.25}, 7)) ++seen;
    open = free / 16.0;
    over = seen / 6.0;
  }
  /// Leaves, cushions and pictures as they are; a tuft is lit as the ground it stands on, or every card of it would show its own side of the sun.
  void copy(const Job& j) {
    for (const Span& s : j.spans) {
      const Bucket& a = from_[s.bucket];
      Bucket& b = made[s.bucket];
      const bool soft = wears_[s.bucket].soft, crown = wears_[s.bucket].crown;
      std::uint32_t low = ~0U, high = 0;
      for (std::size_t i = s.from; i < s.to; ++i) {
        low = std::min(low, a.index[i]);
        high = std::max(high, a.index[i]);
      }
      if (s.to == s.from) continue;
      const std::size_t many = high - low + std::size_t{1}, start = b.position.size() / 3;
      std::copy_n(a.position.data() + low * std::size_t{3}, many * 3, b.position.room(many * 3));
      b.position.grew(many * 3);
      float* const n = b.normal.room(many * 3);
      for (std::size_t k = 0; k < many; ++k) {
        const float* const from = a.normal.data() + (low + k) * 3;
        if (crown) {
          const float* const p = a.position.data() + (low + k) * 3;
          const V3 q = {(p[0] - middle_[0]) / half_[0], (p[1] - middle_[1]) / half_[1], (p[2] - middle_[2]) / half_[2]}, out = {q[0] * q[0] * q[0], q[1] * q[1] * q[1], q[2] * q[2] * q[2]};
          const double side = s.bough ? 0.9 : from[0] * out[0] + from[1] * out[1] + from[2] * out[2] < 0 ? -0.3 : 0.3;
          const V3 to = {out[0] + from[0] * side, out[1] + 0.3 + from[1] * side, out[2] + from[2] * side};
          const double l = std::max(1e-9, std::sqrt(to[0] * to[0] + to[1] * to[1] + to[2] * to[2]));
          for (std::size_t c = 0; c < 3; ++c) n[k * 3 + c] = static_cast<float>(to[c] / l);
        } else if (soft) {
          const double x = from[0] * 0.3, z = from[2] * 0.3, l = std::sqrt(x * x + 1 + z * z);
          n[k * 3] = static_cast<float>(x / l);
          n[k * 3 + 1] = static_cast<float>(1 / l);
          n[k * 3 + 2] = static_cast<float>(z / l);
        } else {
          std::copy_n(from, 3, n + k * 3);
        }
      }
      b.normal.grew(many * 3);
      std::copy_n(a.uv.data() + low * std::size_t{2}, many * 2, b.uv.room(many * 2));
      b.uv.grew(many * 2);
      std::uint8_t* const m = b.colour.room(many * 4);
      for (std::size_t k = 0; k < many; ++k) {
        m[k * 4] = m[k * 4 + 2] = 255;
        if (crown) {
          const float* const p = a.position.data() + (low + k) * 3;
          const double y = (p[1] - middle_[1]) / half_[1], far = std::max({std::abs((p[0] - middle_[0]) / half_[0]), y > 0 ? y : -0.35 * y, std::abs((p[2] - middle_[2]) / half_[2])}), t = std::clamp((far - 0.3) / 0.65, 0.0, 1.0);
          m[k * 4] = static_cast<std::uint8_t>(255 * t * t * (3 - 2 * t) * (0.8 + 0.1 * (y + 1)) + 0.5);
        }
        m[k * 4 + 1] = 0;
        m[k * 4 + 3] = 128;
      }
      b.colour.grew(many * 4);
      std::uint32_t* const to = b.index.room(s.to - s.from);
      for (std::size_t i = s.from; i < s.to; ++i) to[i - s.from] = a.index[i] - low + static_cast<std::uint32_t>(start);
      b.index.grew(s.to - s.from);
    }
  }

  std::span<const Bucket> from_;
  std::vector<Wear> wears_;
  V3 middle_{}, half_{1, 1, 1};  // of the room all leaves of the object fill
  Want want_;
  Rays rays_;
  std::vector<Job> jobs_;
  std::vector<Job*> by_;
  Shape_ probe_;
  Table cells_, count_, find_, sharp_;
  std::vector<int> chain_, ends_;
  std::vector<std::pair<int, int>> keys_;
  std::vector<V3> normals_, still_;
};

Finisher::Finisher() : work_(std::make_unique<Work>()) {}
Finisher::~Finisher() = default;
Finisher::Finisher(Finisher&&) noexcept = default;
Finisher& Finisher::operator=(Finisher&&) noexcept = default;

void Finisher::make(const Mesh& mesh, const std::function<Wear(std::string_view)>& of, const Want& want) { make(mesh.buckets(), mesh.spans(), of, want); }
void Finisher::make(std::span<const Bucket> buckets, std::span<const Span> spans, const std::function<Wear(std::string_view)>& of, const Want& want) {
  if (!work_) work_ = std::make_unique<Work>();
  work_->make(buckets, spans, of, want);
}
std::span<const Bucket> Finisher::buckets() const {
  if (!work_) return {};
  return {work_->made.data(), work_->used};
}
std::size_t Finisher::triangles() const {
  std::size_t n = 0;
  for (const Bucket& b : buckets()) n += b.index.size() / 3;
  return n;
}

}  // namespace city::objects::recipes
