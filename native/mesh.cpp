#include "mesh.h"

#include <array>
#include <bit>
#include <cmath>
#include <limits>
#include <numbers>
#include <utility>

namespace city::objects::recipes {
namespace {

constexpr double kPi = std::numbers::pi, kRad = kPi / 180.0;
constexpr double kNowhere = 1e-9;  // a straight shorter than this has no way of its own
using Id = std::uint32_t;

inline double length(double x, double y) { return std::sqrt(x * x + y * y); }
inline double length(double x, double y, double z) { return std::sqrt(x * x + y * y + z * z); }
inline double whole(double l) { return l == 0 ? 1 : l; }  // what has no length is left as it is
inline double dot(const Vec& a, const Vec& b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
inline Vec across(const Vec& a, const Vec& b) { return {a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]}; }
inline Vec unit(const Vec& v) {
  const double l = whole(length(v[0], v[1], v[2]));
  return {v[0] / l, v[1] / l, v[2] / l};
}
/// `side` x + `up` y
inline Vec mix(const Vec& side, double x, const Vec& up, double y) { return {side[0] * x + up[0] * y, side[1] * x + up[1] * y, side[2] * x + up[2] * y}; }

inline int longest(double a, double b, double c) { return a >= b && a >= c ? 0 : b >= c ? 1 : 2; }
/// The axis the texture's grain runs along: the longest one unless the part says.
inline int grain_of(const Part& p, double a, double b, double c) {
  switch (p.grain) {
    case Grain::none: return longest(a, b, c);
    case Grain::x: return 0;
    case Grain::y: return 1;
    case Grain::z: return 2;
    case Grain::other: break;
  }
  return -1;
}

/// A box's faces: the normal's axis, its way, and the two axes that run anticlockwise seen from outside. In the order of Side.
struct Face { std::size_t k; int way; std::size_t a, b; };
constexpr Face kFaces[] = {{0, -1, 2, 1}, {0, 1, 1, 2}, {1, -1, 0, 2}, {1, 1, 2, 0}, {2, -1, 1, 0}, {2, 1, 0, 1}};
constexpr int kEnds[4][2] = {{-1, -1}, {1, -1}, {1, 1}, {-1, 1}};
constexpr int kBoth[2] = {-1, 1};

struct Flat2 { double x, y; };  // a point of an outline
using Three = std::array<Id, 3>;

inline double cross(const Flat2& a, const Flat2& b, const Flat2& c) { return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x); }

/// Cuts an outline (anticlockwise, holes clockwise) into triangles: places in the list of all points, the outline first.
class Cutter {
 public:
  std::vector<Flat2> all;           // the outline's points, then each hole's
  std::vector<std::size_t> starts;  // where each hole begins in it
  std::vector<Three> out;

  void clear() { all.clear(); starts.clear(); out.clear(); }

  void cut() {
    out.clear();
    const std::size_t outline = starts.empty() ? all.size() : starts[0];
    if (outline < 3) return;  // an outline drawn together to a line has no face
    loop_.clear();
    for (std::size_t k = 0; k < outline; ++k) loop_.push_back(static_cast<Id>(k));
    if (!starts.empty()) bridge();
    ears();
  }

 private:
  struct Hole { std::size_t from, to; double right; };

  const Flat2& at(Id id) const { return all[id]; }

  /// Whether an edge from c to e stands between a and b: it lies across the way, or its first corner is on it.
  static bool stops(const Flat2& a, const Flat2& b, const Flat2& c, const Flat2& e) {
    const auto same = [](const Flat2& p, const Flat2& q) { return p.x == q.x && p.y == q.y; };
    if (same(c, a) || same(c, b)) return false;
    const double x = b.x - a.x, y = b.y - a.y, whole = x * x + y * y, side = cross(a, b, c), t = (c.x - a.x) * x + (c.y - a.y) * y;
    if (std::abs(side) <= 1e-9 * whole && t > 0 && t < whole) return true;
    if (same(e, a) || same(e, b)) return false;
    return side * cross(a, b, e) < 0 && cross(c, e, a) * cross(c, e, b) < 0;
  }

  /// Joins every hole to the outline by a bridge from the hole's rightmost point to a point that sees it.
  void bridge() {
    holes_.clear();
    for (std::size_t h = 0; h < starts.size(); ++h) {
      Hole hole{starts[h], h + 1 < starts.size() ? starts[h + 1] : all.size(), -std::numeric_limits<double>::infinity()};
      for (std::size_t k = hole.from; k < hole.to; ++k) hole.right = std::max(hole.right, all[k].x);
      if (hole.to == hole.from) continue;
      holes_.insert(std::upper_bound(holes_.begin(), holes_.end(), hole, [](const Hole& a, const Hole& b) { return a.right > b.right; }), hole);
    }
    for (std::size_t h = 0; h < holes_.size(); ++h) {  // the rightmost first
      const Hole& hole = holes_[h];
      std::size_t far = hole.from;
      for (std::size_t k = hole.from; k < hole.to; ++k)
        if (all[k].x > all[far].x) far = k;
      const Flat2 a = all[far];
      std::size_t best = 0;
      double least = std::numeric_limits<double>::infinity();
      for (std::size_t k = 0; k < loop_.size(); ++k) {
        const Id id = loop_[k];
        const Flat2 b = at(id);
        const double d = length(b.x - a.x, b.y - a.y);
        if (d >= least) continue;
        const Flat2 i = at(loop_[(k + loop_.size() - 1) % loop_.size()]), j = at(loop_[(k + 1) % loop_.size()]);
        const bool inside = cross(i, b, j) >= 0 ? cross(i, b, a) >= 0 && cross(b, j, a) >= 0 : cross(i, b, a) >= 0 || cross(b, j, a) >= 0;
        if (!inside) continue;
        bool seen = true;
        for (std::size_t q = 0; seen && q < loop_.size(); ++q) seen = !stops(a, b, at(loop_[q]), at(loop_[(q + 1) % loop_.size()]));
        for (std::size_t w = h; seen && w < holes_.size(); ++w)  // this hole and those still to come
          for (std::size_t q = holes_[w].from; seen && q < holes_[w].to; ++q) seen = !stops(a, b, all[q], all[q + 1 < holes_[w].to ? q + 1 : holes_[w].from]);
        if (!seen) continue;
        best = k;
        least = d;
      }
      wider_.assign(loop_.begin(), loop_.begin() + static_cast<std::ptrdiff_t>(best) + 1);
      for (std::size_t k = far; k < hole.to; ++k) wider_.push_back(static_cast<Id>(k));
      for (std::size_t k = hole.from; k <= far; ++k) wider_.push_back(static_cast<Id>(k));
      wider_.insert(wider_.end(), loop_.begin() + static_cast<std::ptrdiff_t>(best), loop_.end());
      loop_.swap(wider_);
    }
  }

  void ears() {
    std::size_t n = loop_.size(), guard = n * n + 8, k = 0;
    spot_.resize(n);  // the loop's points side by side: they are gone through again and again
    for (std::size_t q = 0; q < n; ++q) spot_[q] = at(loop_[q]);
    const auto drop = [&](std::size_t q) {
      loop_.erase(loop_.begin() + static_cast<std::ptrdiff_t>(q));
      spot_.erase(spot_.begin() + static_cast<std::ptrdiff_t>(q));
      --n;
    };
    while (n > 3 && guard-- > 0) {
      const std::size_t i = k == 0 ? n - 1 : k - 1, l = k + 1 == n ? 0 : k + 1;
      const Flat2 a = spot_[i], b = spot_[k], c = spot_[l];
      if (cross(a, b, c) > 1e-14 && empty(a, b, c)) {
        out.push_back({loop_[i], loop_[k], loop_[l]});
        drop(k);
        k = k > 0 ? k - 1 : 0;
      } else {
        k = l;
      }
    }
    while (n > 3) {  // what is left is flat
      out.push_back({loop_[0], loop_[1], loop_[2]});
      drop(1);
    }
    out.push_back({loop_[0], loop_[1], loop_[2]});
  }
  /// Whether no other point of the loop lies in the triangle. A point in the same place as a corner does not count.
  bool empty(const Flat2& a, const Flat2& b, const Flat2& c) const {
    for (const Flat2& q : spot_) {
      if (cross(a, b, q) < -1e-12 || cross(b, c, q) < -1e-12 || cross(c, a, q) < -1e-12) continue;
      if ((q.x == a.x && q.y == a.y) || (q.x == b.x && q.y == b.y) || (q.x == c.x && q.y == c.y)) continue;
      return false;
    }
    return true;
  }

  std::vector<Hole> holes_;
  std::vector<Id> loop_, wider_;
  std::vector<Flat2> spot_;
};

/// pow with one exponent, which remembers. The points of a cushion stand in rows and columns, and mirrored: few of their numbers differ.
class Powers {
 public:
  void of(double exponent) {
    if (exponent == exponent_) return;
    exponent_ = exponent;
    slots_.fill({});
  }
  double operator()(double x) {
    Slot& s = slots_[std::bit_cast<std::uint64_t>(x) * 0x9E3779B97F4A7C15u >> 56];
    if (s.x != x) s = {x, std::pow(x, exponent_)};
    return s.y;
  }

 private:
  struct Slot { double x = -1, y = 0; };  // no share of a width is below nought
  std::array<Slot, 256> slots_{};
  double exponent_ = 0;
};

template <class Point>
bool same(std::span<const Point> a, std::span<const Point> b) {
  return a.size() == b.size() && (a.data() == b.data() || std::equal(a.begin(), a.end(), b.begin()));
}

}  // namespace

// ---------------------------------------------------------------- the maker

class Mesh::Maker {
 public:
  Maker() {
    for (std::size_t e = 1; e < 5; ++e)
      for (std::size_t q = 0; q <= e; ++q) {
        const double t = static_cast<double>(q) / static_cast<double>(e) * kPi / 2;
        quarter_[e][q] = {t, std::cos(t), std::sin(t)};
      }
  }

  std::vector<Bucket> buckets;
  std::size_t used = 0;
  std::vector<Span> spans;

