// The interpreter of object recipes for the game's core: recipe.py in C++, the same numbers (reference/golden.json holds both to it).
// No library, no exceptions, nothing global that changes: a Recipe never changes once it is read, so any number of threads may build
// from the same one at once, each into its own Built.
#pragma once
#include <array>
#include <cstdint>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

namespace city::objects::recipes {

using Vec = std::array<double, 3>;
using Row = std::array<double, 4>;  // a point of an outline: x, y, round, bow. A sheet's corner: x, y, z, nought

/// What went wrong, in words. Empty, and false, when all went well.
struct [[nodiscard]] Fault {
  std::string text;
  explicit operator bool() const { return !text.empty(); }
};

/// JSON as it is read. An object keeps its keys, in their order, beside its items.
struct Json {
  enum class Kind : std::uint8_t { none, truth, number, text, list, object };
  Kind kind = Kind::none;
  bool truth = false;
  double number = 0;
  std::string text;
  std::vector<Json> items;
  std::vector<std::string> keys;

  static Fault read(std::string_view source, Json& out);
  const Json* find(std::string_view key) const;  // nullptr when it is not an object or has no such key
};

// ---------------------------------------------------------------- what is asked

/// A parameter's chosen value: a number, a switch, or a name (a choice's option, a material).
struct Value {
  enum class Kind : std::uint8_t { number, truth, name };
  Kind kind = Kind::number;
  double number = 0;  // a switch: 1 or 0
  std::string name;

  Value(double v) : number(v) {}
  Value(int v) : number(v) {}
  Value(bool v) : kind(Kind::truth), number(v ? 1 : 0) {}
  Value(std::string_view v) : kind(Kind::name), name(v) {}
  Value(const std::string& v) : kind(Kind::name), name(v) {}
  Value(const char* v) : kind(Kind::name), name(v) {}
};

struct Choice {
  std::string id;
  Value value;
};

/// Everything a build starts from. What is not chosen keeps the recipe's own value; a choice the recipe does not know is ignored.
struct Ask {
  std::vector<Choice> chosen;
  std::int64_t seed = 0;
  std::optional<double> len, turn;  // what the place gives a run: the length between two corners, and a corner's degrees

  void choose(std::string_view id, Value value);  // takes the place of an earlier choice of the same id
};

enum class List : std::uint8_t { parts, corner, end };  // a run has its own parts for a corner and for an end

// ---------------------------------------------------------------- what is given back

enum class Shape : std::uint8_t { box, cyl, ball, puff, prism, lathe, tube, sheet, card, skin, shell };
enum class Side : std::uint8_t { left, right, bottom, top, back, front, none };
enum class Grain : std::uint8_t { none, x, y, z, other };
enum class Section : std::uint8_t { round, square, flat };
enum class Today : std::uint8_t { always, skip, only };
enum Given : std::uint32_t { kRadius = 1, kBend = 2, kSag = 4, kThick = 8, kSweep = 16, kTaper = 32, kBow = 64, kCrown = 128, kSeam = 256, kOval = 512, kFolds = 1024, kSquare = 2048, kCup = 4096, kSteps = 8192, kAround = 16384, kTwist = 32768, kAcross = 65536 };

/// A colour laid on a box's front, between four shares of its width and height: x0, y0, x1, y1.
struct Label {
  int material = 0;
  std::array<double, 4> at{};
};

/// A part with plain numbers. Its spans and pointers belong to the Built it stands in.
struct Part {
  int part = 0, copy = 0;
  int of = 0;  // how many copies, when it moves: copy i belongs to the moving thing floor(i * each / of)
  int material = 0;  // its place in Built::materials
  std::array<int, 2> levels{};
  Vec size{}, at{}, turn{};
  double round = 0;
  double radius = 0, bend = 0, sag = 0, thick = 0, sweep = 360, taper = 1, bow = 0, crown = 0, seam = 0, oval = 1;
  double folds = 0, square = 0, cup = 0, steps = 4, around = 0, twist = 0;  // of a skin
  double across = 0;  // of a shell: how many points of its path make a row
  std::span<const Row> points;
  std::span<const Vec> path;
  std::span<const std::span<const Row>> holes;
  std::span<const Side> hide;
  const Label* label = nullptr;
  const std::array<int, 6>* faces = nullptr;  // a material for each Side, or -1
  std::string_view moves, picture;  // empty when it has none
  std::uint32_t given = 0;  // which of radius ... across the recipe says (enum Given); the others hold what stands for "not said"
  Shape shape = Shape::box;
  Grain grain = Grain::none;
  Section section = Section::round;
  Today today = Today::always;
  bool joined = false, fit = false, flat = false;
};

struct Named {
  std::string_view name;
  double value = 0;
};

struct Moving {
  std::string_view id, kind;
  int index = 0, of = 1;
  Vec axis{}, at{};
  double open = 0, seconds = 0;
  std::optional<double> start, span, width, hold, brake, slow, drag, wet, pool;
  std::optional<bool> loop, level, sway, fall, apart;
  std::optional<std::string_view> on, with;  // rides on that one; runs whenever that one runs
  std::span<const Vec> path;
};

struct Light {
  Vec at{};
  double lumens = 0, kelvin = 0, cone = 360;
  Vec turn{};
  std::string_view moves;  // what it rides on: empty when it stays where it is
  int which = 0;           // and which copy of that
};

struct Anchor {
  std::string_view id, kind;
  Vec at{};
  double face = 0;
};

struct Fact {
  std::string_view id;
  double value = 0;
  std::string_view unit;
};

/// How many there are of a moving thing: what the mesher needs to share its copies out.
struct Each {
  std::string_view id;
  int count = 1;
};

/// A parameter as it was settled. `low`, `high` and `step` are nought for a choice, a switch and a material.
struct Setting {
  std::string_view id, type;
  double value = 0, low = 0, high = 0, step = 0;
  std::string_view material;  // of a material alone; it may point into the Ask
};

namespace detail {
struct Plan;  // a recipe compiled

/// Memory given out piece by piece and taken back all at once. What it gave stays where it is until `clear`, and the memory itself is
/// kept for the next turn, so that an object built again and again asks the system for nothing.
template <class T>
class Shelf {
 public:
  T* take(std::size_t n) {
    while (at_ < blocks_.size() && used_ + n > blocks_[at_].size) { ++at_; used_ = 0; }
    if (at_ == blocks_.size()) {
      const std::size_t size = n > 512 ? n : 512;
      blocks_.push_back({std::make_unique<T[]>(size), size});
      used_ = 0;
    }
    T* out = blocks_[at_].memory.get() + used_;
    used_ += n;
    return out;
  }
  void clear() { at_ = 0; used_ = 0; }

 private:
  struct Block { std::unique_ptr<T[]> memory; std::size_t size; };
  std::vector<Block> blocks_;
  std::size_t at_ = 0, used_ = 0;
};
}  // namespace detail

/// The parts of one object, and the memory they stand in. Keep one for each thread, or for each object being dragged, and build into it
/// again: after the first turn nothing is allocated. It holds on to its recipe, so it may outlive the Recipe it came from.
class Built {
 public:
  Built() = default;
  Built(Built&&) = default;
  Built& operator=(Built&&) = default;
  Built(const Built&) = delete;  // its parts point into its own memory
  Built& operator=(const Built&) = delete;

  std::vector<Part> parts;
  std::vector<std::string> materials;  // each name once; some may be used by no part

 private:
  friend class Recipe;
  std::shared_ptr<const detail::Plan> plan_;
  std::vector<double> registers_, wide_;
  std::vector<Setting> settings_;
  std::vector<int> material_of_;
  detail::Shelf<Row> rows_;
  detail::Shelf<Vec> vecs_;
  detail::Shelf<std::span<const Row>> spans_;
  detail::Shelf<Label> labels_;
  detail::Shelf<std::array<int, 6>> faces_;
};

/// All that is not a part. What repeats is written out one by one. The same rules of ownership as Built.
class Details {
 public:
  Details() = default;
  Details(Details&&) = default;
  Details& operator=(Details&&) = default;
  Details(const Details&) = delete;
  Details& operator=(const Details&) = delete;

  Vec box{};
  double below = 0;
  std::vector<Named> clear;
  std::optional<std::vector<Named>> cut;
  std::vector<Moving> moving;
  std::vector<Light> lights;
  std::vector<Anchor> anchors;
  std::vector<Fact> facts;
  std::vector<Each> each;  // for Mesh::make