  Fault make(const Built& built, std::span<const Part> parts, int level, std::span<const Each> each) {
    clear();
    if (level < 0 || level > 2) return {"a mesh has the levels 0, 1 and 2"};
    built_ = &built;
    std::string_view moves;
    int many = 1;
    for (const Part& p : parts) {
      if (level < p.levels[0] || level > p.levels[1]) continue;
      if (p.moves.data() != moves.data()) {
        moves = p.moves;
        many = 1;
        for (const Each& e : each)
          if (e.id == moves) many = e.count;
      }
      key_.which = p.moves.empty() ? 0 : static_cast<int>(static_cast<std::int64_t>(p.copy) * many / std::max(p.of, 1));
      key_.picture = p.picture;
      key_.moving = p.moves;
      const bool leafy = is_leafy(p);
      key_.both_sides = p.shape == Shape::card || leafy || (p.shape == Shape::sheet && level == 2);
      stand(p);
      leave();
      now_ = {p.part, p.copy, p.shape == Shape::card || p.shape == Shape::puff || leafy, false, 0, 0, 0, leafy};
      if (recorded_ && alike(p, *recorded_)) {
        replay(p);
        continue;
      }
      // The next part tells whether this one is worth remembering.
      recorded_ = &p != &parts.back() && one_piece(p, level) && alike(p, *(&p + 1)) ? &p : nullptr;
      raw_.clear();
      raw_at_ = nullptr;
      if (!draw(p, level)) {
        Fault f{"part " + std::to_string(p.part) + ": " + wrong_};
        clear();
        return f;
      }
      if (recorded_) remember();
    }
    leave();
    // A bucket that got nothing is not one: a box whose every face has another material than its own.
    std::size_t kept = 0;
    std::vector<std::uint32_t>& to = moved_;
    to.assign(used, 0);
    for (std::size_t k = 0; k < used; ++k)
      if (!buckets[k].index.empty()) {
        to[k] = static_cast<std::uint32_t>(kept);
        if (k != kept) std::swap(buckets[k], buckets[kept]);
        ++kept;
      }
    for (Span& s : spans) s.bucket = to[s.bucket];
    used = kept;
    return {};
  }

 private:
  struct Key {
    int material = 0, which = 0;
    std::string_view picture, moving;
    bool both_sides = false;
  };
  struct Spot { double t, c, s; };

  void clear() {
    to_ = nullptr;
    used = 0;
    spans.clear();
    keys_.clear();
    last_points_ = {};  // the outline remembered belongs to the last call, whose numbers may be gone
    last_holes_ = {};
    last_level_ = -1;
    recorded_ = nullptr;
  }