 private:
  friend class Recipe;
  std::shared_ptr<const detail::Plan> plan_;
  std::vector<double> registers_;
  std::vector<Setting> settings_;
  detail::Shelf<Vec> vecs_;
};

/// A recipe, read and compiled once: while building no name is looked up. Copies share the same compiled recipe.
class Recipe {
 public:
  static Fault read(std::string_view json, Recipe& out);
  static Fault read(const Json& json, Recipe& out);

  std::string_view id() const;
  std::string_view place() const;

  /// Every parameter's value: the chosen one held to its limits and its step, else its own.
  Fault settle(const Ask& ask, std::vector<Setting>& out) const;
  /// The parts with their numbers. `today`: as the game draws it now, before it knows the new shapes.
  Fault build(const Ask& ask, Built& out, List which = List::parts, bool today = false) const;
  /// Every name a formula of the recipe may use, with its number. The names live as long as the Recipe.
  Fault named(const Ask& ask, std::vector<Named>& out) const;
  Fault details(const Ask& ask, Details& out) const;

 private:
  std::shared_ptr<const detail::Plan> plan_;
};

/// The number one formula says. For a formula that stands alone, such as a parameter's "when": it is read anew at each call.
Fault value(std::string_view formula, std::span<const Named> names, std::int64_t seed, double& out);

// ---------------------------------------------------------------- the sums shared with the mesher

double hashed(std::int64_t seed, std::int64_t k);  // 0 <= x < 1, from 32-bit whole numbers alone
double rounded(double x);  // a half goes up, below nought too

int sides(double radius, int level = 0);  // how many flat faces a round is drawn with
int ball_sides(double radius, int level);
int eased(double round);  // in how many steps a box's rounded edge is drawn
bool labelled(const Part& p);

/// A point of an outline made plain, with the normals of the edge that ends there and of the one that begins there.
struct Lined {
  double x = 0, y = 0, in_x = 0, in_y = 0, out_x = 0, out_y = 0;
};
/// An outline's points [x, y, round, bow] as plain points. Without `normals` those are left at nought, which is quicker.
void flat(std::span<const Row> points, int level, bool closed, std::vector<Lined>& out, bool normals = true);
int lathe_sides(const Part& p, std::span<const Lined> outline, int level);
int tube_sides(const Part& p, int level);

/// A row of a skin: its middle, the way across and the way to the front, half its width, how far it stands out in front and behind.
struct SkinRow {
  Vec o{}, a{}, f{}, way{};
  double x = 0, z = 0, y = 0, fold = 0, run = 0;
};
/// A smooth closed body through rings (recipe.py `skinned`): how many sides, or nought when it has no ring for each point of its path.
int skinned(const Part& p, int level, std::vector<SkinRow>& rows);
Vec on_skin(const Part& p, const SkinRow& row, double turn, int folds);  // the point at `turn` radians: 0 across, a quarter in front
int skin_folds(const Part& p);

/// A smooth surface through a net of points (recipe.py `shelled`), row after row: its points, normals, ways across and ways up.
struct Net {
  std::size_t rows = 0, wide = 0;
  bool around = false, along = false;  // whether a row goes round, and whether the rows do
  std::vector<Vec> at, normal, over, up;
  std::vector<Vec> laid;  // u and v in its picture, where the recipe says them; empty where they are measured
};
bool shelled(const Part& p, int level, Net& out);  // false when its path is no net of `across` points a row, or `points` do not match it

bool ring(std::span<const Vec> path);  // whether it ends where it begins
/// A tube's path with its corners bent. False when a bend stands between two points in one place.
[[nodiscard]] bool bent(std::span<const Vec> path, double bend, int level, std::vector<Vec>& out);

Vec turned(const Vec& v, const Vec& turn);  // about X, then Y, then Z, in degrees

struct Bounds {
  Vec low{}, high{};
};
/// The points a part reaches, in the object's axes: enough for its box. They are added to `out`.
Fault corners(const Part& p, std::vector<Vec>& out);
Fault bounds(std::span<const Part> parts, Bounds& out);

/// What a part costs at a level (0 near, 1 medium, 2 far), or -1 when its path has two points in one place.
int triangles(const Part& p, int level = 0);

}  // namespace city::objects::recipes