  // ---- copies of one form
  /// Copies of a part that differ in their place, their turn and their material alone are drawn once: the others take its vertices, as
  /// they were before they were turned and moved, so that not a decimal changes.
  static bool alike(const Part& a, const Part& b) {
    return a.part == b.part && a.size == b.size && a.round == b.round && a.radius == b.radius && a.bend == b.bend && a.sag == b.sag && a.thick == b.thick && a.sweep == b.sweep && a.oval == b.oval &&
           a.taper == b.taper && a.bow == b.bow && a.crown == b.crown && a.seam == b.seam && a.folds == b.folds && a.square == b.square && a.cup == b.cup && a.steps == b.steps && a.around == b.around && a.twist == b.twist && a.across == b.across && a.points.data() == b.points.data() && a.path.data() == b.path.data() && a.holes.data() == b.holes.data();
  }
  /// Whether a part is drawn in one piece, all of one material, and has more to it than a plain box or a card.
  static bool one_piece(const Part& p, int level) {
    if (p.faces || p.label || p.shape == Shape::card) return false;
    return p.shape != Shape::box || (level == 0 && p.round > 0 && !(p.bow > 0));
  }
  void remember() {
    raw_index_.clear();
    if (!raw_at_) return;  // nothing was drawn
    const std::size_t many = static_cast<std::size_t>(index_ - index_from_);
    Id* const to = raw_index_.room(many);
    for (std::size_t k = 0; k < many; ++k) to[k] = index_from_[k] - first_;
    raw_index_.grew(many);
    raw_.grew(static_cast<std::size_t>(next_ - first_) * 8);
  }
  void replay(const Part& p) {
    const std::size_t vertices = raw_.size() / 8, indices = raw_index_.size();
    open(p.material, vertices, indices);
    const double* v = raw_.data();
    for (std::size_t k = 0; k < vertices; ++k, v += 8) put_down(v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7]);
    const Id* const from = raw_index_.data();
    for (std::size_t k = 0; k < indices; ++k) index_[k] = from[k] + first_;
    index_ += indices;
  }

  // ---- where the triangles go
  /// Turns to the bucket of `material`, with room for so many vertices and indices.
  void open(int material, std::size_t vertices, std::size_t indices) {
    leave();
    std::size_t k = 0;  // places in memory stand for names: a recipe keeps each word once, and a Built each material
    while (k < used && !(keys_[k].material == material && keys_[k].which == key_.which && keys_[k].moving.data() == key_.moving.data() && keys_[k].picture.data() == key_.picture.data() && keys_[k].both_sides == key_.both_sides)) ++k;
    if (k == used) {
      keys_.push_back(key_);
      keys_.back().material = material;
      if (used == buckets.size()) buckets.emplace_back();
      Bucket& b = buckets[used++];
      b.material = built_->materials[static_cast<std::size_t>(material)];
      b.picture = key_.picture;
      b.moving = key_.moving;
      b.which = key_.which;
      b.both_sides = key_.both_sides;
      b.position.clear();
      b.normal.clear();
      b.uv.clear();
      b.index.clear();
      b.colour.clear();
    }
    to_ = &buckets[k];
    now_.bucket = static_cast<std::uint32_t>(k);
    now_.from = to_->index.size();
    open_joined_ = joined_;
    open_along_ = along_;
    first_ = next_ = static_cast<Id>(to_->position.size() / 3);
    position_ = to_->position.room(vertices * 3);
    normal_ = to_->normal.room(vertices * 3);
    uv_ = to_->uv.room(vertices * 2);
    index_ = index_from_ = to_->index.room(indices);
    if (recorded_ && raw_.empty()) raw_at_ = raw_.room(vertices * 8);
  }
  void leave() {
    if (!to_) return;
    const std::size_t vertices = next_ - first_;
    to_->position.grew(vertices * 3);
    to_->normal.grew(vertices * 3);
    to_->uv.grew(vertices * 2);
    to_->index.grew(static_cast<std::size_t>(index_ - index_from_));
    if (open_joined_) settle(*to_, static_cast<std::size_t>(index_ - index_from_));
    if (to_->index.size() > now_.from) {
      now_.to = to_->index.size();
      spans.push_back(now_);
      now_.more = true;
    }
    to_ = nullptr;
  }

  /// Which way a face looks most: along x, y or z. `even`: how much it may look another way and still count as the first of them.
  static int looks(double x, double y, double z, double even) {
    const double a = std::fabs(x) + even, b = std::fabs(y) + even, c = std::fabs(z);
    return a >= b && a >= c ? 0 : b >= c ? 1 : 2;
  }
  /// Where a joined texture lies on a point of a face that looks along `side`.
  static Flat2 laid(int side, int along, double x, double y, double z) {
    if (side == 0) return along == 1 ? Flat2{y, z} : Flat2{z, y};
    if (side == 1) return along == 2 ? Flat2{z, x} : Flat2{x, z};
    return along == 1 ? Flat2{y, x} : Flat2{x, y};
  }
  /// A joined texture is laid on from one side for the whole of a triangle: where its corners look different ways, it gets corners of its own.
  void settle(Bucket& b, std::size_t indices) {
    Id* const index = b.index.room(0) - indices;  // the triangles of the part just drawn
    for (std::size_t k = 0; k < indices; k += 3) {
      int sides[3];
      for (std::size_t i = 0; i < 3; ++i) {
        const float* const n = b.normal.data() + index[k + i] * std::size_t{3};
        sides[i] = looks(n[0], n[1], n[2], 0);
      }
      if (sides[0] == sides[1] && sides[1] == sides[2]) continue;
      double p[3][3];
      for (std::size_t i = 0; i < 3; ++i)
        for (std::size_t j = 0; j < 3; ++j) p[i][j] = b.position.data()[index[k + i] * std::size_t{3} + j];
      const Vec n = across({p[1][0] - p[0][0], p[1][1] - p[0][1], p[1][2] - p[0][2]}, {p[2][0] - p[0][0], p[2][1] - p[0][1], p[2][2] - p[0][2]});
      const double l = length(n[0], n[1], n[2]);
      const int side = l > 1e-12 ? looks(n[0] / l, n[1] / l, n[2] / l, 1e-3) : sides[0];
      for (std::size_t i = 0; i < 3; ++i) {
        if (sides[i] == side) continue;
        const std::size_t old = index[k + i] * std::size_t{3};
        const Id made = static_cast<Id>(b.position.size() / 3);
        float* const at = b.position.room(3);
        float* const way = b.normal.room(3);
        float* const uv = b.uv.room(2);
        for (std::size_t j = 0; j < 3; ++j) {
          at[j] = b.position.data()[old + j];
          way[j] = b.normal.data()[old + j];
        }
        const Flat2 lies = laid(side, open_along_, p[i][0], p[i][1], p[i][2]);
        uv[0] = static_cast<float>(lies.x);
        uv[1] = static_cast<float>(lies.y);
        b.position.grew(3);
        b.normal.grew(3);
        b.uv.grew(2);
        index[k + i] = made;
      }
    }
  }

  Id vertex(double x, double y, double z, double nx, double ny, double nz, double u, double v) {
    if (recorded_) {
      const double all[8] = {x, y, z, nx, ny, nz, u, v};
      raw_at_ = std::copy_n(all, 8, raw_at_);
    }
    return put_down(x, y, z, nx, ny, nz, u, v);
  }
  Id put_down(double x, double y, double z, double nx, double ny, double nz, double u, double v) {
    if (turns_) {
      const double X = x, Y = y, Z = z, a = nx, b = ny, c = nz;
      x = m_[0] * X + m_[1] * Y + m_[2] * Z;
      y = m_[3] * X + m_[4] * Y + m_[5] * Z;
      z = m_[6] * X + m_[7] * Y + m_[8] * Z;
      nx = m_[0] * a + m_[1] * b + m_[2] * c;
      ny = m_[3] * a + m_[4] * b + m_[5] * c;
      nz = m_[6] * a + m_[7] * b + m_[8] * c;
    }
    x += at_[0];
    y += at_[1];
    z += at_[2];
    if (joined_) {  // its texture comes from where it stands, so that its neighbours carry it on
      const Flat2 lies = laid(looks(nx, ny, nz, 0), along_, x, y, z);
      u = lies.x;
      v = lies.y;
    }
    position_[0] = static_cast<float>(x);
    position_[1] = static_cast<float>(y);
    position_[2] = static_cast<float>(z);
    position_ += 3;
    normal_[0] = static_cast<float>(nx);
    normal_[1] = static_cast<float>(ny);
    normal_[2] = static_cast<float>(nz);
    normal_ += 3;
    uv_[0] = static_cast<float>(u + ou_);
    uv_[1] = static_cast<float>(v + ov_);
    uv_ += 2;
    return next_++;
  }
  Id vertex(const Vec& p, const Vec& n, double u, double v) { return vertex(p[0], p[1], p[2], n[0], n[1], n[2], u, v); }
  void tri(Id a, Id b, Id c) {
    index_[0] = a;
    index_[1] = b;
    index_[2] = c;
    index_ += 3;
  }
  void quad(Id a, Id b, Id c, Id d) {
    tri(a, b, c);
    tri(a, c, d);
  }
  void fan() {  // the last four vertices, in their order
    const Id a = next_ - 4;
    quad(a, a + 1, a + 2, a + 3);
  }

  /// The part's turn, its place and where its texture starts.
  void stand(const Part& p) {
    at_ = p.at;
    turns_ = p.turn[0] != 0 || p.turn[1] != 0 || p.turn[2] != 0;
    if (turns_) {  // about x, then y, then z
      const double cx = std::cos(p.turn[0] * kRad), cy = std::cos(p.turn[1] * kRad), cz = std::cos(p.turn[2] * kRad);
      const double sx = std::sin(p.turn[0] * kRad), sy = std::sin(p.turn[1] * kRad), sz = std::sin(p.turn[2] * kRad);
      m_ = {cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx, sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx, -sy, cy * sx, cy * cx};
      if (p.shape == Shape::box || p.shape == Shape::puff || p.shape == Shape::cyl) {  // these turn about their middle
        const double lift = p.size[1] / 2;
        at_[0] -= m_[1] * lift;
        at_[1] += lift - m_[4] * lift;
        at_[2] -= m_[7] * lift;
      }
    }
    joined_ = p.joined;
    along_ = p.grain == Grain::y ? 1 : p.grain == Grain::z ? 2 : p.grain == Grain::other ? -1 : 0;
    const bool own = !(joined_ || p.fit || (p.shape == Shape::shell && !p.points.empty()));  // each piece gets its own cut of the board
    ou_ = own ? hashed(static_cast<std::int64_t>(p.part) * 131 + p.copy, 1) * 3 : 0;
    ov_ = own ? hashed(static_cast<std::int64_t>(p.part) * 131 + p.copy, 2) * 3 : 0;
  }

  bool wrong(const char* what) {
    wrong_ = what;
    return false;
  }
  bool draw(const Part& p, int level) {
    switch (p.shape) {
      case Shape::box: box(p, level == 0, p.round, false); return true;
      case Shape::cyl: cyl(p, level); return true;
      case Shape::ball: ball(p, level); return true;
      case Shape::puff: puff(p, level); return true;
      case Shape::prism: prism(p, level); return true;
      case Shape::lathe: lathe(p, level); return true;
      case Shape::tube: return p.points.empty() ? tube(p, level) : sweep(p, level);
      case Shape::skin: skin(p, level); return true;
      case Shape::shell: shell(p, level); return true;
      case Shape::sheet: sheet(p, level); return true;
      case Shape::card: card(p); return true;
    }
    return true;
  }

  // ---------------------------------------------------------------- box
  /// A net of leaves: many faces of one cut-out picture, whose backs the recipe leaves out. Like a card it is seen from both sides, and is not worn.
  static bool is_leafy(const Part& p) {
    return p.shape == Shape::shell && !p.picture.empty() && !p.picture.starts_with("carved_") && hides(p, static_cast<std::size_t>(Side::back));
  }
  static bool hides(const Part& p, std::size_t side) {
    for (const Side s : p.hide)
      if (static_cast<std::size_t>(s) == side) return true;
    return false;
  }
  static int face(const Part& p, std::size_t side) { return p.faces && (*p.faces)[side] >= 0 ? (*p.faces)[side] : p.material; }

  /// `plain`: the far view of a cushion, all of one material.
  void box(const Part& p, bool near, double round, bool plain) {
    const Vec& s = p.size;
    const Vec h = {s[0] / 2, s[1] / 2, s[2] / 2};
    const int grain = grain_of(p, s[0], s[1], s[2]);
    if (near && p.bow > 0) return bowed(p, h, grain);
    const std::size_t e = near && round > 0 ? static_cast<std::size_t>(eased(round)) : 0;
    const double r = e ? std::min(round, std::min({h[0], h[1], h[2]}) * 0.98) : 0, taper = p.taper;
    Vec at{}, n{};
    const auto put = [&](double u, double v) {  // at, n: from the middle of the box
      if (taper == 1) return vertex(at[0], at[1] + h[1], at[2], n[0], n[1], n[2], u, v);
      const double k = taper + (1 - taper) * (at[1] / s[1] + 0.5);
      const double ny = n[1] - (1 - taper) * (std::fabs(n[0]) * h[0] + std::fabs(n[2]) * h[2]) / s[1], l = length(n[0], ny, n[2]);
      return vertex(at[0] * k, at[1] + h[1], at[2] * k, n[0] / l, ny / l, n[2] / l, u, v);
    };
    const auto axes = [&](std::size_t f) {  // which way u and v run on a face; where the grain comes out of an upright one, u is level: courses of brick go round a pier
      const std::size_t a = kFaces[f].a, b = kFaces[f].b, k = f / 2;
      if (grain == static_cast<int>(k) && k != 1) return b == 2 - k ? std::pair(b, a) : std::pair(a, b);
      if (grain == static_cast<int>(b)) return std::pair(b, a);
      if (grain == static_cast<int>(a)) return std::pair(a, b);
      return h[a] >= h[b] ? std::pair(a, b) : std::pair(b, a);
    };
    const std::size_t steps = e + 1, eased_vertices = e ? 24 * steps + 8 * steps * (steps + 1) / 2 : 0, eased_indices = 72 * e + 24 * e * e;
    const bool one = plain || !p.faces;  // all in one bucket: room is made once
    open(p.material, one ? 28 + eased_vertices : 0, one ? 42 + eased_indices : 0);
    for (std::size_t f = 0; f < 6; ++f) {
      const auto [k, way, a, b] = kFaces[f];
      if (hides(p, f)) continue;
      if (!one) open(face(p, f), 4, 6);
      const auto [gu, gv] = axes(f);
      n = {0, 0, 0};
      n[k] = way;
      at[k] = way * h[k];
      for (const auto& [i, j] : kEnds) {
        at[a] = i * (h[a] - r);
        at[b] = j * (h[b] - r);
        put(at[gu], at[gv]);
      }
      fan();
    }
    if (labelled(p)) {
      if (!plain) open(p.label->material, 4, 6);
      stick(p, h, h[2], h[1]);
    }
    if (!e) return;
    if (!one || labelled(p)) open(p.material, eased_vertices, eased_indices);
    const std::array<Spot, 5>& quarter = quarter_[e];
    for (std::size_t k = 0; k < 3; ++k)
      for (const int i : kBoth)
        for (const int j : kBoth) {  // the edges that run along k
          const std::size_t a = (k + 1) % 3, b = (k + 2) % 3;
          const auto [gu, gv] = axes(a * 2 + (i > 0 ? 1 : 0));
          const Id row = next_;
          for (std::size_t q = 0; q <= e; ++q) {
            const auto [t, ca, cb] = quarter[q];
            const double over = j * (h[b] - r + t * r);
            for (const int w : kBoth) {
              at[k] = w * (h[k] - r);
              at[a] = i * (h[a] - r + r * ca);
              at[b] = j * (h[b] - r + r * cb);
              n[k] = 0;
              n[a] = i * ca;
              n[b] = j * cb;
              put(gu == k ? at[k] : over, gu == k ? over : at[k]);
            }
          }
          for (Id q = 0; q < e; ++q) {
            const Id o = row + q * 2;
            if (i * j > 0) quad(o, o + 2, o + 3, o + 1);
            else quad(o, o + 1, o + 3, o + 2);
          }
        }
    for (const int i : kBoth)
      for (const int j : kBoth)
        for (const int l : kBoth) {  // the corners
          const auto [gu, gv] = axes(i > 0 ? 1 : 0);
          const bool out = i * j * l > 0;
          const Id from = next_;
          for (std::size_t q = 0; q <= e; ++q)
            for (std::size_t w = 0; w <= q; ++w) {
              const Spot &t = quarter[q], f = q ? quarter_[q][w] : Spot{0, 1, 0};
              n = {i * t.c, j * t.s * f.c, l * t.s * f.s};
              at = {i * (h[0] - r) + r * n[0], j * (h[1] - r) + r * n[1], l * (h[2] - r) + r * n[2]};
              put(at[gu], at[gv]);
            }
          for (Id q = 0; q < e; ++q)
            for (Id w = 0; w <= q; ++w) {
              const Id a = from + q * (q + 1) / 2 + w, b = from + (q + 1) * (q + 2) / 2 + w, c = b + 1;
              if (out) tri(a, b, c);
              else tri(a, c, b);
              if (w < q) {
                if (out) tri(a, c, a + 1);
                else tri(a, a + 1, c);
              }
            }
        }
  }

  /// The label on the front: four shares of its width and height, a hair above the face.
  void stick(const Part& p, const Vec& h, double z, double lift) {
    const auto [x0, y0, x1, y1] = p.label->at;
    const double w = h[0] * 2, t = h[1] * 2, up = lift - h[1];
    const double shares[4][2] = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}};
    for (const auto& [x, y] : shares) vertex((x - 0.5) * w, y * t + up, z + 0.0004, 0, 0, 1, x * w, y * t);
    fan();
  }

  /// A front that swells by p.bow: spines of books, old screens.
  void bowed(const Part& p, const Vec& h, int grain) {
    const double b = std::min(p.bow, h[2]), H = h[1] * 2, lean = std::min(0.9, b / h[0] * 1.4);
    const double plan[6][2] = {{-h[0], h[2] - b}, {-h[0] * 0.5, h[2] - b * 0.22}, {h[0] * 0.5, h[2] - b * 0.22}, {h[0], h[2] - b}, {h[0], -h[2]}, {-h[0], -h[2]}};
    const auto is = [&](Side side, std::size_t vertices, std::size_t indices) {
      const auto k = static_cast<std::size_t>(side);
      if (hides(p, k)) return false;
      open(face(p, k), vertices, indices);
      return true;
    };
    const auto lay = [](double a) { const double l = length(a, 1); return Flat2{a / l, 1 / l}; };
    const auto wall = [&](std::size_t i, std::size_t j, Flat2 na, Flat2 nb) {
      const double x0 = plan[i][0], z0 = plan[i][1], x1 = plan[j][0], z1 = plan[j][1], l = length(x1 - x0, z1 - z0);
      const auto put = [&](double x, double y, double z, Flat2 n, double u) { vertex(x, y, z, n.x, 0, n.y, grain == 1 ? y : u + x0, grain == 1 ? u + x0 : y); };
      put(x0, 0, z0, na, 0);
      put(x1, 0, z1, nb, l);
      put(x1, H, z1, nb, l);
      put(x0, H, z0, na, 0);
      fan();
    };
    if (is(Side::front, 12, 18)) {
      wall(0, 1, lay(-lean), lay(-lean * 0.4));
      wall(1, 2, lay(-lean * 0.4), lay(lean * 0.4));
      wall(2, 3, lay(lean * 0.4), lay(lean));
    }
    if (is(Side::right, 4, 6)) wall(3, 4, {1, 0}, {1, 0});
    if (is(Side::back, 4, 6)) wall(4, 5, {0, -1}, {0, -1});
    if (is(Side::left, 4, 6)) wall(5, 0, {-1, 0}, {-1, 0});
    if (labelled(p)) {
      open(p.label->material, 4, 6);
      stick(p, h, h[2] - b * 0.22, h[1]);
    }
    for (const Side side : {Side::top, Side::bottom})
      if (is(side, 6, 12)) {
        const bool top = side == Side::top;
        const Id c = next_;
        for (const auto& [x, z] : plan) vertex(x, top ? H : 0, z, 0, top ? 1 : -1, 0, x, z);
        for (Id k = 1; k < 5; ++k) {
          if (top) tri(c, c + k, c + k + 1);
          else tri(c, c + k + 1, c + k);
        }
      }
  }

  // ---------------------------------------------------------------- cyl, ball
  /// The angles, cosines and sines of a round of `n` faces, worked out at its first use.
  const std::vector<Spot>& circle(int n) {
    std::vector<Spot>& c = circles_[static_cast<std::size_t>(n)];
    if (c.empty())
      for (int k = 0; k <= n; ++k) {
        const double a = static_cast<double>(k) / n * 2 * kPi;
        c.push_back({a, std::cos(a), std::sin(a)});
      }
    return c;
  }

  void cyl(const Part& p, int level) {
    const auto [r0, h, r1] = p.size;
    const double widest = std::max(r0, r1);
    const int n = sides(widest, level);
    const std::vector<Spot>& round = circle(n);
    const bool soft = level == 0 && p.round > 0;  // four rings, even when a pointed end leaves nothing to ease: `triangles` counts them
    const double e = soft ? std::min({p.round, r0 * 0.9, r1 * 0.9, h * 0.45}) : 0, slope = (r0 - r1) / h, l = length(1, slope), wide = 2 * kPi * widest;
    const bool along = p.grain != Grain::none ? p.grain == Grain::y : h >= 2 * widest;
    const double eased_rings[4][4] = {{r0 - e, 0, 0, -1}, {r0, e, 1 / l, slope / l}, {r1, h - e, 1 / l, slope / l}, {r1 - e, h, 0, 1}};
    const double plain_rings[2][4] = {{r0, 0, 1 / l, slope / l}, {r1, h, 1 / l, slope / l}};
    const auto* const rings = soft ? eased_rings : plain_rings;
    const std::size_t many = soft ? 4 : 2, N = static_cast<std::size_t>(n);
    const Id w = static_cast<Id>(n);
    open(p.material, many * (N + 1) + 2 * N, 6 * N * many);
    const Id first = next_;
    for (std::size_t q = 0; q < many; ++q) {
      const auto& [r, y, out, up] = rings[q];
      for (std::size_t k = 0; k <= N; ++k) {
        const double c = round[k].c, s = round[k].s, turn = static_cast<double>(k) / n * wide;
        vertex(r * c, y, r * s, c * out, up, s * out, along ? y : turn, along ? turn : y);
      }
    }
    for (Id q = 0; q + 1 < many; ++q)
      for (Id k = 0; k < w; ++k) {
        const Id a = first + q * (w + 1) + k, b = a + w + 1;
        quad(a, b, b + 1, a + 1);
      }
    for (const int way : kBoth) {
      const double r = way < 0 ? rings[0][0] : rings[many - 1][0], y = way < 0 ? 0 : h;
      const Id c = next_;
      for (std::size_t k = 0; k < N; ++k) vertex(r * round[k].c, y, r * round[k].s, 0, way, 0, r * round[k].c, r * round[k].s);
      for (Id k = 1; k + 1 < w; ++k) {
        if (way > 0) tri(c, c + k + 1, c + k);
        else tri(c, c + k, c + k + 1);
      }
    }
  }

  void ball(const Part& p, int level) {
    const double r = p.size[0];
    const int n = ball_sides(r, level);
    const std::vector<Spot>& round = circle(n);  // half of it serves from pole to pole
    const Id w = static_cast<Id>(n), half = w / 2;
    open(p.material, (half + 1) * (w + 1), 6 * w * half);
    const Id first = next_;
    for (Id q = 0; q <= half; ++q)
      for (Id k = 0; k <= w; ++k) {
        const double x = round[q].s * round[k].c, y = -round[q].c, z = round[q].s * round[k].s;
        vertex(x * r, y * r, z * r, x, y, z, round[k].t * r, round[q].t * r);
      }
    for (Id q = 0; q < half; ++q)
      for (Id k = 0; k < w; ++k) {
        const Id a = first + q * (w + 1) + k, b = a + w + 1;
        if (q > 0) tri(a, b, a + 1);
        if (q + 1 < half) tri(a + 1, b, b + 1);
      }
  }

  // ---------------------------------------------------------------- puff: a cushion
  void puff(const Part& p, int level) {
    if (level == 2) return box(p, false, 0, true);
    const Vec& s = p.size;
    const auto thin = static_cast<std::size_t>(longest(-s[0], -s[1], -s[2]));
    const Vec h = {s[0] / 2, s[1] / 2, s[2] / 2};
    const double small = std::min({h[0], h[1], h[2]}), r = std::min(p.round > 0 ? p.round : small * 0.6, small * 0.98);
    const double crown = std::min(p.given & kCrown ? p.crown : s[thin] * 0.12, s[thin] * 0.46), sag = std::min(p.sag, s[thin] * 0.4);
    const std::size_t A = (thin + 1) % 3, B = (thin + 2) % 3;
    // A loose pillow: thin rim, full middle, sides drawn in between its corners.
    const double plump = crown / (s[thin] * 0.46), power = 2.6 - plump, pull = plump > 0.6 ? 0.07 * plump : 0, side = pull != 0 ? 0 : crown * 0.5;
    // Shares, not quotients: a cushion asks for each a thousand times, and dividing is what takes longest.
    const double aA = 1 / h[A], aB = 1 / h[B], aT = 1 / h[thin], sideA = side * aA, sideB = side * aB, flatter = crown * aT;
    powers_.of(power);
    // From the eased box to the swollen cushion: a whole face at a time, sum by sum, so that the compiler can do several points at once.
    using Points = std::array<std::array<double, 3 * 81>, 3>;  // x, y and z apart; three points for each vertex
    const auto swell = [&](const Points& from, Points& to, std::size_t many) {
      const double *const qa = from[A].data(), *const qb = from[B].data(), *const qt = from[thin].data();
      std::array<double, 3 * 81> as, bs, ts, full;
      for (std::size_t m = 0; m < many; ++m) {
        as[m] = qa[m] * aA;
        bs[m] = qb[m] * aB;
        ts[m] = qt[m] * aT;
      }
      for (std::size_t m = 0; m < many; ++m) full[m] = (1 - powers_(std::min(1.0, std::fabs(as[m])))) * (1 - powers_(std::min(1.0, std::fabs(bs[m]))));
      for (std::size_t m = 0; m < many; ++m) to[A][m] = qa[m] * (1 - sideA * (ts[m] * ts[m])) * (1 - pull * (1 - bs[m] * bs[m]));
      for (std::size_t m = 0; m < many; ++m) to[B][m] = qb[m] * (1 - sideB * (ts[m] * ts[m])) * (1 - pull * (1 - as[m] * as[m]));
      for (std::size_t m = 0; m < many; ++m) to[thin][m] = qt[m] * (1 - flatter * (1 - full[m]));
      if (sag != 0)
        for (std::size_t m = 0; m < many; ++m)
          if (ts[m] > 0) to[thin][m] -= sag * ts[m] * std::exp(-2.6 * (as[m] * as[m] + bs[m] * bs[m]));
    };
    const bool near = level == 0, cord = near && p.seam > 0;
    struct Line { std::array<Flat2, 9> at; std::size_t many; };  // x: which way it bulges, y: where it stands
    const bool fine = r > 0.035;  // a corner eased by more than this shows its sides: it gets twice as many
    constexpr double half = 0.4142;
    const auto line = [&](std::size_t k) {
      const double i = h[k] - r;
      if (near && fine && k == thin) return Line{{{{-1, -i}, {-half, -i}, {0, -i}, {0, 0}, {0, i}, {half, i}, {1, i}}}, 7};
      if (near && fine) return Line{{{{-1, -i}, {-half, -i}, {0, -i}, {0, -i * 0.55}, {0, 0}, {0, i * 0.55}, {0, i}, {half, i}, {1, i}}}, 9};
      if (!near) return Line{{{{-1, -i}, {0, -i}, {0, i}, {1, i}}}, 4};
      if (k == thin) return Line{{{{-1, -i}, {0, -i}, {0, 0}, {0, i}, {1, i}}}, 5};
      return Line{{{{-1, -i}, {0, -i}, {0, -i * 0.55}, {0, 0}, {0, i * 0.55}, {0, i}, {1, i}}}, 7};
    };
    struct Rim { Vec at, n; };
    std::array<std::array<Rim, 32>, 2> seams;
    const std::size_t round_it = fine ? 32 : 24;
    std::size_t rims = 0;
    const double e = small * 0.002 + 1e-5;
    open(p.material, 6 * 81 + 2 * 33 * 3, 6 * 64 * 6 + 2 * 32 * 12);
    for (const auto& [k, way, a, b] : kFaces) {
      const Line la = line(a), lb = line(b);
      const std::size_t w = la.many, v = lb.many;
      const bool rim = cord && k == thin;
      std::array<Rim, 81> edge;
      const Id first = next_;
      Vec d{}, q{};
      Points eased_box, cushion;
      std::array<Flat2, 81> lies;
      std::size_t many = 0;
      for (std::size_t j = 0; j < v; ++j)
        for (std::size_t i = 0; i < w; ++i) {
          d[k] = way;
          d[a] = la.at[i].x;
          d[b] = lb.at[j].x;
          const double l = 1 / length(d[0], d[1], d[2]), nx = d[0] * l, ny = d[1] * l, nz = d[2] * l;
          q[k] = way * (h[k] - r) + r * d[k] * l;
          q[a] = la.at[i].y + r * d[a] * l;
          q[b] = lb.at[j].y + r * d[b] * l;
          lies[many / 3] = {q[a], q[b]};
          // The point, and two hard by it along the surface: moved as the cushion swells, they give its normal.
          const bool big = std::fabs(nx) > 0.7;
          const double u = big ? ny : nx, tx = (big ? 0 : 1) - u * nx, ty = (big ? 1 : 0) - u * ny, tz = -u * nz;
          const double vx = ny * tz - nz * ty, vy = nz * tx - nx * tz, vz = nx * ty - ny * tx;
          const Vec one_way = {tx, ty, tz}, other = {vx, vy, vz};
          for (std::size_t z = 0; z < 3; ++z) {
            eased_box[z][many] = q[z];
            eased_box[z][many + 1] = q[z] + one_way[z] * e;
            eased_box[z][many + 2] = q[z] + other[z] * e;
          }
          many += 3;
        }
      swell(eased_box, cushion, many);
      const auto& [X, Y, Z] = cushion;
      for (std::size_t m = 0; m < many; m += 3) {
        const Vec c = across({X[m + 1] - X[m], Y[m + 1] - Y[m], Z[m + 1] - Z[m]}, {X[m + 2] - X[m], Y[m + 2] - Y[m], Z[m + 2] - Z[m]});
        const double ln = 1 / whole(length(c[0], c[1], c[2]));
        const Vec o = {X[m], Y[m], Z[m]}, n = {c[0] * ln, c[1] * ln, c[2] * ln};
        vertex(o[0], o[1] + h[1], o[2], n[0], n[1], n[2], lies[m / 3].x, lies[m / 3].y);
        if (rim) edge[m / 3] = {o, n};
      }
      for (Id j = 0; j + 1 < v; ++j)
        for (Id i = 0; i + 1 < w; ++i) {
          const Id W = static_cast<Id>(w), c = first + j * W + i;
          quad(c, c + 1, c + W + 1, c + W);
        }
      if (rim) {  // once round the face
        std::array<Rim, 32>& loop = seams[rims++];
        std::size_t at = 0;
        for (std::size_t i = 0; i + 1 < w; ++i) loop[at++] = edge[i];
        for (std::size_t j = 0; j + 1 < v; ++j) loop[at++] = edge[j * w + w - 1];
        for (std::size_t i = w - 1; i > 0; --i) loop[at++] = edge[(v - 1) * w + i];
        for (std::size_t j = v - 1; j > 0; --j) loop[at++] = edge[j * w];
      }
    }
    for (std::size_t f = 0; f < rims; ++f) {  // the cord sewn round the edge
      const std::array<Rim, 32>& loop = seams[f];
      const std::size_t n = round_it;
      const double c = p.seam;
      const Id first = next_;
      double run = 0;
      for (std::size_t k = 0; k <= n; ++k) {
        const auto& [o, N] = loop[k % n];
        const Vec &back = loop[(k + n - 1) % n].at, &ahead = loop[(k + 1) % n].at;
        const double x = ahead[0] - back[0], y = ahead[1] - back[1], z = ahead[2] - back[2], l = whole(length(x, y, z));
        const Vec out = {(N[1] * z - N[2] * y) / l, (N[2] * x - N[0] * z) / l, (N[0] * y - N[1] * x) / l};
        run += length(o[0] - back[0], o[1] - back[1], o[2] - back[2]);
        for (int i = -1; i < 2; ++i) {
          const double share = i ? 0.35 : 1, g = i * 0.94, a = N[0] * share + out[0] * g, b = N[1] * share + out[1] * g, d = N[2] * share + out[2] * g;
          const double ln = length(a, b, d), u = i ? -c * 0.25 : c;
          vertex(o[0] + out[0] * i * c + N[0] * u, o[1] + out[1] * i * c + N[1] * u + h[1], o[2] + out[2] * i * c + N[2] * u, a / ln, b / ln, d / ln, run, (i + 1) * c);
        }
      }
      for (Id k = 0; k < n; ++k)
        for (Id w = 0; w < 2; ++w) {
          const Id a = first + k * 3 + w;
          quad(a, a + 3, a + 4, a + 1);
        }
    }
  }

  // ---------------------------------------------------------------- prism
  void prism(const Part& p, int level) {
    // Copies of one part mostly share their outline: it is worked out again only when it is another one.
    bool again = level == last_level_ && same(p.points, last_points_) && p.holes.size() == last_holes_.size();
    for (std::size_t k = 0; again && k < p.holes.size(); ++k) again = same(p.holes[k], last_holes_[k]);
    if (!again) {
      last_points_ = p.points;
      last_holes_ = p.holes;
      last_level_ = level;
      last_ease_ = -1;
      if (rings_.size() < 1 + p.holes.size()) rings_.resize(1 + p.holes.size());
      flat(p.points, level, true, rings_[0]);
      for (std::size_t k = 0; k < p.holes.size(); ++k) {  // a hole runs the other way round, and so do its bows
        const std::span<const Row> hole = p.holes[k];
        const std::size_t n = hole.size();
        turned_.clear();
        for (std::size_t q = 0; q < n; ++q) {
          const Row& at = hole[n - 1 - q];
          turned_.push_back({at[0], at[1], at[2], -hole[(2 * n - 2 - q) % n][3]});
        }
        flat(turned_, level, true, rings_[k + 1]);
      }
      constexpr double far = std::numeric_limits<double>::infinity();
      double lx = far, hx = -far, ly = far, hy = -far;
      for (const Lined& q : rings_[0]) {
        lx = std::min(lx, q.x);
        hx = std::max(hx, q.x);
        ly = std::min(ly, q.y);
        hy = std::max(hy, q.y);
      }
      wide_ = hx - lx;
      high_ = hy - ly;
    }
    const std::span<const std::vector<Lined>> rings(rings_.data(), 1 + p.holes.size());
    std::size_t points = 0;
    for (const std::vector<Lined>& r : rings) points += r.size();
    if (rings_[0].size() < 2) return;  // nothing is left of it
    const double deep = p.size[0], z = deep / 2;
    const int grain = grain_of(p, wide_, high_, deep);
    const double e = level == 0 && p.round > 0 ? std::min({p.round, z * 0.9, wide_ * 0.4, high_ * 0.4}) : 0;
    if (e != last_ease_) {
      last_ease_ = e;
      cutter_.clear();
      inset_.clear();
      for (std::size_t w = 0; w < rings.size(); ++w) {
        if (w) cutter_.starts.push_back(cutter_.all.size());
        for (const Lined& q : rings[w]) {
          cutter_.all.push_back({q.x, q.y});
          const double d = std::max(0.3, 1 + q.in_x * q.out_x + q.in_y * q.out_y);
          inset_.push_back(e == 0 ? Flat2{q.x, q.y} : Flat2{q.x - e * (q.in_x + q.out_x) / d, q.y - e * (q.in_y + q.out_y) / d});
        }
      }
      cutter_.cut();  // as drawn, not as eased: a corner rounder than its edge is soft would fold over
    }
    const std::vector<Flat2>& inset = inset_;
    open(p.material, points * (e != 0 ? 14 : 6), cutter_.out.size() * 6 + points * (e != 0 ? 18 : 6));
    for (const int way : {1, -1}) {
      const Id first = next_;
      for (const Flat2& q : inset) vertex(q.x, q.y, way * z, 0, 0, way, grain == 1 ? q.y : q.x, grain == 1 ? q.x : q.y);
      for (const auto& [a, b, c] : cutter_.out) {
        if (way > 0) tri(first + a, first + b, first + c);
        else tri(first + a, first + c, first + b);
      }
    }
    const auto put = [&](double x, double y, double zz, double nx, double ny, double nz, double s) { vertex(x, y, zz, nx, ny, nz, grain == 2 ? zz : s, grain == 2 ? s : zz); };
    const double o = z - e;
    const Flat2* in = inset.data();
    for (const std::vector<Lined>& r : rings) {
      const std::size_t n = r.size();
      double run = 0;
      for (std::size_t k = 0; k < n; ++k) {
        const std::size_t next = k + 1 < n ? k + 1 : 0;
        const Lined &a = r[k], &b = r[next];
        const double to = run + length(b.x - a.x, b.y - a.y);
        put(a.x, a.y, -o, a.out_x, a.out_y, 0, run);
        put(b.x, b.y, -o, b.in_x, b.in_y, 0, to);
        put(b.x, b.y, o, b.in_x, b.in_y, 0, to);
        put(a.x, a.y, o, a.out_x, a.out_y, 0, run);
        fan();
        if (e != 0) {
          const Flat2 ia = in[k], ib = in[next];
          put(a.x, a.y, o, a.out_x, a.out_y, 0, run);
          put(b.x, b.y, o, b.in_x, b.in_y, 0, to);
          put(ib.x, ib.y, z, 0, 0, 1, to);
          put(ia.x, ia.y, z, 0, 0, 1, run);
          fan();
          put(ia.x, ia.y, -z, 0, 0, -1, run);
          put(ib.x, ib.y, -z, 0, 0, -1, to);
          put(b.x, b.y, -o, b.in_x, b.in_y, 0, to);
          put(a.x, a.y, -o, a.out_x, a.out_y, 0, run);
          fan();
        }
        run = to;
      }
      in += n;
    }
  }

  // ---------------------------------------------------------------- lathe
  void lathe(const Part& p, int level) {
    flat(p.points, level, false, line_);
    const std::size_t many = line_.size();
    if (many < 2) return;
    const double turn = p.sweep;
    const int n = lathe_sides(p, line_, level);
    const std::size_t N = static_cast<std::size_t>(n);
    constexpr double far = std::numeric_limits<double>::infinity();
    double wide = -far, low = far, high = -far;
    for (const Lined& q : line_) {
      wide = std::max(wide, q.x);
      low = std::min(low, q.y);
      high = std::max(high, q.y);
    }
    const bool along = p.grain != Grain::none ? p.grain == Grain::y : turn >= 360 && high - low > 2 * wide;
    arc_.clear();
    for (std::size_t k = 0; k <= N; ++k) {
      const double t = static_cast<double>(k) / n * turn * kRad;
      arc_.push_back({t * wide, std::cos(t), -std::sin(t)});
    }
    open(p.material, 2 * (many - 1) * (N + 1) + 2 * many, 6 * (many - 1) * N + 6 * many);
    double run = 0;
    const double o = p.oval;  // drawn wider or narrower across: an egg, a bath tub
    const auto put = [&](double x, double y, double z, double nx, double ny, double nz, double u, double v) -> void {
      if (o == 1) {
        vertex(x, y, z, nx, ny, nz, u, v);
        return;
      }
      const double l = std::max(length(nx / o, ny, nz), 1e-12);
      vertex(x * o, y, z, nx / o / l, ny / l, nz / l, u, v);
    };
    for (std::size_t q = 0; q + 1 < many; ++q) {
      const Lined &a = line_[q], &b = line_[q + 1];
      const double to = run + length(b.x - a.x, b.y - a.y);
      const Id first = next_;
      for (const auto& [round, c, s] : arc_) {
        put(a.x * c, a.y, a.x * s, a.out_x * c, a.out_y, a.out_x * s, along ? run : round, along ? round : run);
        put(b.x * c, b.y, b.x * s, b.in_x * c, b.in_y, b.in_x * s, along ? to : round, along ? round : to);
      }
      for (Id k = 0; k < N; ++k) {  // on the axis a face has but three corners
        const Id i = first + k * 2;
        if (a.x > 1e-7) tri(i, i + 2, i + 1);
        if (b.x > 1e-7) tri(i + 1, i + 2, i + 3);
      }
      run = to;
    }
    if (turn < 360) {  // the two cuts
      const bool closed = length(line_[0].x - line_[many - 1].x, line_[0].y - line_[many - 1].y) < 1e-7;
      section_.clear();
      for (std::size_t k = 0; k < many - (closed ? 1 : 0); ++k) section_.all.push_back({line_[k].x, line_[k].y});
      section_.cut();
      for (const int way : {1, -1}) {
        const double t = way > 0 ? 0 : turn * kRad, c = std::cos(t), s = -std::sin(t);
        const Id first = next_;
        for (const Flat2& q : section_.all) put(q.x * c, q.y, q.x * s, -s * way, 0, c * way, q.x, q.y);
        for (const auto& [i, j, k] : section_.out) {
          if (way > 0) tri(first + i, first + j, first + k);
          else tri(first + i, first + k, first + j);
        }
      }
    }
  }

  // ---------------------------------------------------------------- skin
  /// A body through rings: every point looks out along the cross of the two ways over the surface.
  void skin(const Part& p, int level) {
    const int n = skinned(p, level, skin_rows_);
    if (!n) return;
    const std::size_t N = static_cast<std::size_t>(n), many = skin_rows_.size();
    const int folds = skin_folds(p);
    const bool level_grain = p.grain == Grain::x;
    skin_at_.resize(many * N);
    double round = 0;
    for (std::size_t r = 0; r < many; ++r) {
      const SkinRow& w = skin_rows_[r];
      round = std::max(round, (w.x + (w.z + w.y) / 2) / 2);
      for (std::size_t i = 0; i < N; ++i) skin_at_[r * N + i] = on_skin(p, w, static_cast<double>(i) / n * 2 * std::numbers::pi, folds);
    }
    open(p.material, many * (N + 1) + 2 * (N + 1), 6 * (many - 1) * N + 6 * N);
    const Id first = next_;
    for (std::size_t r = 0; r < many; ++r)
      for (std::size_t i = 0; i <= N; ++i) {
        const std::size_t k = i % N;
        const Vec &a = skin_at_[std::min(many - 1, r + 1) * N + k], &b = skin_at_[(r ? r - 1 : 0) * N + k], &c = skin_at_[r * N + (k + 1) % N], &d = skin_at_[r * N + (k + N - 1) % N];
        const double s0 = a[0] - b[0], s1 = a[1] - b[1], s2 = a[2] - b[2], t0 = c[0] - d[0], t1 = c[1] - d[1], t2 = c[2] - d[2];
        Vec out = {s1 * t2 - s2 * t1, s2 * t0 - s0 * t2, s0 * t1 - s1 * t0};
        const SkinRow& w = skin_rows_[r];
        if (const double l = length(out[0], out[1], out[2]); l > 1e-14) out = {out[0] / l, out[1] / l, out[2] / l};
        else {
          const double t = static_cast<double>(k) / n * 2 * std::numbers::pi, e = std::cos(t), f = std::sin(t);
          out = {w.a[0] * e + w.f[0] * f, w.a[1] * e + w.f[1] * f, w.a[2] * e + w.f[2] * f};
        }
        const double u = w.run, v = static_cast<double>(i) / n * 2 * std::numbers::pi * round;
        vertex(skin_at_[r * N + k], out, level_grain ? v : u, level_grain ? u : v);
      }
    const Id wide = static_cast<Id>(N + 1);
    for (Id r = 0; r + 1 < many; ++r)
      for (Id i = 0; i < N; ++i) {
        const Id k = first + r * wide + i;
        quad(k, k + wide, k + wide + 1, k + 1);
      }
    for (const bool top : {false, true}) {  // round their middle: a line with folds is no plain polygon
      if (hides(p, static_cast<std::size_t>(top ? Side::top : Side::bottom))) continue;
      const std::size_t r = top ? many - 1 : 0;
      const SkinRow& w = skin_rows_[r];
      const double way = top ? 1 : -1;
      const Vec look = {w.way[0] * way, w.way[1] * way, w.way[2] * way};
      const Id c = next_;
      for (std::size_t i = 0; i < N; ++i) {
        const double t = static_cast<double>(i) / n * 2 * std::numbers::pi;
        vertex(skin_at_[r * N + i], look, w.x * std::cos(t), w.z * std::sin(t));
      }
      vertex(w.o, look, 0, 0);
      const Id all = static_cast<Id>(N);
      for (Id i = 0; i < all; ++i) {
        if (top) tri(c + all, c + (i + 1) % all, c + i);
        else tri(c + all, c + i, c + (i + 1) % all);
      }
    }
  }
  std::vector<SkinRow> skin_rows_;
  std::vector<Vec> skin_at_;

  // ---------------------------------------------------------------- shell
  /// A surface through a net of points: its front, its back a thickness behind it, and the rims between them. The texture is measured from the
  /// middle of each row, and up each column, unless `points` say where it lies.
  void shell(const Part& p, int level) {
    if (!shelled(p, level, net_)) return;
    const std::size_t R = net_.rows, C = net_.wide, all = R * C, middle = C >> 1;
    const double thick = p.size[0];
    const bool turned = p.grain == Grain::y;
    const std::vector<Vec>&P = net_.at, &N = net_.normal;
    const auto far = [&](std::size_t a, std::size_t b) { return length(P[a][0] - P[b][0], P[a][1] - P[b][1], P[a][2] - P[b][2]); };
    net_u_.assign(all, 0);
    net_v_.assign(all, 0);
    for (std::size_t r = 0; r < R; ++r) {
      const std::size_t o = r * C;
      for (std::size_t c = middle + 1; c < C; ++c) net_u_[o + c] = net_u_[o + c - 1] + far(o + c, o + c - 1);
      for (std::size_t c = middle; c-- > 0;) net_u_[o + c] = net_u_[o + c + 1] - far(o + c, o + c + 1);
      for (std::size_t c = 0; r && c < C; ++c) net_v_[o + c] = net_v_[o - C + c] + far(o + c, o - C + c);
    }
    if (net_.around) {  // rings of any size carry the picture as often: it is drawn together, never askew
      double sum = 0;
      for (std::size_t r = 0; r < R; ++r) sum += net_u_[r * C + C - 1] - net_u_[r * C];
      sum /= static_cast<double>(R);
      for (std::size_t r = 0; r < R; ++r) {
        const std::size_t o = r * C;
        const double run = net_u_[o + C - 1] - net_u_[o];
        for (std::size_t c = 0; c < C; ++c)
          net_u_[o + c] = run > 1e-9 ? net_u_[o + c] / run * sum : (static_cast<double>(c) - static_cast<double>(middle)) / static_cast<double>(C - 1) * sum;
      }
    }
    if (p.grain == Grain::z)  // laid on from in front: rock, earth, snow
      for (std::size_t k = 0; k < all; ++k) {
        net_u_[k] = P[k][0];
        net_v_[k] = P[k][1];
      }
    open(p.material, 2 * (p.flat ? 4 * (R - 1) * (C - 1) : all) + 4 * (R + C), 12 * (R - 1) * (C - 1) + 12 * (R + C));
    const auto put = [&](std::size_t k, double back, const Vec& n, double way, double u, double v) {
      vertex(Vec{P[k][0] - N[k][0] * back, P[k][1] - N[k][1] * back, P[k][2] - N[k][2] * back}, Vec{n[0] * way, n[1] * way, n[2] * way}, turned ? v : u, turned ? u : v);
    };
    const auto face = [&](std::size_t k, double back, const Vec& n, double way) {
      if (net_.laid.empty()) put(k, back, n, way, net_u_[k], net_v_[k]);
      else vertex(Vec{P[k][0] - N[k][0] * back, P[k][1] - N[k][1] * back, P[k][2] - N[k][2] * back}, Vec{n[0] * way, n[1] * way, n[2] * way}, net_.laid[k][0], net_.laid[k][1]);
    };
    const auto same = [&](std::size_t a, std::size_t b) { return P[a][0] == P[b][0] && P[a][1] == P[b][1] && P[a][2] == P[b][2]; };
    const auto lay = [&](bool front, Id a, Id b, Id c, Id d, std::size_t k) {  // where corners meet in one point there is nothing to see
      if (same(k, k + C + 1)) return;
      const bool lower = !(same(k, k + 1) || same(k + 1, k + C + 1)), upper = !(same(k, k + C) || same(k + C, k + C + 1));
      if (front && lower) tri(a, b, c);
      if (upper) front ? tri(a, c, d) : tri(a, d, c);
      if (!front && lower) tri(a, c, b);
    };
    for (const bool front : {true, false}) {
      if (hides(p, static_cast<std::size_t>(front ? Side::front : Side::back))) continue;
      const double back = front ? 0 : thick, way = front ? 1 : -1;
      const Id first = next_, wide = static_cast<Id>(C);
      if (!p.flat)
        for (std::size_t k = 0; k < all; ++k) face(k, back, N[k], way);
      for (std::size_t r = 0; r + 1 < R; ++r)
        for (std::size_t c = 0; c + 1 < C; ++c) {
          const std::size_t k = r * C + c;
          if (!p.flat) {
            const Id i = first + static_cast<Id>(k);
            lay(front, i, i + 1, i + wide + 1, i + wide, k);
            continue;
          }
          const std::size_t q[4] = {k, k + 1, k + C + 1, k + C};
          Vec at[4], n{};
          for (std::size_t i = 0; i < 4; ++i)
            for (std::size_t w = 0; w < 3; ++w) at[i][w] = P[q[i]][w] - N[q[i]][w] * back;
          n = across({at[2][0] - at[0][0], at[2][1] - at[0][1], at[2][2] - at[0][2]}, {at[3][0] - at[1][0], at[3][1] - at[1][1], at[3][2] - at[1][2]});
          n = length(n[0], n[1], n[2]) > 1e-14 ? unit(n) : N[k];
          const Id i = next_;
          for (const std::size_t j : q) face(j, back, n, way);
          lay(front, i, i + 1, i + 2, i + 3, k);
        }
    }
    struct Rim { Side side; std::size_t from, step, many; const std::vector<Vec>* way; double out; bool shut; };
    for (const Rim& rim : {Rim{Side::bottom, 0, 1, C, &net_.up, -1, net_.along}, Rim{Side::right, C - 1, C, R, &net_.over, 1, net_.around},
                           Rim{Side::top, (R - 1) * C, 1, C, &net_.up, 1, net_.along}, Rim{Side::left, 0, C, R, &net_.over, -1, net_.around}}) {
      if (rim.shut || hides(p, static_cast<std::size_t>(rim.side))) continue;
      const Id first = next_;
      const bool on = rim.side == Side::bottom || rim.side == Side::right;
      const std::vector<double>& along = rim.step == 1 ? net_u_ : net_v_;
      for (std::size_t j = 0; j < rim.many; ++j) {
        const std::size_t k = rim.from + rim.step * j;
        const Vec &n = N[k], &w = (*rim.way)[k];
        const double d = w[0] * n[0] + w[1] * n[1] + w[2] * n[2];
        const Vec f = unit({w[0] - n[0] * d, w[1] - n[1] * d, w[2] - n[2] * d});
        put(k, 0, f, rim.out, along[k], 0);
        put(k, thick, f, rim.out, along[k], -thick);
      }
      for (std::size_t j = 0; j + 1 < rim.many; ++j) {
        const Id i = first + static_cast<Id>(2 * j);
        if (on) quad(i, i + 1, i + 3, i + 2);
        else quad(i, i + 2, i + 3, i + 1);
      }
    }
  }
  Net net_;
  std::vector<double> net_u_, net_v_;

  // ---------------------------------------------------------------- tube
  struct Way { Vec d; double l; };  // a straight of a path: its way and its length

  /// The path with its corners bent, and its straights.
  bool walk(const Part& p, int level) {
    if (!bent(p.path, p.bend, level, path_)) return wrong("a path has two points in one place");
    closed_ = ring(path_);
    // Two bends may use up a whole straight and meet in one point: a stretch of no length goes the way of its neighbour. Its own would be
    // but the noise of the last decimal, or none at all.
    ways_.clear();
    std::size_t first = 0;
    for (std::size_t k = 0; k + 1 < path_.size(); ++k) {
      const Vec d = {path_[k + 1][0] - path_[k][0], path_[k + 1][1] - path_[k][1], path_[k + 1][2] - path_[k][2]};
      const double l = length(d[0], d[1], d[2]);
      if (l > kNowhere) ways_.push_back({{d[0] / l, d[1] / l, d[2] / l}, l});
      else ways_.push_back({k > first ? ways_[k - 1].d : Vec{0, 1, 0}, 0});
      if (k == first && !(ways_[k].l > 0)) ++first;
    }
    if (first < ways_.size())  // before the first true straight there is only the one that follows
      for (std::size_t k = 0; k < first; ++k) ways_[k].d = ways_[first].d;
    side_ = unit(across(ways_[0].d, std::fabs(ways_[0].d[1]) > 0.95 ? Vec{0, 0, 1} : Vec{0, 1, 0}));
    return true;
  }
  /// Carries the side of the last straight on to straight `k` with no more twist than the corner gives.
  void carry(std::size_t k) {
    if (k == 0) return;
    const Vec &b = ways_[k - 1].d, &d = ways_[k].d, axis = across(b, d);
    const double s = length(axis[0], axis[1], axis[2]), c = dot(b, d);
    if (!(s > 1e-6)) return;
    const Vec u = {axis[0] / s, axis[1] / s, axis[2] / s}, w = across(u, side_);
    const double g = dot(u, side_) * (1 - c);
    side_ = unit({side_[0] * c + w[0] * s + u[0] * g, side_[1] * c + w[1] * s + u[1] * g, side_[2] * c + w[2] * s + u[2] * g});
  }
  struct Joint { bool is = false, smooth = false; double along = 0; Vec plane{}; };
  /// Where two straights meet, seen from straight `of`: the plane that halves their corner. The two ends of an open path have none, nor
  /// has a path that turns straight back.
  Joint joint(std::size_t k, std::size_t of) const {
    const std::size_t segs = ways_.size();
    if (!closed_ && (k == 0 || k == segs)) return {};
    const Vec &a = ways_[(k + segs - 1) % segs].d, &b = ways_[k % segs].d, plane = unit({a[0] + b[0], a[1] + b[1], a[2] + b[2]});
    const double along = dot(ways_[of].d, plane);
    return {along != 0, dot(a, b) > 0.8, along, plane};
  }
  /// Moves `o` along the straight `d` until it lies in the joint's plane.
  static void mitre(Vec& o, const Vec& d, const Joint& j) {
    const double f = dot(o, j.plane) / j.along;
    for (std::size_t z = 0; z < 3; ++z) o[z] -= d[z] * f;
  }

  /// An outline (side, up) drawn along a path, mitred at its corners: mouldings, casings, gutters.
  bool sweep(const Part& p, int level) {
    if (!walk(p, level)) return false;
    flat(p.points, level, true, line_);
    const std::size_t n = line_.size(), segs = ways_.size();
    if (n < 2) return true;
    open(p.material, 4 * segs * n + 2 * n, 6 * segs * n + 6 * n);
    double run = 0;
    for (std::size_t k = 0; k < segs; ++k) {
      carry(k);
      const Vec d = ways_[k].d, up = across(side_, d);
      const std::array<Joint, 2> joints = {joint(k, k), joint(k + 1, k)};
      const auto spot = [&](std::size_t end, double x, double y) {
        Vec o = mix(side_, x, up, y);
        if (joints[end].is) mitre(o, d, joints[end]);
        const Vec& q = path_[k + end];
        return Vec{q[0] + o[0], q[1] + o[1], q[2] + o[2]};
      };
      spots_[0].clear();
      spots_[1].clear();
      for (std::size_t end = 0; end < 2; ++end)
        for (const Lined& q : line_) spots_[end].push_back(spot(end, q.x, q.y));
      double around = 0;
      for (std::size_t w = 0; w < n; ++w) {
        const std::size_t next = w + 1 < n ? w + 1 : 0;
        const Lined &a = line_[w], &b = line_[next];
        const double l = length(b.x - a.x, b.y - a.y);
        const Vec na = mix(side_, a.out_x, up, a.out_y), nb = mix(side_, b.in_x, up, b.in_y);
        const Id i = next_;
        for (std::size_t end = 0; end < 2; ++end) {
          const double u = run + (end ? ways_[k].l : 0);
          vertex(spots_[end][w], na, u, around);
          vertex(spots_[end][next], nb, u, around + l);
        }
        quad(i, i + 2, i + 3, i + 1);
        around += l;
      }
      if (!closed_)
        for (std::size_t end = 0; end < 2; ++end)
          if (end ? k + 1 == segs : k == 0) caps_[end] = spots_[end];
      run += ways_[k].l;
    }
    if (closed_) return true;
    section_.clear();
    for (const Lined& q : line_) section_.all.push_back({q.x, q.y});
    section_.cut();
    for (std::size_t end = 0; end < 2; ++end) {
      const double way = end ? 1 : -1;
      const Vec& d = end ? ways_.back().d : ways_.front().d;
      const Id first = next_;
      for (std::size_t k = 0; k < n; ++k) vertex(caps_[end][k], {d[0] * way, d[1] * way, d[2] * way}, line_[k].x, line_[k].y);
      for (const auto& [a, b, c] : section_.out) {
        if (end) tri(first + a, first + c, first + b);
        else tri(first + a, first + b, first + c);
      }
    }
    return true;
  }

  bool tube(const Part& p, int level) {
    if (!walk(p, level)) return false;
    const int n = tube_sides(p, level);
    const std::size_t N = static_cast<std::size_t>(n), segs = ways_.size();
    const double r = p.given & kRadius ? p.radius : 0.01;
    struct Point { double x, y, nx, ny; };  // across (side, up), with its normal
    std::array<Point, 17> section{};
    if (p.section == Section::round) {
      const std::vector<Spot>& round = circle(n);
      for (std::size_t k = 0; k < N; ++k) section[k] = {round[k].c * r, round[k].s * r, round[k].c, round[k].s};
    } else {
      const double w = r, t = p.section == Section::flat ? (p.given & kThick ? p.thick : r) / 2 : r;
      if (n == 4) {
        constexpr int corner[4][2] = {{1, -1}, {1, 1}, {-1, 1}, {-1, -1}};
        for (std::size_t k = 0; k < 4; ++k) section[k] = {corner[k][0] * w, corner[k][1] * t, corner[k][0] * 0.707, corner[k][1] * 0.707};
      } else {
        const double e = std::min(w, t) * 0.25;
        section = {{{w, -t + e, 1, 0}, {w, t - e, 1, 0}, {w - e, t, 0, 1}, {-w + e, t, 0, 1}, {-w, t - e, -1, 0}, {-w, -t + e, -1, 0}, {-w + e, -t, 0, -1}, {w - e, -t, 0, -1}}};
      }
    }
    double around = 0;
    for (std::size_t k = 0; k < N; ++k) {
      const Point &a = section[k], &b = section[(k + 1) % N];
      around += length(a.x - b.x, a.y - b.y);
    }
    section[N] = section[0];
    open(p.material, 2 * segs * (N + 1) + 2 * N, 6 * segs * N + 6 * N);
    struct Cap { Vec at{}, d{}; std::array<Vec, 16> list{}; };
    std::array<Cap, 2> caps;
    double run = 0;
    const Id w1 = static_cast<Id>(N) + 1;
    for (std::size_t k = 0; k < segs; ++k) {
      carry(k);
      const Vec d = ways_[k].d, up = across(side_, d);
      const Id first = next_;
      for (std::size_t end = 0; end < 2; ++end) {
        const Vec& q = path_[k + end];
        const Joint j = joint(k + end, k);
        const bool cap = !closed_ && (end ? k + 1 == segs : k == 0);
        const double u = run + (end ? ways_[k].l : 0);
        for (std::size_t w = 0; w <= N; ++w) {
          const Point& c = section[w];
          Vec o = mix(side_, c.x, up, c.y), normal = mix(side_, c.nx, up, c.ny);
          if (j.is) {
            mitre(o, d, j);
            if (j.smooth) {
              const double g = dot(normal, j.plane);
              normal = unit({normal[0] - j.plane[0] * g, normal[1] - j.plane[1] * g, normal[2] - j.plane[2] * g});
            }
          }
          vertex(q[0] + o[0], q[1] + o[1], q[2] + o[2], normal[0], normal[1], normal[2], u, static_cast<double>(w) / n * around);
          if (cap && w < N) caps[end].list[w] = o;
        }
        if (cap) { caps[end].at = q; caps[end].d = d; }
      }
      for (Id w = 0; w + 1 < w1; ++w) {
        const Id a = first + w, b = a + w1;
        quad(a, b, b + 1, a + 1);
      }
      run += ways_[k].l;
    }
    if (closed_) return true;
    for (std::size_t end = 0; end < 2; ++end) {
      const Cap& c = caps[end];
      const double way = end ? 1 : -1;
      const Id first = next_;
      for (std::size_t k = 0; k < N; ++k) {
        const Vec& o = c.list[k];
        vertex(c.at[0] + o[0], c.at[1] + o[1], c.at[2] + o[2], c.d[0] * way, c.d[1] * way, c.d[2] * way, o[0], o[1] + o[2]);
      }
      for (Id w = 1; w + 1 < N; ++w) {
        if (end) tri(first, first + w + 1, first + w);
        else tri(first, first + w, first + w + 1);
      }
    }
    return true;
  }

  // ---------------------------------------------------------------- sheet, card
  void sheet(const Part& p, int level) {
    const Row &a = p.points[0], &b = p.points[1], &c = p.points[2], &d = p.points[3];
    const Id n = p.flat ? 1 : level == 0 ? 6 : level == 1 ? 2 : 1;
    const double sag = level < 2 ? p.sag : 0, thick = p.given & kThick ? p.thick : p.size[0];
    const double lu = length(b[0] - a[0], b[1] - a[1], b[2] - a[2]), lv = length(d[0] - a[0], d[1] - a[1], d[2] - a[2]);
    const auto at = [&](double s, double t) {
      Vec q{};
      for (std::size_t k = 0; k < 3; ++k) q[k] = (a[k] * (1 - s) + b[k] * s) * (1 - t) + (d[k] * (1 - s) + c[k] * s) * t;
      q[1] -= sag * 16 * s * (1 - s) * t * (1 - t);
      return q;
    };
    // The sheet as a whole: what a corner looks to where two corners are one, and it has no two ways of its own.
    const Vec sheet_wide = across({d[0] - b[0], d[1] - b[1], d[2] - b[2]}, {c[0] - a[0], c[1] - a[1], c[2] - a[2]});
    struct Knot { Vec q, n; double u, v; };
    std::array<Knot, 49> grid;
    std::size_t many = 0;
    for (Id j = 0; j <= n; ++j)
      for (Id i = 0; i <= n; ++i) {
        const double s = static_cast<double>(i) / n, t = static_cast<double>(j) / n, e = 1e-3;
        const Vec q = at(s, t), u = at(s + e, t), w = at(s, t + e);
        const Vec own = across({w[0] - q[0], w[1] - q[1], w[2] - q[2]}, {u[0] - q[0], u[1] - q[1], u[2] - q[2]});
        grid[many++] = {q, unit(length(own[0], own[1], own[2]) > 1e-14 ? own : sheet_wide), s * lu, t * lv};
      }
    open(p.material, 2 * many + 16 * n, 12 * n * n + 24 * n);
    const auto put = [&](const Knot& k, double way, const Vec& normal, double u, double v) {
      vertex(k.q[0] + k.n[0] * way * thick / 2, k.q[1] + k.n[1] * way * thick / 2, k.q[2] + k.n[2] * way * thick / 2, normal[0], normal[1], normal[2], u, v);
    };
    for (const int way : {1, -1}) {
      if (way < 0 && level == 2) break;
      const Id first = next_;
      for (std::size_t k = 0; k < many; ++k) put(grid[k], way, {grid[k].n[0] * way, grid[k].n[1] * way, grid[k].n[2] * way}, grid[k].u, grid[k].v);
      for (Id j = 0; j < n; ++j)
        for (Id i = 0; i < n; ++i) {
          const Id k = first + j * (n + 1) + i;
          if (way > 0) quad(k, k + n + 1, k + n + 2, k + 1);
          else quad(k, k + 1, k + n + 2, k + n + 1);
        }
    }
    if (level != 0) return;
    const int w = static_cast<int>(n), rims[4][2] = {{0, 1}, {w, w + 1}, {(w + 1) * (w + 1) - 1, -1}, {w * (w + 1), -(w + 1)}};
    for (const auto& [from, step] : rims)
      for (int k = 0; k < w; ++k) {
        const Knot &g = grid[static_cast<std::size_t>(from + step * k)], &h = grid[static_cast<std::size_t>(from + step * (k + 1))];
        Vec along = {h.q[0] - g.q[0], h.q[1] - g.q[1], h.q[2] - g.q[2]};
        if (!(length(along[0], along[1], along[2]) > kNowhere)) along = {g.n[1] == 0 ? 1e-3 : -g.n[1], g.n[0], 0};  // an edge of no length: any way within the sheet
        const Vec o = unit(across(along, g.n)), out = {-o[0], -o[1], -o[2]};
        const Id i = next_;
        const double du = step == 1 || step == -1 ? 0 : thick / 2, dv = thick / 2 - du;  // the texture goes across the edge as well as along it
        put(g, 1, out, g.u + du, g.v + dv);
        put(g, -1, out, g.u - du, g.v - dv);
        put(h, -1, out, h.u - du, h.v - dv);
        put(h, 1, out, h.u + du, h.v + dv);
        quad(i, i + 3, i + 2, i + 1);
      }
  }

  void card(const Part& p) {
    const double w = p.size[0], h = p.size[1];
    ou_ = ov_ = 0;  // its picture is laid on it once
    open(p.material, 4, 6);
    constexpr int corner[4][2] = {{-1, 0}, {1, 0}, {1, 1}, {-1, 1}};
    for (const auto& [x, y] : corner) vertex(x * w / 2, y * h, 0, 0, 0, 1, (x + 1) / 2.0, y);
    fan();
  }

  const Built* built_ = nullptr;
  std::string wrong_;
  std::vector<Key> keys_;
  Key key_;

  // The bucket being filled, and where its next numbers go.
  Bucket* to_ = nullptr;
  float *position_ = nullptr, *normal_ = nullptr, *uv_ = nullptr;
  Id *index_ = nullptr, *index_from_ = nullptr;
  Id first_ = 0, next_ = 0;

  // The part whose copies come next: its vertices before they are turned and moved, eight numbers each, and its indices from nought.
  const Part* recorded_ = nullptr;
  Buffer<double> raw_;
  Buffer<Id> raw_index_;
  double* raw_at_ = nullptr;
  Span now_;
  std::vector<std::uint32_t> moved_;

  bool turns_ = false, joined_ = false, open_joined_ = false;  // `open_`: of the part whose bucket is open
  int open_along_ = 0;
  int along_ = 0;
  std::array<double, 9> m_{};
  Vec at_{};
  double ou_ = 0, ov_ = 0;

  std::array<std::array<Spot, 5>, 5> quarter_{};
  std::array<std::vector<Spot>, 49> circles_;
  Powers powers_;

  // Memory for one part's sums.
  std::vector<Lined> line_;
  std::vector<Vec> path_;
  std::vector<Way> ways_;
  std::vector<Spot> arc_;
  std::array<std::vector<Vec>, 2> spots_, caps_;
  std::vector<Row> turned_;
  Cutter section_;
  Vec side_{};
  bool closed_ = false;

  // The last prism's outline.
  std::span<const Row> last_points_;
  std::span<const std::span<const Row>> last_holes_;
  int last_level_ = -1;
  double last_ease_ = -1, wide_ = 0, high_ = 0;
  std::vector<std::vector<Lined>> rings_;
  std::vector<Flat2> inset_;  // the outline drawn in by the ease of its edge
  Cutter cutter_;
};

Mesh::Mesh() : maker_(std::make_unique<Maker>()) {}
Mesh::~Mesh() = default;
Mesh::Mesh(Mesh&&) noexcept = default;
Mesh& Mesh::operator=(Mesh&&) noexcept = default;

Fault Mesh::make(const Built& built, int level, std::span<const Each> each) { return make(built, built.parts, level, each); }
Fault Mesh::make(const Built& built, std::span<const Part> parts, int level, std::span<const Each> each) {
  if (!maker_) maker_ = std::make_unique<Maker>();  // it was moved from
  return maker_->make(built, parts, level, each);
}
std::span<const Bucket> Mesh::buckets() const {
  if (!maker_) return {};
  return {maker_->buckets.data(), maker_->used};
}
std::span<const Span> Mesh::spans() const {
  if (!maker_) return {};
  return maker_->spans;
}
std::size_t Mesh::triangles() const {
  std::size_t n = 0;
  for (const Bucket& b : buckets()) n += b.index.size() / 3;
  return n;
}
std::size_t Mesh::vertices() const {
  std::size_t n = 0;
  for (const Bucket& b : buckets()) n += b.position.size() / 3;
  return n;
}

}  // namespace city::objects::recipes
