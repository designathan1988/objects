#include "recipe.h"

#include <algorithm>
#include <bit>
#include <charconv>
#include <cmath>
#include <cstddef>
#include <limits>
#include <map>
#include <numbers>
#include <set>
#include <tuple>
#include <utility>

namespace city::objects::recipes {
namespace {

constexpr double kPi = std::numbers::pi, kRad = kPi / 180.0, kDegrees = 180.0 / kPi;
constexpr double kUnset = std::numeric_limits<double>::quiet_NaN();
constexpr int kMostCopies = 512;    // of a part, as in recipe.py
constexpr int kMostThings = 65536;  // of a moving thing, a light or an anchor: recipe.py has no limit and would never end
constexpr int kDeepest = 200;       // brackets within brackets: a hostile file must not exhaust the stack

std::string quoted(std::string_view text) { return "'" + std::string(text) + "'"; }

// Python's own min and max keep the first of two equals and let a "not a number" through from the first place alone: so do these.
inline double least(double a, double b) { return b < a ? b : a; }
inline double most(double a, double b) { return b > a ? b : a; }
inline double length(double x, double y) { return std::sqrt(x * x + y * y); }
// Python's floor and ceil give whole numbers, which know no nought below nought: atan2 would tell the two apart.
inline double down(double x) { return std::floor(x) + 0.0; }
inline double up(double x) { return std::ceil(x) + 0.0; }

// ---------------------------------------------------------------- JSON

class Reader {
 public:
  explicit Reader(std::string_view s) : s_(s) {}

  Fault read(Json& out) {
    if (value(out, 0)) {
      space();
      if (at_ != s_.size()) wrong("something follows the end");
    }
    return {std::move(fault_)};
  }

 private:
  bool wrong(const char* what) {
    if (fault_.empty()) {
      const auto line = 1 + std::count(s_.begin(), s_.begin() + static_cast<std::ptrdiff_t>(std::min(at_, s_.size())), '\n');
      fault_ = "JSON, line " + std::to_string(line) + ": " + what;
    }
    return false;
  }
  void space() {
    while (at_ < s_.size() && (s_[at_] == ' ' || s_[at_] == '\n' || s_[at_] == '\r' || s_[at_] == '\t')) ++at_;
  }
  bool next(char c) {
    if (at_ < s_.size() && s_[at_] == c) return ++at_, true;
    return false;
  }
  bool word(std::string_view w) {
    if (s_.substr(at_, w.size()) != w) return wrong("not a value");
    at_ += w.size();
    return true;
  }
  bool digits() {
    const std::size_t from = at_;
    while (at_ < s_.size() && s_[at_] >= '0' && s_[at_] <= '9') ++at_;
    return at_ > from;
  }

  bool value(Json& out, int deep) {
    if (deep > kDeepest) return wrong("too many lists within lists");
    space();
    if (at_ >= s_.size()) return wrong("ends too soon");
    switch (s_[at_]) {
      case '{': return object(out, deep);
      case '[': return list(out, deep);
      case '"': out.kind = Json::Kind::text; return text(out.text);
      case 't': out.kind = Json::Kind::truth; out.truth = true; return word("true");
      case 'f': out.kind = Json::Kind::truth; out.truth = false; return word("false");
      case 'n': out.kind = Json::Kind::none; return word("null");
      default: out.kind = Json::Kind::number; return number(out.number);
    }
  }
  bool object(Json& out, int deep) {
    out.kind = Json::Kind::object;
    ++at_;
    space();
    if (next('}')) return true;
    do {
      space();
      if (at_ >= s_.size() || s_[at_] != '"') return wrong("a key is missing");
      if (!text(out.keys.emplace_back())) return false;
      space();
      if (!next(':')) return wrong("a colon is missing");
      if (!value(out.items.emplace_back(), deep + 1)) return false;
      space();
    } while (next(','));
    return next('}') || wrong("a comma or a } is missing");
  }
  bool list(Json& out, int deep) {
    out.kind = Json::Kind::list;
    ++at_;
    space();
    if (next(']')) return true;
    do {
      if (!value(out.items.emplace_back(), deep + 1)) return false;
      space();
    } while (next(','));
    return next(']') || wrong("a comma or a ] is missing");
  }
  bool number(double& out) {
    const std::size_t from = at_;
    next('-');
    if (!next('0') && !digits()) return wrong("not a value");
    if (next('.') && !digits()) return wrong("not a number");
    if (at_ < s_.size() && (s_[at_] == 'e' || s_[at_] == 'E')) {
      ++at_;
      if (!next('+')) next('-');
      if (!digits()) return wrong("not a number");
    }
    const auto done = std::from_chars(s_.data() + from, s_.data() + at_, out);  // never the language of the machine
    return done.ec == std::errc() || wrong("a number out of reach");
  }
  bool code(unsigned& out) {
    if (at_ + 4 > s_.size()) return wrong("a \\u is cut short");
    const auto done = std::from_chars(s_.data() + at_, s_.data() + at_ + 4, out, 16);
    if (done.ptr != s_.data() + at_ + 4) return wrong("a \\u is cut short");
    at_ += 4;
    return true;
  }
  static void put(std::string& out, unsigned c) {
    const auto byte = [&](unsigned v) { out.push_back(static_cast<char>(v)); };
    if (c < 0x80) byte(c);
    else if (c < 0x800) { byte(0xC0 | c >> 6); byte(0x80 | (c & 63)); }
    else if (c < 0x10000) { byte(0xE0 | c >> 12); byte(0x80 | (c >> 6 & 63)); byte(0x80 | (c & 63)); }
    else { byte(0xF0 | c >> 18); byte(0x80 | (c >> 12 & 63)); byte(0x80 | (c >> 6 & 63)); byte(0x80 | (c & 63)); }
  }
  bool text(std::string& out) {
    ++at_;
    while (true) {
      if (at_ >= s_.size()) return wrong("a text has no end");
      const char c = s_[at_++];
      if (c == '"') return true;
      if (static_cast<unsigned char>(c) < 0x20) return wrong("a text goes over its line");
      if (c != '\\') { out.push_back(c); continue; }
      if (at_ >= s_.size()) return wrong("a text has no end");
      switch (s_[at_++]) {
        case '"': out.push_back('"'); break;
        case '\\': out.push_back('\\'); break;
        case '/': out.push_back('/'); break;
        case 'b': out.push_back('\b'); break;
        case 'f': out.push_back('\f'); break;
        case 'n': out.push_back('\n'); break;
        case 'r': out.push_back('\r'); break;
        case 't': out.push_back('\t'); break;
        case 'u': {
          unsigned high = 0, low = 0;
          if (!code(high)) return false;
          if (high >= 0xD800 && high < 0xDC00) {  // two halves make one sign
            if (s_.substr(at_, 2) != "\\u") return wrong("half a sign");
            at_ += 2;
            if (!code(low)) return false;
            if (low < 0xDC00 || low > 0xDFFF) return wrong("half a sign");
            high = 0x10000 + ((high - 0xD800) << 10) + (low - 0xDC00);
          } else if (high >= 0xDC00 && high < 0xE000) {
            return wrong("half a sign");
          }
          put(out, high);
          break;
        }
        default: return wrong("no such \\ sign");
      }
    }
  }

  std::string_view s_;
  std::size_t at_ = 0;
  std::string fault_;
};

using Kind = Json::Kind;

/// Whether a value counts as yes, as in Python: nought, nothing and what is empty do not.
bool truthy(const Json* j) {
  if (!j) return false;
  switch (j->kind) {
    case Kind::none: return false;
    case Kind::truth: return j->truth;
    case Kind::number: return j->number != 0;
    case Kind::text: return !j->text.empty();
    case Kind::list: case Kind::object: break;
  }
  return !j->items.empty();
}

// ---------------------------------------------------------------- a formula compiled

/// Where a number stands: from nought up what is worked out, below nought the constants (-1 is the first).
using Reg = std::int32_t;
constexpr Reg kNone = std::numeric_limits<Reg>::max();

enum class Op : std::uint8_t {
  add, sub, mul, div, mod, lt, gt, le, ge, eq, ne, both, either, choose, neg, no,
  min, max, abs, floor, ceil, round, clamp, lerp, step, sqrt, pow, sin, cos, tan, atan2, rand,
  given,  // a number the place gives, or else the name's other meaning, or else a fault
  sincos,  // the sine to `out` and the cosine to `b`: most angles are asked for both
  sound,  // a formula's outcome must be a number
  fault,  // a formula that cannot be read is only a fault once it is worked out, as in recipe.py
};

struct Step {
  Op op = Op::fault;
  Reg out = 0, a = 0, b = 0, c = 0;
  std::uint32_t text = 0;  // the formula it came from, or the fault itself: for the message alone
};

struct Range {
  std::uint32_t from = 0, to = 0;
};

enum class Wrong : std::uint8_t { none, nought, number, missing, fault };

inline double chance(std::uint32_t seed, std::uint32_t k) {
  std::uint32_t h = seed * 73856093u ^ k * 19349663u;
  h ^= h >> 16;
  h *= 0x7FEB352Du;
  h ^= h >> 15;
  h *= 0x846CA68Bu;
  h ^= h >> 16;
  return h / 4294967296.0;
}

/// How many copies are worked out side by side. One step for sixteen copies costs little more than for one, and the registers of a part
/// still fit in the processor's nearest memory.
constexpr int kLanes = 16;

/// Works out the steps, one after the other, each for `W` copies at once: register k of copy l stands at r[k * W + l]. Copies whose `live`
/// is nought take no part: what goes wrong in them is no fault. Gives the step that failed, or nullptr.
template <int W>
const Step* run(const Step* s, const Step* const end, double* const r, const std::uint32_t seed, const std::int64_t* const live, Wrong& wrong) {
  const auto fail = [&](Wrong w) { wrong = w; return s; };
  const auto at = [r](Reg k) { return r + static_cast<std::ptrdiff_t>(k) * W; };
  for (; s != end; ++s) {
    const double* __restrict const a = at(s->a);
    double* __restrict const out = at(s->out);
    // `each`: a plain sum, for all lanes, so that the compiler can do several at a time. `slow`: a sum worth leaving out for idle copies.
    const auto each = [&](auto f) { for (int k = 0; k < W; ++k) out[k] = f(a[k]); };
    const auto pairs = [&](auto f) {
      const double* __restrict const b = at(s->b);
      for (int k = 0; k < W; ++k) out[k] = f(a[k], b[k]);
    };
    const auto threes = [&](auto f) {
      const double* __restrict const b = at(s->b);
      const double* __restrict const c = at(s->c);
      for (int k = 0; k < W; ++k) out[k] = f(a[k], b[k], c[k]);
    };
    const auto slow = [&](auto f) { for (int k = 0; k < W; ++k) if (live[k]) out[k] = f(a[k]); };
    const auto any = [&](const double* __restrict const x, auto is) {
      std::int64_t found = 0;
      for (int k = 0; k < W; ++k) found |= is(x[k]) ? live[k] : 0;
      return found != 0;
    };
    const auto unsound = [&](const double* x) { return any(x, [](double v) { return !(v - v == 0); }); };  // endless, or no number
    const auto nought = [&](const double* x) { return any(x, [](double v) { return v == 0; }); };
    switch (s->op) {
      case Op::add: pairs([](double x, double y) { return x + y; }); break;
      case Op::sub: pairs([](double x, double y) { return x - y; }); break;
      case Op::mul: pairs([](double x, double y) { return x * y; }); break;
      case Op::div:
        if (nought(at(s->b))) return fail(Wrong::nought);
        pairs([](double x, double y) { return x / y; });
        break;
      case Op::mod: {
        if (nought(at(s->b))) return fail(Wrong::nought);
        double share[W];
        const double* __restrict const b = at(s->b);
        for (int k = 0; k < W; ++k) share[k] = a[k] / b[k];
        if (unsound(share)) return fail(Wrong::number);
        for (int k = 0; k < W; ++k) out[k] = a[k] - b[k] * down(share[k]);
        break;
      }
      case Op::lt: pairs([](double x, double y) { return x < y ? 1.0 : 0.0; }); break;
      case Op::gt: pairs([](double x, double y) { return x > y ? 1.0 : 0.0; }); break;
      case Op::le: pairs([](double x, double y) { return x <= y ? 1.0 : 0.0; }); break;
      case Op::ge: pairs([](double x, double y) { return x >= y ? 1.0 : 0.0; }); break;
      case Op::eq: pairs([](double x, double y) { return x == y ? 1.0 : 0.0; }); break;
      case Op::ne: pairs([](double x, double y) { return x != y ? 1.0 : 0.0; }); break;
      case Op::both: pairs([](double x, double y) { return ((x != 0) & (y != 0)) ? 1.0 : 0.0; }); break;
      case Op::either: pairs([](double x, double y) { return ((x != 0) | (y != 0)) ? 1.0 : 0.0; }); break;
      case Op::choose: threes([](double t, double x, double y) { return t != 0 ? x : y; }); break;
      case Op::neg: each([](double x) { return -x; }); break;
      case Op::no: each([](double x) { return x != 0 ? 0.0 : 1.0; }); break;
      case Op::min: pairs([](double x, double y) { return least(x, y); }); break;
      case Op::max: pairs([](double x, double y) { return most(x, y); }); break;
      case Op::abs: each([](double x) { return std::fabs(x); }); break;
      case Op::floor:
        if (unsound(a)) return fail(Wrong::number);
        each([](double x) { return down(x); });
        break;
      case Op::ceil:
        if (unsound(a)) return fail(Wrong::number);
        each([](double x) { return up(x); });
        break;
      case Op::round:
        if (unsound(a)) return fail(Wrong::number);
        each([](double x) { return down(x + 0.5); });
        break;
      case Op::clamp: threes([](double x, double low, double high) { return most(low, least(high, x)); }); break;
      case Op::lerp: threes([](double x, double y, double t) { return x + (y - x) * t; }); break;
      case Op::step: pairs([](double edge, double x) { return x >= edge ? 1.0 : 0.0; }); break;
      case Op::sqrt: each([](double x) { return std::sqrt(most(x, 0)); }); break;
      case Op::pow: {
        const double* const b = at(s->b);
        for (int k = 0; k < W; ++k) {
          if (!live[k]) continue;
          const double x = most(a[k], 0);
          out[k] = std::pow(x, b[k]);
          if (!std::isfinite(out[k]) && std::isfinite(x) && std::isfinite(b[k])) return fail(Wrong::number);
        }
        break;
      }
      case Op::sin: case Op::cos: case Op::tan:
        if (any(a, [](double x) { return std::fabs(x) == std::numeric_limits<double>::infinity(); })) return fail(Wrong::number);
        if (s->op == Op::sin) slow([](double x) { return std::sin(x * kRad); });
        else if (s->op == Op::cos) slow([](double x) { return std::cos(x * kRad); });
        else slow([](double x) { return std::tan(x * kRad); });
        break;
      case Op::sincos: {
        if (any(a, [](double x) { return std::fabs(x) == std::numeric_limits<double>::infinity(); })) return fail(Wrong::number);
        double* const cosine = at(s->b);
        for (int k = 0; k < W; ++k) {
          if (!live[k]) continue;
          const double angle = a[k] * kRad;
          out[k] = std::sin(angle);
          cosine[k] = std::cos(angle);
        }
        break;
      }
      case Op::atan2: {
        const double* const b = at(s->b);
        for (int k = 0; k < W; ++k) if (live[k]) out[k] = std::atan2(a[k], b[k]) * kDegrees;
        break;
      }
      case Op::rand:
        if (unsound(a)) return fail(Wrong::number);
        slow([seed](double x) {
          if (!(std::fabs(x) < 9e18)) x = std::fmod(std::trunc(x), 4294967296.0);  // only its last 32 bits count
          return chance(seed, static_cast<std::uint32_t>(static_cast<std::int64_t>(x)));
        });
        break;
      case Op::given:
        if (any(a, [](double x) { return x != x; })) {
          if (s->b == kNone) return fail(Wrong::missing);
          const double* const b = at(s->b);
          for (int k = 0; k < W; ++k) out[k] = b[k];
        } else {
          each([](double x) { return x; });
        }
        break;
      case Op::sound:
        if (unsound(a)) return fail(Wrong::number);
        break;
      case Op::fault: return fail(Wrong::fault);
    }
  }
  return nullptr;
}
constexpr std::int64_t kAlone[1] = {-1};

struct NamedPlan {
  std::string name;
  Reg reg = 0;
};

/// What is worked out for each of several copies. What does not change from copy to copy stands apart and is worked out once: `still`
/// for the block's own names and its "when", `field_still` for all else, and that only when a copy is there at all, because a formula
/// that is never needed may well divide by nought.
struct Block {
  Range first;  // how many
  Range still, each;
  Range field_still, field_each;
  Reg count = kNone, when = kNone, i = kNone, n = kNone;
  bool steady = false;  // "when" is the same for every copy
  // Many copies are worked out side by side; these are the numbers that do not change and that `each` and `field_each` then need in every
  // lane. Only a part has them.
  bool wide = false;
  std::vector<Reg> uses, field_uses;
};

struct Cells {  // rows of numbers: an outline, a path
  std::vector<Reg> regs;
  bool still = true;  // the same for every copy: written once
};

struct PartPlan {
  Block block;
  std::string broken;  // why it can never be built
  Part made;           // all that is no number
  std::array<Reg, 3> size{}, at{}, turn{};
  Reg round = 0;
  std::vector<std::pair<double Part::*, Reg>> numbers;
  std::vector<int> material;  // places in Plan::materials; several: `pick` says which
  Reg pick = kNone;
  Cells points, path;
  std::vector<Cells> holes;
  bool label = false, faces = false;
  std::vector<int> label_material;
  Reg label_pick = kNone;
  std::array<Reg, 4> label_at = {kNone, kNone, kNone, kNone};
  std::array<int, 6> face{};
  std::vector<Side> hide;
};

struct MovingPlan {
  Block block;
  Moving made;  // all that is no number
  std::array<Reg, 3> axis{}, at{};
  Reg open = 0, seconds = 0, start = kNone, span = kNone, width = kNone, hold = kNone, brake = kNone, slow = kNone, drag = kNone, wet = kNone, pool = kNone;
  Cells path;
};
struct LightPlan {
  Block block;
  std::array<Reg, 3> at{}, turn{};
  Reg lumens = 0, kelvin = 0, cone = 0;
  std::string_view moves;
};
struct AnchorPlan {
  Block block;
  std::string_view id, kind;
  std::array<Reg, 3> at{};
  Reg face = 0;
};
struct FactPlan {
  Block block;
  std::string_view id, unit;
  Reg is = 0;
};

struct ParamPlan {
  std::string id, type;
  enum class Is : std::uint8_t { number, choice, truth, material } is = Is::number;
  std::vector<std::string> options;
  Value own{0.0};
  Range limits;
  Reg low = 0, high = 0, step = 0, value = 0;
};

}  // namespace

namespace detail {

struct Plan {
  std::string id, place;
  std::set<std::string, std::less<>> words;  // every other name, once: it never moves, so two are the same when they stand in one place
  std::vector<Step> code;
  std::vector<std::string> texts;
  std::vector<double> constants;  // the last first, so that they lie just below the place of register nought
  Reg registers = 0;              // how many above it
  Reg len = 0, turn = 0;
  std::vector<ParamPlan> params;
  Range lets;
  std::vector<NamedPlan> names;
  std::vector<std::string> materials;  // every name a part, a label or a face uses
  std::vector<int> material_param;     // and the parameter it stands for, or -1
  std::array<std::vector<PartPlan>, 3> parts;
  Block whole;  // the box, what lies below it, the free space and the opening
  std::array<Reg, 3> box{};
  Reg below = 0;
  std::vector<NamedPlan> clear, cut;
  bool cuts = false;
  std::vector<MovingPlan> moving;
  std::vector<LightPlan> lights;
  std::vector<AnchorPlan> anchors;
  std::vector<FactPlan> facts;
};

}  // namespace detail

namespace {

using detail::Plan;

struct Function {
  std::string_view name;
  Op op;
  int takes;  // -2: two or more
};
constexpr Function kFunctions[] = {
    {"min", Op::min, -2}, {"max", Op::max, -2}, {"abs", Op::abs, 1}, {"floor", Op::floor, 1}, {"ceil", Op::ceil, 1}, {"round", Op::round, 1},
    {"clamp", Op::clamp, 3}, {"lerp", Op::lerp, 3}, {"step", Op::step, 2}, {"sqrt", Op::sqrt, 1}, {"pow", Op::pow, 2},
    {"sin", Op::sin, 1}, {"cos", Op::cos, 1}, {"tan", Op::tan, 1}, {"atan2", Op::atan2, 2}, {"rand", Op::rand, -1}};

/// Reads formulas into steps. The same sum asked for twice is worked out once, and a sum of constants not at all.
class Compiler {
 public:
  explicit Compiler(Plan& plan) : plan_(plan) {}

  // ---- names
  void name(std::string_view n, Reg reg) { names_.push_back({std::string(n), reg}); }
  Reg fresh(bool moves, bool finite) {
    about_.push_back({moves, finite});
    plan_.registers = std::max(plan_.registers, static_cast<Reg>(about_.size()));
    return static_cast<Reg>(about_.size() - 1);
  }
  Reg constant(double v) {
    const auto [it, fresh] = constants_.try_emplace(std::bit_cast<std::uint64_t>(v), static_cast<Reg>(-1 - static_cast<Reg>(plan_.constants.size())));
    if (fresh) plan_.constants.push_back(v);
    return it->second;
  }
  /// The parameters are settled: from here on "len" and "turn" may come from outside, and a rand() is drawn from the object's seed.
  void place_gives() {
    place_ = true;
    before_place_ = names_.size();
    shared_.clear();
    plan_.len = fresh(false, false);
    plan_.turn = fresh(false, false);
  }

  // ---- where the steps go
  void straight() { to_still_ = to_each_ = &still_; }  // nothing moves: one list
  Range settled() { return keep(still_); }

  void open(Block& b) {
    kept_names_ = names_.size();
    kept_about_ = about_;
    own_.clear();
    in_block_ = true;
    block_ = &b;
    straight();
  }
  /// The block's count is read: its copies come next.
  void copies(Reg count) {
    block_->count = count;
    block_->first = keep(still_);
    to_still_ = &still_;
    to_each_ = &each_;
  }
  void number_copies() {
    block_->i = fresh(true, true);
    block_->n = fresh(false, true);
    name("i", block_->i);
    name("n", block_->n);
  }
  void fields(Reg when) {
    block_->when = when;
    block_->steady = !moves(when);
    use(each_, block_->uses);
    use(when, block_->uses);
    each_once(block_->uses);
    block_->still = keep(still_);
    block_->each = keep(each_);
  }
  void close() {
    use(each_, block_->field_uses);
    each_once(block_->field_uses);
    block_->field_still = keep(still_);
    block_->field_each = keep(each_);
    names_.resize(kept_names_);
    about_ = kept_about_;
    in_block_ = false;
    own_.clear();
    straight();
  }

  // ---- formulas
  /// A field: a number as it stands, or a formula.
  Reg field(const Json* j, double otherwise) { return j ? formula(*j) : constant(otherwise); }
  Reg needed(const Json& of, std::string_view key) {
    const Json* j = of.find(key);
    return j ? formula(*j) : fault("it lacks " + quoted(key));
  }
  Reg formula(const Json& j) {
    if (j.kind == Kind::number) return constant(j.number);
    if (j.kind != Kind::text) return fault("not a formula");
    return formula(j.text);
  }
  Reg formula(std::string_view text) {
    from_ = note(quoted(text));
    text_ = text;
    broken_.clear();
    deep_ = 0;
    if (!cut()) return fault(broken_);
    const Reg out = choice();
    if (broken_.empty() && token().kind != Token::Kind::end) broken_ = "wanted the end, found " + quoted(token().text);
    if (!broken_.empty()) return fault(quoted(text) + ": " + broken_);
    if (out >= 0 && !about_[static_cast<std::size_t>(out)].finite) {
      put({Op::sound, 0, out, kNone, kNone, from_}, about_[static_cast<std::size_t>(out)].moves);
      about_[static_cast<std::size_t>(out)].finite = true;
    }
    return out;
  }
  Reg fault(std::string_view what) {
    put({Op::fault, 0, 0, kNone, kNone, note(what)}, false);
    return constant(0);
  }
  void use(Reg r) { use(r, block_->field_uses); }
  bool moves(Reg r) const { return r >= 0 && about_[static_cast<std::size_t>(r)].moves; }

 private:
  struct About { bool moves, finite; };
  struct Token {
    enum class Kind : std::uint8_t { number, name, sign, end } kind = Kind::end;
    std::string_view text;
    double number = 0;
  };
  using Key = std::tuple<Op, Reg, Reg, Reg>;

  /// Keeps the numbers that do not change from copy to copy.
  void use(Reg r, std::vector<Reg>& uses) {
    if (r != kNone && !moves(r)) uses.push_back(r);
  }
  static void each_once(std::vector<Reg>& uses) {
    std::sort(uses.begin(), uses.end());
    uses.erase(std::unique(uses.begin(), uses.end()), uses.end());
    uses.shrink_to_fit();
  }
  void use(const std::vector<Step>& steps, std::vector<Reg>& uses) {  // before `keep`, which writes a cosine to `b`
    for (const Step& s : steps)
      for (const Reg r : {s.a, s.b, s.c}) use(r, uses);
  }

  std::uint32_t note(std::string_view what) {
    plan_.texts.emplace_back(what);
    return static_cast<std::uint32_t>(plan_.texts.size() - 1);
  }
  void put(const Step& s, bool moves) { (moves ? to_each_ : to_still_)->push_back(s); }
  /// Leaves out what need not be done. Whatever has no end or is no number stays so when something is added to it, taken from it or
  /// multiplied: when the outcome is looked at, or rounded, its parts need not be. A sine and a cosine of one angle are worked out at once.
  void shorten(std::vector<Step>& steps) {
    std::vector<bool> seen(about_.size());
    const auto see = [&](Reg r) { if (r >= 0 && r != kNone) seen[static_cast<std::size_t>(r)] = true; };
    std::vector<Step> kept;
    for (std::size_t k = steps.size(); k-- > 0;) {
      const Step& s = steps[k];
      const bool looked_at = s.out >= 0 && s.op != Op::sound && s.op != Op::fault && seen[static_cast<std::size_t>(s.out)];
      switch (s.op) {
        case Op::sound:
          if (s.a >= 0 && seen[static_cast<std::size_t>(s.a)]) continue;
          see(s.a);
          break;
        case Op::floor: case Op::ceil: case Op::round: case Op::rand: see(s.a); break;
        case Op::add: case Op::sub: case Op::mul: if (looked_at) { see(s.a); see(s.b); } break;
        case Op::div: case Op::neg: case Op::abs: if (looked_at) see(s.a); break;
        case Op::mod: case Op::lt: case Op::gt: case Op::le: case Op::ge: case Op::eq: case Op::ne: case Op::both: case Op::either: case Op::choose: case Op::no:
        case Op::min: case Op::max: case Op::clamp: case Op::lerp: case Op::step: case Op::sqrt: case Op::pow: case Op::sin: case Op::cos: case Op::tan: case Op::atan2:
        case Op::given: case Op::sincos: case Op::fault: break;
      }
      kept.push_back(s);
    }
    steps.assign(kept.rbegin(), kept.rend());

    std::map<Reg, std::size_t> sines, cosines;  // by their angle
    for (std::size_t k = 0; k < steps.size(); ++k) {
      if (steps[k].op == Op::sin) sines.emplace(steps[k].a, k);
      if (steps[k].op == Op::cos) cosines.emplace(steps[k].a, k);
    }
    std::vector<bool> gone(steps.size());
    for (const auto& [angle, sine] : sines) {
      const auto cosine = cosines.find(angle);
      if (cosine == cosines.end()) continue;
      const std::size_t first = std::min(sine, cosine->second), second = std::max(sine, cosine->second);
      const Step both{Op::sincos, steps[sine].out, angle, steps[cosine->second].out, kNone, steps[first].text};
      steps[first] = both;
      gone[second] = true;
    }
    std::size_t at = 0;
    for (std::size_t k = 0; k < steps.size(); ++k)
      if (!gone[k]) steps[at++] = steps[k];
    steps.resize(at);
  }
  Range keep(std::vector<Step>& steps) {
    shorten(steps);
    Range out{static_cast<std::uint32_t>(plan_.code.size()), 0};
    plan_.code.insert(plan_.code.end(), steps.begin(), steps.end());
    out.to = static_cast<std::uint32_t>(plan_.code.size());
    steps.clear();
    return out;
  }

  /// The latest meaning of a name: a block's own, then the recipe's "let", then what the place gives, then the parameters.
  Reg look_up(std::string_view n) {
    if (idle_) return constant(0);
    const bool outside = place_ && (n == "len" || n == "turn");
    std::size_t k = names_.size();
    while (k-- > 0 && !(outside && k < before_place_))
      if (names_[k].name == n) return names_[k].reg;
    if (outside) {
      Reg other = kNone;
      for (k = before_place_; k-- > 0 && other == kNone;)
        if (names_[k].name == n) other = names_[k].reg;
      return emit(Op::given, n == "len" ? plan_.len : plan_.turn, other);
    }
    broken_ = "nothing is called " + quoted(n);
    return constant(0);
  }

  Reg emit(Op op, Reg a, Reg b = kNone, Reg c = kNone) {
    if (idle_) return constant(0);
    if (op != Op::given && op != Op::rand && a < 0 && (b < 0 || b == kNone) && (c < 0 || c == kNone)) {  // constants: worked out here and now
      double r[4] = {constant_value(a), b < 0 ? constant_value(b) : 0, c < 0 ? constant_value(c) : 0, 0};
      const Step s{op, 3, 0, 1, 2, 0};
      Wrong wrong{};
      if (!run<1>(&s, &s + 1, r, 0, kAlone, wrong) && std::isfinite(r[3])) return constant(r[3]);
    }
    const Key key{op, a, b, c};
    if (const auto it = shared_.find(key); it != shared_.end()) return it->second;
    if (const auto it = own_.find(key); it != own_.end()) return it->second;
    bool moves = false, finite = true;
    for (const Reg r : {a, b, c}) {
      if (r < 0 || r == kNone) continue;
      moves |= about_[static_cast<std::size_t>(r)].moves;
      finite &= about_[static_cast<std::size_t>(r)].finite;
    }
    switch (op) {
      case Op::add: case Op::sub: case Op::mul: case Op::div: case Op::mod: case Op::lerp: case Op::tan: case Op::given: finite = false; break;
      case Op::lt: case Op::gt: case Op::le: case Op::ge: case Op::eq: case Op::ne: case Op::both: case Op::either: case Op::no: case Op::step:
      case Op::floor: case Op::ceil: case Op::round: case Op::rand: finite = true; break;
      case Op::choose: case Op::neg: case Op::min: case Op::max: case Op::abs: case Op::clamp: case Op::sqrt: case Op::pow: case Op::sin: case Op::cos: case Op::atan2:
      case Op::sincos: case Op::sound: case Op::fault: break;  // finite when what it is given is
    }
    const Reg out = fresh(moves, finite);
    put({op, out, a, b, c, from_}, moves);
    (in_block_ ? own_ : shared_).emplace(key, out);
    return out;
  }
  double constant_value(Reg r) const { return plan_.constants[static_cast<std::size_t>(-1 - r)]; }

  // ---- the reading itself
  static bool digit(char c) { return c >= '0' && c <= '9'; }
  static bool letter(char c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_'; }
  bool cut() {
    tokens_.clear();
    at_ = 0;
    std::size_t k = 0;
    const std::string_view s = text_;
    while (true) {
      while (k < s.size() && (s[k] == ' ' || (s[k] >= '\t' && s[k] <= '\r'))) ++k;
      if (k >= s.size()) break;
      const std::size_t from = k;
      Token t;
      if (digit(s[k]) || (s[k] == '.' && k + 1 < s.size() && digit(s[k + 1]))) {
        t.kind = Token::Kind::number;
        const bool whole = digit(s[k]);
        while (k < s.size() && digit(s[k])) ++k;
        if (k < s.size() && s[k] == '.') ++k;
        while (k < s.size() && digit(s[k])) ++k;
        if (whole && k < s.size() && (s[k] == 'e' || s[k] == 'E')) {  // only a digit makes it an exponent
          std::size_t e = k + 1;
          if (e < s.size() && (s[e] == '+' || s[e] == '-')) ++e;
          if (e < s.size() && digit(s[e])) {
            while (e < s.size() && digit(s[e])) ++e;
            k = e;
          }
        }
        if (std::from_chars(s.data() + from, s.data() + k, t.number).ec != std::errc()) { broken_ = quoted(s) + ": a number out of reach"; return false; }
      } else if (letter(s[k])) {
        t.kind = Token::Kind::name;
        while (k < s.size() && (letter(s[k]) || digit(s[k]))) ++k;
      } else {
        t.kind = Token::Kind::sign;
        const std::string_view two = s.substr(k, 2);
        if (two == "<=" || two == ">=" || two == "==" || two == "!=" || two == "&&" || two == "||") k += 2;
        else if (std::string_view("-+*/%()<>!?:,").find(s[k]) != std::string_view::npos) ++k;
        else { broken_ = "cannot read " + quoted(s) + " at " + quoted(s.substr(k)); return false; }
      }
      t.text = s.substr(from, k - from);
      tokens_.push_back(t);
    }
    tokens_.push_back({});
    return true;
  }
  const Token& token() const { return tokens_[at_]; }
  Token take() {
    const Token t = tokens_[at_];
    if (at_ + 1 < tokens_.size()) ++at_;
    return t;
  }
  bool sign(std::string_view s) const { return token().kind == Token::Kind::sign && token().text == s; }
  void want(std::string_view s) {
    if (sign(s)) take();
    else if (broken_.empty()) broken_ = "wanted " + quoted(s) + ", found " + quoted(token().text);
  }
  bool too_deep() {
    if (deep_ < kDeepest) return false;
    if (broken_.empty()) broken_ = "too many brackets";
    return true;
  }

  Reg choice() {
    if (too_deep()) return constant(0);
    ++deep_;
    Reg test = level(0);
    if (broken_.empty() && sign("?")) {
      take();
      const Reg yes = choice();
      want(":");
      const Reg no = choice();
      test = emit(Op::choose, test, yes, no);
    }
    --deep_;
    return test;
  }
  Reg level(int k) {
    struct Sign { std::string_view text; Op op; int level; };
    static constexpr Sign signs[] = {{"||", Op::either, 0}, {"&&", Op::both, 1}, {"==", Op::eq, 2}, {"!=", Op::ne, 2}, {"<", Op::lt, 3}, {">", Op::gt, 3},
                                     {"<=", Op::le, 3}, {">=", Op::ge, 3}, {"+", Op::add, 4}, {"-", Op::sub, 4}, {"*", Op::mul, 5}, {"/", Op::div, 5}, {"%", Op::mod, 5}};
    if (k == 6) return one();
    Reg left = level(k + 1);
    while (broken_.empty() && token().kind == Token::Kind::sign) {
      const auto* s = std::find_if(std::begin(signs), std::end(signs), [&](const Sign& x) { return x.level == k && x.text == token().text; });
      if (s == std::end(signs)) break;
      take();
      const Reg right = level(k + 1);
      left = emit(s->op, left, right);
    }
    return left;
  }
  Reg one() {
    if (!broken_.empty() || too_deep()) return constant(0);
    ++deep_;
    const Reg out = one_more();
    --deep_;
    return out;
  }
  Reg one_more() {
    const Token t = take();
    if (t.kind == Token::Kind::number) return constant(t.number);
    if (t.kind == Token::Kind::sign) {
      if (t.text == "-") return emit(Op::neg, one());
      if (t.text == "!") return emit(Op::no, one());
      if (t.text == "(") {
        const Reg inside = choice();
        want(")");
        return inside;
      }
    }
    if (t.kind != Token::Kind::name) {
      if (broken_.empty()) broken_ = "a value is missing";
      return constant(0);
    }
    if (sign("(")) return call(t.text);
    if (t.text == "pi") return constant(kPi);
    return look_up(t.text);
  }
  Reg call(std::string_view n) {
    take();
    std::vector<Reg> given;
    if (!sign(")")) {
      given.push_back(choice());
      const bool idle = idle_;
      idle_ = idle || n == "rand";  // recipe.py reads what else a rand() is given, but never works it out
      while (broken_.empty() && sign(",")) {
        take();
        given.push_back(choice());
      }
      idle_ = idle;
    }
    want(")");
    if (!broken_.empty()) return constant(0);
    const auto* f = std::find_if(std::begin(kFunctions), std::end(kFunctions), [&](const Function& x) { return x.name == n; });
    if (f == std::end(kFunctions)) { broken_ = "no function " + std::string(n); return constant(0); }
    if (idle_) return constant(0);
    const int many = static_cast<int>(given.size());
    if (f->takes >= 0 ? many != f->takes : many < -f->takes) { broken_ = std::string(n) + " takes other values"; return constant(0); }
    if (f->takes == -2) {
      Reg out = given[0];
      for (std::size_t k = 1; k < given.size(); ++k) out = emit(f->op, out, given[k]);
      return out;
    }
    if (f->takes == -1 || many == 1) return emit(f->op, given[0]);
    return many == 2 ? emit(f->op, given[0], given[1]) : emit(f->op, given[0], given[1], given[2]);
  }

  Plan& plan_;
  std::vector<NamedPlan> names_;
  std::vector<About> about_, kept_about_;
  std::map<std::uint64_t, Reg> constants_;
  std::map<Key, Reg> shared_, own_;
  std::vector<Step> still_, each_;
  std::vector<Step>*to_still_ = &still_, *to_each_ = &still_;
  std::size_t kept_names_ = 0;
  std::size_t before_place_ = 0;  // how many names the parameters gave
  Block* block_ = nullptr;
  bool in_block_ = false, place_ = false, idle_ = false;
  std::uint32_t from_ = 0;
  std::string_view text_;
  std::string broken_;
  std::vector<Token> tokens_;
  std::size_t at_ = 0;
  int deep_ = 0;
};


// ---------------------------------------------------------------- a recipe compiled

struct Form { std::string_view name; Shape shape; std::size_t sizes; };
constexpr Form kForms[] = {{"box", Shape::box, 3}, {"cyl", Shape::cyl, 3}, {"ball", Shape::ball, 1}, {"puff", Shape::puff, 3}, {"prism", Shape::prism, 1},
                           {"lathe", Shape::lathe, 0}, {"tube", Shape::tube, 0}, {"sheet", Shape::sheet, 1}, {"card", Shape::card, 2}, {"skin", Shape::skin, 0}, {"shell", Shape::shell, 1}};
constexpr std::string_view kSides[] = {"left", "right", "bottom", "top", "back", "front"};
struct Number { std::string_view name; double Part::*to; std::uint32_t bit; };
constexpr Number kNumbers[] = {{"radius", &Part::radius, kRadius}, {"bend", &Part::bend, kBend}, {"sag", &Part::sag, kSag}, {"thick", &Part::thick, kThick}, {"sweep", &Part::sweep, kSweep},
                               {"taper", &Part::taper, kTaper}, {"bow", &Part::bow, kBow}, {"crown", &Part::crown, kCrown}, {"seam", &Part::seam, kSeam}, {"oval", &Part::oval, kOval},
                               {"folds", &Part::folds, kFolds}, {"square", &Part::square, kSquare}, {"cup", &Part::cup, kCup}, {"steps", &Part::steps, kSteps}, {"around", &Part::around, kAround}, {"twist", &Part::twist, kTwist}, {"across", &Part::across, kAcross}};

class Planner {
 public:
  Planner(Plan& plan, const Json& recipe) : plan_(plan), recipe_(recipe), c_(plan) {}

  Fault read() {
    if (recipe_.kind != Kind::object) return {"a recipe is an object of JSON"};
    plan_.id = text_of(recipe_, "id");
    plan_.place = text_of(recipe_, "place");
    c_.straight();
    const Json* params = recipe_.find("params");
    if (!params || params->kind != Kind::list) return {"it lacks 'params'"};
    for (const Json& p : params->items)
      if (std::string wrong = param(p); !wrong.empty()) return {std::move(wrong)};
    c_.place_gives();
    for (const Json& l : list(recipe_, "let")) {
      const std::string id = text_of(l, "id");
      const Reg reg = c_.needed(l, "is");
      c_.name(id, reg);
      plan_.names.push_back({id, reg});
    }
    plan_.lets = c_.settled();
    constexpr std::string_view lists[] = {"parts", "corner", "end"};
    for (std::size_t k = 0; k < 3; ++k) {
      int place = 0;
      for (const Json& p : list(recipe_, lists[k])) part(p, place++, plan_.parts[k].emplace_back());
    }
    whole();
    for (const Json& m : list(recipe_, "moving")) moving(m, plan_.moving.emplace_back());
    for (const Json& l : list(recipe_, "lights")) light(l, plan_.lights.emplace_back());
    for (const Json& a : list(recipe_, "anchors")) anchor(a, plan_.anchors.emplace_back());
    for (const Json& f : list(recipe_, "facts")) fact(f, plan_.facts.emplace_back());
    std::reverse(plan_.constants.begin(), plan_.constants.end());
    return {};
  }

 private:
  static const std::vector<Json>& list(const Json& of, std::string_view key) {
    static const std::vector<Json> none;
    const Json* j = of.find(key);
    return j && j->kind == Kind::list ? j->items : none;
  }
  static std::string text_of(const Json& of, std::string_view key) {
    const Json* j = of.find(key);
    return j && j->kind == Kind::text ? j->text : std::string();
  }
  std::string_view word(const std::string& w) { return w.empty() ? std::string_view() : std::string_view(*plan_.words.insert(w).first); }
  std::string_view word(const Json& of, std::string_view key) { return word(text_of(of, key)); }
  std::string_view needed_word(const Json& of, std::string_view key) {
    const Json* j = of.find(key);
    if (!j || j->kind != Kind::text) c_.fault("it lacks " + quoted(key));
    return word(of, key);
  }

  std::string param(const Json& j) {
    ParamPlan p;
    p.id = text_of(j, "id");
    p.type = text_of(j, "type");
    const std::string who = "the parameter " + quoted(p.id);
    if (p.id.empty() || p.type.empty()) return who + " needs an id and a type";
    const Json* own = j.find("default");
    if (!own) return who + " has no value of its own";
    if (own->kind == Kind::number) p.own = Value(own->number);
    else if (own->kind == Kind::text) p.own = Value(own->text);
    else p.own = Value(truthy(own));
    if (p.type == "material") {
      p.is = ParamPlan::Is::material;
      if (own->kind != Kind::text) return who + ": its own value is no material";
    } else {
      if (p.type == "choice") {
        p.is = ParamPlan::Is::choice;
        for (const Json& o : list(j, "options")) p.options.push_back(text_of(o, "id"));
      } else if (p.type == "switch") {
        p.is = ParamPlan::Is::truth;
      } else {
        if (own->kind != Kind::number && own->kind != Kind::truth) return who + ": its own value is no number";
        p.low = c_.needed(j, "min");
        p.high = c_.needed(j, "max");
        p.step = c_.needed(j, "step");
      }
      p.limits = c_.settled();
      p.value = c_.fresh(false, true);
      c_.name(p.id, p.value);
      plan_.names.push_back({p.id, p.value});
    }
    plan_.params.push_back(std::move(p));
    return {};
  }

  /// The place of a material's name among those the recipe uses.
  int material(const std::string& name) {
    const auto it = std::find(plan_.materials.begin(), plan_.materials.end(), name);
    if (it != plan_.materials.end()) return static_cast<int>(it - plan_.materials.begin());
    int param = -1;
    for (std::size_t k = 0; k < plan_.params.size(); ++k)
      if (plan_.params[k].is == ParamPlan::Is::material && plan_.params[k].id == name) param = static_cast<int>(k);
    plan_.materials.push_back(name);
    plan_.material_param.push_back(param);
    return static_cast<int>(plan_.materials.size() - 1);
  }
  void materials(const Json& of, std::vector<int>& out, Reg& pick) {
    const Json* m = of.find("material");
    if (m && m->kind == Kind::text) out.push_back(material(m->text));
    if (m && m->kind == Kind::list) {
      for (const Json& one : m->items)
        if (one.kind == Kind::text) out.push_back(material(one.text));
      pick = of.find("pick") ? c_.needed(of, "pick") : c_.formula("i");
    }
    if (out.empty()) { c_.fault("it lacks 'material'"); out.push_back(material("")); }
  }

  template <std::size_t N>
  void row(const Json* j, std::string_view key, std::array<Reg, N>& out) {
    if (j && j->kind == Kind::list && j->items.size() == N) {
      for (std::size_t k = 0; k < N; ++k) out[k] = c_.formula(j->items[k]);
      return;
    }
    out.fill(c_.constant(0));
    if (j) c_.fault(quoted(key) + " wants " + std::to_string(N) + " numbers");
  }
  template <std::size_t N>
  void needed_row(const Json& of, std::string_view key, std::array<Reg, N>& out) {
    const Json* j = of.find(key);
    if (!j) c_.fault("it lacks " + quoted(key));
    row(j, key, out);
  }

  /// Rows of `wide` numbers, `least_wide` of them said at least; the others are nought.
  void cells(const Json& j, std::string_view key, std::size_t wide, std::size_t least_wide, Cells& out) {
    for (const Json& point : j.items) {
      if (point.kind != Kind::list || point.items.size() < least_wide || point.items.size() > wide) {
        c_.fault("a point of " + quoted(key) + " has too few numbers or too many");
        out.regs.clear();
        return;
      }
      for (std::size_t k = 0; k < wide; ++k) {
        const Reg r = k < point.items.size() ? c_.formula(point.items[k]) : c_.constant(0);
        out.still &= !c_.moves(r);
        out.regs.push_back(r);
      }
    }
  }

  Reg count_of(const Json& j, std::string_view key) {
    c_.name("i", c_.constant(0));  // a count may name the copy, which is then the first
    return c_.field(j.find(key), 1);
  }

  void part(const Json& j, int place, PartPlan& p) {
    const std::string shape = text_of(j, "shape");
    const auto* form = std::find_if(std::begin(kForms), std::end(kForms), [&](const Form& f) { return f.name == shape; });
    if (form == std::end(kForms)) { p.broken = "no shape " + quoted(shape); form = &kForms[0]; }
    Part& made = p.made;
    made.part = place;
    made.shape = form->shape;
    const std::string today = text_of(j, "today");
    made.today = today == "skip" ? Today::skip : today == "only" ? Today::only : Today::always;

    c_.open(p.block);
    c_.copies(count_of(j, "count"));
    c_.number_copies();
    for (const Json& l : list(j, "let")) {
      const Reg reg = c_.needed(l, "is");
      c_.name(text_of(l, "id"), reg);
    }
    c_.fields(c_.field(j.find("when"), 1));

    const std::vector<Json>& size = list(j, "size");
    p.size.fill(c_.constant(0));
    if (size.size() != form->sizes) c_.fault("a " + shape + " has " + std::to_string(form->sizes) + " sizes, not " + std::to_string(size.size()));
    else for (std::size_t k = 0; k < size.size(); ++k) p.size[k] = c_.formula(size[k]);
    row(j.find("at"), "at", p.at);
    row(j.find("turn"), "turn", p.turn);
    p.round = c_.field(j.find("round"), 0);
    materials(j, p.material, p.pick);
    if (const Json* levels = j.find("levels")) {
      if (levels->kind == Kind::list && levels->items.size() == 2 && levels->items[0].kind == Kind::number && levels->items[1].kind == Kind::number)
        for (std::size_t k = 0; k < 2; ++k) made.levels[k] = static_cast<int>(most(-1, least(9, levels->items[k].number)));
      else c_.fault("'levels' wants 2 numbers");
    }
    for (const Number& n : kNumbers)
      if (const Json* x = j.find(n.name)) {
        p.numbers.push_back({n.to, c_.formula(*x)});
        made.given |= n.bit;
      }
    shape_points(j, form->shape, p);
    if (const Json* l = j.find("label"); truthy(l)) {
      p.label = true;
      materials(*l, p.label_material, p.label_pick);
      needed_row(*l, "at", p.label_at);
    }
    if (const Json* faces = j.find("faces"); faces && faces->kind == Kind::object) {
      p.faces = true;
      p.face.fill(-1);
      for (std::size_t k = 0; k < 6; ++k)
        if (const Json* m = faces->find(kSides[k]); m && m->kind == Kind::text) p.face[k] = material(m->text);
    }
    for (const Json& h : list(j, "hide")) {
      const auto* side = std::find(std::begin(kSides), std::end(kSides), h.text);
      p.hide.push_back(static_cast<Side>(side - std::begin(kSides)));
    }
    made.hide = p.hide;
    made.moves = word(j, "moves");
    made.picture = word(j, "picture");
    const std::string section = text_of(j, "section"), grain = text_of(j, "grain");
    made.section = section.empty() || section == "round" ? Section::round : section == "flat" ? Section::flat : Section::square;
    made.grain = grain.empty() ? Grain::none : grain == "x" ? Grain::x : grain == "y" ? Grain::y : grain == "z" ? Grain::z : Grain::other;
    made.joined = truthy(j.find("joined"));
    made.fit = truthy(j.find("fit"));
    made.flat = truthy(j.find("flat"));
    for (const auto* three : {&p.size, &p.at, &p.turn}) for (const Reg r : *three) c_.use(r);
    for (const auto& [to, reg] : p.numbers) c_.use(reg);
    for (const Reg r : p.label_at) c_.use(r);
    for (const Reg r : {p.round, p.pick, p.label_pick}) c_.use(r);
    for (const Reg r : p.points.regs) c_.use(r);
    for (const Reg r : p.path.regs) c_.use(r);
    for (const Cells& hole : p.holes) for (const Reg r : hole.regs) c_.use(r);
    p.block.wide = true;
    c_.close();
  }

  void shape_points(const Json& j, Shape shape, PartPlan& p) {
    if (const Json* points = j.find("points")) {
      const bool sheet = shape == Shape::sheet;
      cells(*points, "points", 4, sheet ? 3 : 2, p.points);
    }
    if (const Json* path = j.find("path")) cells(*path, "path", 3, 3, p.path);
    for (const Json& hole : list(j, "holes")) cells(hole, "holes", 4, 2, p.holes.emplace_back());
    const std::size_t points = p.points.regs.size() / 4, path = p.path.regs.size() / 3;
    if (shape == Shape::prism && points < 2) c_.fault("a prism's outline needs two points and more");  // two bowed edges make a round
    if (shape == Shape::lathe && points < 2) c_.fault("a lathe's outline needs two points");
    if (shape == Shape::tube && path < 2) c_.fault("a tube's path needs two points");
    if (shape == Shape::tube && points == 1) c_.fault("a moulding's outline needs two points and more");
    if (shape == Shape::skin && (path < 2 || points != path)) c_.fault("a skin has a ring in `points` for each point of its path, two at least");
    if (shape == Shape::shell && path < 4) c_.fault("a shell has two rows of two points at least");
    if (shape == Shape::shell && points && points != path) c_.fault("a shell that says where it lies in its picture has one of `points` for each point of its path");
    if (shape == Shape::sheet && points != 4) c_.fault("a sheet has four corners");
    for (const Cells& hole : p.holes)
      if (hole.regs.size() < 8) c_.fault("a hole needs two points and more");
  }

  void whole() {
    c_.open(plan_.whole);
    needed_row(recipe_, "box", plan_.box);
    plan_.below = c_.field(recipe_.find("below"), 0);
    const auto all = [&](std::string_view key, std::vector<NamedPlan>& out) {
      const Json* j = recipe_.find(key);
      if (j && j->kind == Kind::object)
        for (std::size_t k = 0; k < j->keys.size(); ++k) out.push_back({j->keys[k], c_.formula(j->items[k])});
      return j != nullptr;
    };
    all("clear", plan_.clear);
    plan_.cuts = all("cut", plan_.cut);
    c_.copies(c_.constant(1));
    c_.close();
  }

  /// What moves, shines or is used: `count` is the key that says how many.
  template <class Fields>
  void thing(const Json& j, std::string_view count, Block& b, Fields fields) {
    c_.open(b);
    c_.copies(count.empty() ? c_.constant(1) : count_of(j, count));
    if (!count.empty()) c_.number_copies();
    c_.fields(c_.field(j.find("when"), 1));
    fields();
    c_.close();
  }
  void moving(const Json& j, MovingPlan& m) {
    thing(j, "each", m.block, [&] {
      m.made.id = needed_word(j, "id");
      m.made.kind = needed_word(j, "kind");
      needed_row(j, "axis", m.axis);
      row(j.find("at"), "at", m.at);
      m.open = c_.needed(j, "open");
      m.seconds = c_.needed(j, "seconds");
      if (j.find("start")) m.start = c_.needed(j, "start");
      if (j.find("span")) m.span = c_.needed(j, "span");
      if (j.find("width")) m.width = c_.needed(j, "width");
      if (j.find("hold")) m.hold = c_.needed(j, "hold");
      if (j.find("brake")) m.brake = c_.needed(j, "brake");
      if (j.find("slow")) m.slow = c_.needed(j, "slow");
      if (j.find("drag")) m.drag = c_.needed(j, "drag");
      if (j.find("wet")) m.wet = c_.needed(j, "wet");
      if (j.find("pool")) m.pool = c_.needed(j, "pool");
      if (const Json* x = j.find("loop")) m.made.loop = truthy(x);
      if (const Json* x = j.find("sway")) m.made.sway = truthy(x);
      if (const Json* x = j.find("fall")) m.made.fall = truthy(x);
      if (const Json* x = j.find("apart")) m.made.apart = truthy(x);
      if (const Json* x = j.find("level")) m.made.level = truthy(x);
      if (j.find("on")) m.made.on = word(j, "on");
      if (j.find("with")) m.made.with = word(j, "with");
      if (const Json* path = j.find("path")) cells(*path, "path", 3, 3, m.path);
    });
  }
  void light(const Json& j, LightPlan& l) {
    thing(j, "count", l.block, [&] {
      needed_row(j, "at", l.at);
      l.lumens = c_.needed(j, "lumens");
      l.kelvin = c_.needed(j, "kelvin");
      l.cone = c_.field(j.find("cone"), 360);
      row(j.find("turn"), "turn", l.turn);
      l.moves = word(j, "moves");
    });
  }
  void anchor(const Json& j, AnchorPlan& a) {
    thing(j, "count", a.block, [&] {
      a.id = needed_word(j, "id");
      a.kind = needed_word(j, "kind");
      needed_row(j, "at", a.at);
      a.face = c_.field(j.find("face"), 0);
    });
  }
  void fact(const Json& j, FactPlan& f) {
    thing(j, "", f.block, [&] {
      f.id = needed_word(j, "id");
      f.is = c_.needed(j, "is");
      f.unit = word(j, "unit");
    });
  }

  Plan& plan_;
  const Json& recipe_;
  Compiler c_;
};

// ---------------------------------------------------------------- a recipe at work

/// One turn: the numbers of one Ask. What goes wrong is told once, by the first that finds it.
class Turn {
 public:
  Turn(const Plan& plan, const Ask& ask, std::vector<double>& registers, std::vector<double>* wide = nullptr) : plan_(plan), ask_(ask), wide_(wide), seed_(static_cast<std::uint32_t>(ask.seed)) {
    registers.resize(plan.constants.size() + static_cast<std::size_t>(plan.registers) + 1);
    std::copy(plan.constants.begin(), plan.constants.end(), registers.begin());
    r = registers.data() + plan.constants.size();
    from_ = r;
  }

  bool settle(std::vector<Setting>& out) {
    out.clear();
    for (const ParamPlan& p : plan_.params) {
      const Value* v = &p.own;
      for (const Choice& c : ask_.chosen)
        if (c.id == p.id) v = &c.value;
      Setting& s = out.emplace_back();
      s.id = p.id;
      s.type = p.type;
      switch (p.is) {
        case ParamPlan::Is::material:
          if (v->kind != Value::Kind::name) return wrong(p.id + ": a material is a name");
          s.material = v->name;
          continue;
        case ParamPlan::Is::choice: {
          const auto it = v->kind == Value::Kind::name ? std::find(p.options.begin(), p.options.end(), v->name) : p.options.end();
          if (it == p.options.end()) return wrong(p.id + ": no option " + quoted(v->name));
          s.value = static_cast<double>(it - p.options.begin());
          break;
        }
        case ParamPlan::Is::truth:
          s.value = v->kind == Value::Kind::name ? !v->name.empty() : v->number != 0;
          break;
        case ParamPlan::Is::number: {
          if (v->kind == Value::Kind::name) return wrong(p.id + ": " + quoted(v->name) + " is no number");
          if (!go(p.limits, 0)) return wrong(p.id + ": " + fault.text, true);
          s.low = r[p.low];
          s.high = r[p.high];
          s.step = r[p.step];
          const double held = most(s.low, least(s.high, v->number));
          s.value = s.step > 0 ? most(s.low, least(s.high, s.low + rounded((held - s.low) / s.step) * s.step)) : held;
          break;
        }
      }
      r[p.value] = s.value;
    }
    return true;
  }
  /// Everything a formula of the parts may name: the parameters, what the place gives and the recipe's "let".
  bool names(std::vector<Setting>& settings) {
    if (!settle(settings)) return false;
    r[plan_.len] = ask_.len.value_or(kUnset);
    r[plan_.turn] = ask_.turn.value_or(kUnset);
    return go(plan_.lets);
  }

  bool go(Range range) { return go(range, seed_); }
  bool go(Range range, std::uint32_t seed) {
    if (range.from == range.to) return true;
    Wrong what = Wrong::none;
    const Step* const code = plan_.code.data();
    const Step* const at = run<1>(code + range.from, code + range.to, r, seed, kAlone, what);
    return !at || told(at, what);
  }
  bool told(const Step* at, Wrong what) {
    const std::string& text = plan_.texts[at->text];
    switch (what) {
      case Wrong::nought: return wrong(text + ": divides by nought");
      case Wrong::missing: return wrong(text + ": the place does not say " + (at->a == plan_.len ? "'len'" : "'turn'"));
      case Wrong::fault: return wrong(text);
      case Wrong::none: case Wrong::number: break;
    }
    return wrong(text + ": no number");
  }

  /// Works through a block's copies and calls `put(copy, how many)` for each that is there.
  template <class Put>
  bool copies(const Block& b, int at_most, Put put) {
    if (!go(b.first)) return false;
    const double count = rounded(r[b.count]);
    if (count > at_most) return wrong(std::to_string(static_cast<long long>(least(count, 1e18))) + " copies (" + std::to_string(at_most) + " at most)");
    const int n = count > 0 ? static_cast<int>(count) : 0;
    if (n == 0) return true;
    if (b.n != kNone) r[b.n] = n;
    if (!go(b.still)) return false;
    // None is there: a tree of another season, a door without glass. recipe.py works out their own names all the same; what it would find
    // wrong in them is for the checker to tell, not for the game.
    if (b.steady && r[b.when] == 0) return true;
    if (b.wide && wide_ && n >= kWorthIt) return side_by_side(b, n, put);
    bool begun = false;
    for (int i = 0; i < n; ++i) {
      if (b.i != kNone) r[b.i] = i;
      if (!go(b.each)) return false;
      if (r[b.when] == 0) continue;
      if (!begun && !go(b.field_still)) return false;
      begun = true;
      if (!go(b.field_each)) return false;
      put(i, n);
    }
    return true;
  }

  bool wrong(std::string text, bool instead = false) {
    if (instead || fault.text.empty()) fault.text = std::move(text);
    return false;
  }
  Fault failed(std::string_view kind, std::size_t place) {
    return {std::string(kind) + " " + std::to_string(place) + ": " + fault.text};
  }

  /// A number of the copy being put down.
  double at(Reg k) const { return from_[static_cast<std::ptrdiff_t>(k) * stride_]; }
  Vec vec(const std::array<Reg, 3>& from) const { return {at(from[0]), at(from[1]), at(from[2])}; }
  template <class Point>
  std::span<const Point> cells(const Cells& c, detail::Shelf<Point>& shelf) const {
    constexpr std::size_t wide = std::tuple_size_v<Point>;
    const std::size_t count = c.regs.size() / wide;
    if (count == 0) return {};
    Point* const out = shelf.take(count);
    const Reg* from = c.regs.data();
    for (std::size_t k = 0; k < count; ++k)
      for (std::size_t w = 0; w < wide; ++w) out[k][w] = at(*from++);
    return {out, count};
  }
  int pick(const std::vector<int>& materials, Reg which) const {
    if (materials.size() == 1) return materials[0];
    const double many = static_cast<double>(materials.size());
    double k = std::fmod(std::floor(at(which)), many);
    if (k < 0) k += many;  // below nought it counts from the end, as in recipe.py
    return materials[static_cast<std::size_t>(k)];
  }

  double* r = nullptr;
  Fault fault;

 private:
  static constexpr int kWorthIt = 4;  // fewer copies are sooner done one by one

  template <class Put>
  bool side_by_side(const Block& b, int n, Put& put) {
    const std::size_t below = plan_.constants.size() * kLanes, size = below + (static_cast<std::size_t>(plan_.registers) + 1) * kLanes;
    if (wide_->size() < size) wide_->resize(size);
    double* const w = wide_->data() + below;
    const auto lanes = [w](Reg k) { return w + static_cast<std::ptrdiff_t>(k) * kLanes; };
    const auto spread = [&](const std::vector<Reg>& uses) { for (const Reg k : uses) std::fill_n(lanes(k), kLanes, r[k]); };
    const Step* const code = plan_.code.data();
    spread(b.uses);
    bool begun = false;
    for (int first = 0; first < n; first += kLanes) {
      std::int64_t live[kLanes];
      for (int k = 0; k < kLanes; ++k) {
        lanes(b.i)[k] = first + k;
        live[k] = first + k < n ? -1 : 0;
      }
      Wrong what = Wrong::none;
      if (const Step* const at = run<kLanes>(code + b.each.from, code + b.each.to, w, seed_, live, what)) return told(at, what);
      const double* const when = lanes(b.when);
      bool some = false;
      for (int k = 0; k < kLanes; ++k) {
        live[k] = live[k] && when[k] != 0 ? -1 : 0;
        some |= live[k] != 0;
      }
      if (!some) continue;
      if (!begun) {
        if (!go(b.field_still)) return false;
        spread(b.field_uses);
        begun = true;
      }
      if (const Step* const at = run<kLanes>(code + b.field_each.from, code + b.field_each.to, w, seed_, live, what)) return told(at, what);
      stride_ = kLanes;
      for (int k = 0; k < kLanes; ++k)
        if (live[k]) {
          from_ = w + k;
          put(first + k, n);
        }
      from_ = r;
      stride_ = 1;
    }
    return true;
  }

  const Plan& plan_;
  const Ask& ask_;
  std::vector<double>* wide_;  // the registers of copies worked out side by side
  const double* from_ = nullptr;
  std::ptrdiff_t stride_ = 1;
  std::uint32_t seed_;
};

constexpr const char* kUnread = "no recipe has been read";

}  // namespace

// ---------------------------------------------------------------- what the game calls

Fault Json::read(std::string_view source, Json& out) {
  out = Json{};
  return Reader(source).read(out);
}
const Json* Json::find(std::string_view key) const {
  for (std::size_t k = keys.size(); k-- > 0;)  // of two with one name the last counts
    if (keys[k] == key) return &items[k];
  return nullptr;
}

void Ask::choose(std::string_view id, Value value) {
  for (Choice& c : chosen)
    if (c.id == id) { c.value = std::move(value); return; }
  chosen.push_back({std::string(id), std::move(value)});
}

Fault Recipe::read(std::string_view json, Recipe& out) {
  Json tree;
  if (Fault f = Json::read(json, tree)) return f;
  return read(tree, out);
}
Fault Recipe::read(const Json& json, Recipe& out) {
  auto plan = std::make_shared<Plan>();
  if (Fault f = Planner(*plan, json).read()) return f;
  out.plan_ = std::move(plan);
  return {};
}
std::string_view Recipe::id() const { return plan_ ? std::string_view(plan_->id) : std::string_view(); }
std::string_view Recipe::place() const { return plan_ ? std::string_view(plan_->place) : std::string_view(); }

Fault Recipe::settle(const Ask& ask, std::vector<Setting>& out) const {
  if (!plan_) return {kUnread};
  std::vector<double> registers;
  Turn t(*plan_, ask, registers);
  return t.settle(out) ? Fault{} : std::move(t.fault);
}

Fault Recipe::build(const Ask& ask, Built& out, List which, bool today) const {
  if (!plan_) return {kUnread};
  const Plan& plan = *plan_;
  out.parts.clear();
  out.rows_.clear();
  out.vecs_.clear();
  out.spans_.clear();
  out.labels_.clear();
  out.faces_.clear();
  if (out.plan_ != plan_) out.plan_ = plan_;
  Turn t(plan, ask, out.registers_, &out.wide_);
  if (!t.names(out.settings_)) return std::move(t.fault);

  std::size_t many = 0;  // the materials by their names, each once: the mesher then compares places alone
  out.material_of_.resize(plan.materials.size());
  for (std::size_t k = 0; k < plan.materials.size(); ++k) {
    const int param = plan.material_param[k];
    const std::string_view name = param < 0 ? std::string_view(plan.materials[k]) : out.settings_[static_cast<std::size_t>(param)].material;
    std::size_t at = 0;
    while (at < many && out.materials[at] != name) ++at;
    if (at == many) {
      if (many == out.materials.size()) out.materials.emplace_back();
      out.materials[many++] = name;
    }
    out.material_of_[k] = static_cast<int>(at);
  }
  out.materials.resize(many);
  const auto material = [&](int k) { return out.material_of_[static_cast<std::size_t>(k)]; };

  const std::vector<PartPlan>& parts = plan.parts[static_cast<std::size_t>(which)];
  for (std::size_t place = 0; place < parts.size(); ++place) {
    const PartPlan& p = parts[place];
    if (p.made.today == (today ? Today::skip : Today::only)) continue;
    if (!p.broken.empty()) return {"part " + std::to_string(place) + ": " + p.broken};
    std::span<const Row> points;
    std::span<const Vec> path;
    std::span<const std::span<const Row>> holes;
    const std::array<int, 6>* faces = nullptr;
    bool still = true, begun = false;
    for (const Cells& hole : p.holes) still &= hole.still;
    const bool done = t.copies(p.block, kMostCopies, [&](int i, int n) {
      Part& q = out.parts.emplace_back(p.made);
      q.copy = i;
      if (!q.moves.empty()) q.of = n;
      q.material = material(t.pick(p.material, p.pick));
      q.size = t.vec(p.size);
      q.at = t.vec(p.at);
      q.turn = t.vec(p.turn);
      q.round = t.at(p.round);
      for (const auto& [to, reg] : p.numbers) q.*to = t.at(reg);
      if (!begun || !p.points.still) points = t.cells(p.points, out.rows_);
      if (!begun || !p.path.still) path = t.cells(p.path, out.vecs_);
      if (!p.holes.empty() && (!begun || !still)) {
        std::span<const Row>* const all = out.spans_.take(p.holes.size());
        for (std::size_t k = 0; k < p.holes.size(); ++k) all[k] = t.cells(p.holes[k], out.rows_);
        holes = {all, p.holes.size()};
      }
      if (p.faces && !begun) {
        std::array<int, 6>* const all = out.faces_.take(1);
        for (std::size_t k = 0; k < 6; ++k) (*all)[k] = p.face[k] < 0 ? -1 : material(p.face[k]);
        faces = all;
      }
      if (p.label) {
        Label* const l = out.labels_.take(1);
        l->material = material(t.pick(p.label_material, p.label_pick));
        for (std::size_t k = 0; k < 4; ++k) l->at[k] = t.at(p.label_at[k]);
        q.label = l;
      }
      q.points = points;
      q.path = path;
      q.holes = holes;
      q.faces = faces;
      begun = true;
    });
    if (!done) return t.failed("part", place);
  }
  return {};
}

Fault Recipe::named(const Ask& ask, std::vector<Named>& out) const {
  out.clear();
  if (!plan_) return {kUnread};
  std::vector<double> registers;
  std::vector<Setting> settings;
  Turn t(*plan_, ask, registers);
  if (!t.names(settings)) return std::move(t.fault);
  const auto put = [&](std::string_view name, double v) {
    for (Named& n : out)
      if (n.name == name) { n.value = v; return; }
    out.push_back({name, v});
  };
  std::size_t params = 0;
  for (const ParamPlan& p : plan_->params) params += p.is != ParamPlan::Is::material;
  for (std::size_t k = 0; k <= plan_->names.size(); ++k) {
    if (k == params) {  // what the place gives stands between the parameters and the "let"
      if (ask.len) put("len", *ask.len);
      if (ask.turn) put("turn", *ask.turn);
    }
    if (k < plan_->names.size()) put(plan_->names[k].name, t.r[plan_->names[k].reg]);
  }
  return {};
}

Fault Recipe::details(const Ask& ask, Details& out) const {
  if (!plan_) return {kUnread};
  const Plan& plan = *plan_;
  out.clear.clear();
  out.moving.clear();
  out.lights.clear();
  out.anchors.clear();
  out.facts.clear();
  out.each.clear();
  out.vecs_.clear();
  if (out.plan_ != plan_) out.plan_ = plan_;
  Turn t(plan, ask, out.registers_);
  if (!t.names(out.settings_)) return std::move(t.fault);
  const double* const r = t.r;

  if (!t.go(plan.whole.first)) return std::move(t.fault);
  out.box = t.vec(plan.box);
  out.below = r[plan.below];
  for (const NamedPlan& n : plan.clear) out.clear.push_back({n.name, r[n.reg]});
  if (!plan.cuts) out.cut.reset();
  else if (out.cut) out.cut->clear();
  else out.cut.emplace();
  for (const NamedPlan& n : plan.cut) out.cut->push_back({n.name, r[n.reg]});

  for (std::size_t place = 0; place < plan.moving.size(); ++place) {
    const MovingPlan& m = plan.moving[place];
    std::span<const Vec> path;
    bool begun = false;
    const auto maybe = [&](Reg reg) { return reg == kNone ? std::optional<double>() : std::optional<double>(r[reg]); };
    const bool done = t.copies(m.block, kMostThings, [&](int i, int n) {
      Moving& q = out.moving.emplace_back(m.made);
      q.index = i;
      q.of = n;
      q.axis = t.vec(m.axis);
      q.at = t.vec(m.at);
      q.open = r[m.open];
      q.seconds = r[m.seconds];
      q.start = maybe(m.start);
      q.span = maybe(m.span);
      q.width = maybe(m.width);
      q.hold = maybe(m.hold);
      q.brake = maybe(m.brake);
      q.slow = maybe(m.slow);
      q.drag = maybe(m.drag);
      q.wet = maybe(m.wet);
      q.pool = maybe(m.pool);
      if (!begun || !m.path.still) path = t.cells(m.path, out.vecs_);
      q.path = path;
      if (!begun) {
        const auto it = std::find_if(out.each.begin(), out.each.end(), [&](const Each& e) { return e.id == q.id; });
        if (it == out.each.end()) out.each.push_back({q.id, n});
        else it->count = n;
      }
      begun = true;
    });
    if (!done) return t.failed("moving", place);
  }
  for (std::size_t place = 0; place < plan.lights.size(); ++place) {
    const LightPlan& l = plan.lights[place];
    if (!t.copies(l.block, kMostThings, [&](int i, int n) {
          const auto it = std::find_if(out.each.begin(), out.each.end(), [&](const Each& e) { return e.id == l.moves; });
          out.lights.push_back({t.vec(l.at), r[l.lumens], r[l.kelvin], r[l.cone], t.vec(l.turn), l.moves, it == out.each.end() ? 0 : i * it->count / n});
        })) return t.failed("light", place);
  }
  for (std::size_t place = 0; place < plan.anchors.size(); ++place) {
    const AnchorPlan& a = plan.anchors[place];
    if (!t.copies(a.block, kMostThings, [&](int, int) { out.anchors.push_back({a.id, a.kind, t.vec(a.at), r[a.face]}); })) return t.failed("anchor", place);
  }
  for (std::size_t place = 0; place < plan.facts.size(); ++place) {
    const FactPlan& f = plan.facts[place];
    if (!t.copies(f.block, 1, [&](int, int) { out.facts.push_back({f.id, r[f.is], f.unit}); })) return t.failed("fact", place);
  }
  return {};
}

Fault value(std::string_view formula, std::span<const Named> names, std::int64_t seed, double& out) {
  Plan plan;
  Compiler c(plan);
  c.straight();
  std::vector<double> given;
  for (const Named& n : names) {
    c.name(n.name, c.fresh(false, false));
    given.push_back(n.value);
  }
  const Reg reg = c.formula(formula);
  const Range all = c.settled();
  std::reverse(plan.constants.begin(), plan.constants.end());
  std::vector<double> registers;
  Ask ask;
  ask.seed = seed;
  Turn t(plan, ask, registers);
  std::copy(given.begin(), given.end(), t.r);
  if (!t.go(all)) return std::move(t.fault);
  out = t.r[reg];
  return {};
}

// ---------------------------------------------------------------- the sums shared with the mesher

double hashed(std::int64_t seed, std::int64_t k) { return chance(static_cast<std::uint32_t>(seed), static_cast<std::uint32_t>(k)); }
double rounded(double x) { return down(x + 0.5); }

/// Its edge strays less than half a millimetre near.
int sides(double radius, int level) {
  const int n = static_cast<int>(most(8, least(48, std::ceil(111 * std::sqrt(most(radius, 0))))));
  return level == 0 ? n : level == 1 ? std::max(6, n >> 1) : std::max(4, n >> 2);
}
int ball_sides(double radius, int level) {
  return level == 0 ? std::clamp(static_cast<int>(std::floor(sides(radius) * 0.36)) * 2, 12, 28) : level == 1 ? 10 : 6;
}
int eased(double round) { return round <= 0.006 ? 1 : round <= 0.02 ? 2 : round <= 0.045 ? 3 : 4; }
bool labelled(const Part& p) { return p.label && p.label->at[2] > p.label->at[0] && p.label->at[3] > p.label->at[1]; }

int lathe_sides(const Part& p, std::span<const Lined> outline, int level) {
  double wide = -std::numeric_limits<double>::infinity();
  for (const Lined& q : outline) wide = most(wide, q.x);
  return static_cast<int>(most(2, least(4096, std::ceil(sides(wide, level) * p.sweep / 360 - 1e-9))));  // no recipe turns so far: it only keeps the number whole
}

namespace {

/// The arc of a bowed edge, from (x, y) to the next point.
struct Bow {
  double x, y, cx, cy, radius, turn, way;
  int steps;
  Bow(const Row& from, double dx, double dy, double half, int level) : x(from[0]), y(from[1]) {
    const double b = std::fabs(from[3]);
    way = from[3] > 0 ? 1 : -1;
    radius = (half * half + b * b) / (2 * b);
    turn = 4 * std::atan(b / half);
    const double nx = way * dy / (2 * half), ny = -way * dx / (2 * half);
    cx = x + dx / 2 + nx * (b - radius);
    cy = y + dy / 2 + ny * (b - radius);
    steps = static_cast<int>(most(2, std::ceil(sides(radius, level) * turn / (2 * kPi) - 1e-9)));
  }
  void at(int j, double& ox, double& oy) const {  // from the arc's middle
    const double c = std::cos(turn * j / steps), s = way * std::sin(turn * j / steps);
    ox = (x - cx) * c - (y - cy) * s;
    oy = (x - cx) * s + (y - cy) * c;
  }
};

inline bool said(double v) { return !std::isnan(v); }  // a normal not yet known is "not a number"

}  // namespace

/// `round` eases a corner by an arc of that radius (held to what its two edges have room for); `bow` swells the edge to the next point
/// by that many metres, outwards where the outline runs anticlockwise. A corner beside a bowed edge is never rounded.
void flat(std::span<const Row> p, int level, bool closed, std::vector<Lined>& out, bool normals) {
  const std::size_t n = p.size();
  const double none = normals ? kUnset : 0;
  bool bowed = false;
  out.clear();
  for (std::size_t i = 0; i < n; ++i) {
    const double x = p[i][0], y = p[i][1], r = p[i][2], bow = p[i][3];
    const Row &before = p[(i + n - 1) % n], &after = p[(i + 1) % n];
    const bool inside = closed || (i > 0 && i + 1 < n);
    bool placed = false;
    if (r > 0 && inside && before[3] == 0 && bow == 0) {
      double ax = before[0] - x, ay = before[1] - y, bx = after[0] - x, by = after[1] - y;
      const double la = length(ax, ay), lb = length(bx, by);
      if (la > 1e-9 && lb > 1e-9) {
        ax /= la; ay /= la; bx /= lb; by /= lb;
        const double wide = std::acos(most(-1, least(1, ax * bx + ay * by)));
        if (wide > 1e-3 && wide < kPi - 1e-3) {
          const double half = std::tan(wide / 2), ra = closed || i > 1 ? before[2] : 0, rb = closed || i + 2 < n ? after[2] : 0;
          const double reach = least(least(r / half, la * r / (r + ra)), lb * r / (r + rb));
          const double ease = reach * half, turn = kPi - wide, mx = ax + bx, my = ay + by, lm = length(mx, my), far = ease / std::sin(wide / 2);
          const double cx = x + mx / lm * far, cy = y + my / lm * far, sx = x + ax * reach - cx, sy = y + ay * reach - cy;
          const double way = ay * bx - ax * by > 0 ? 1 : -1;
          const int steps = static_cast<int>(most(1, std::ceil(sides(ease, level) * turn / (2 * kPi) - 1e-9)));
          for (int j = 0; j <= steps; ++j) {
            const double c = std::cos(turn * j / steps), s = way * std::sin(turn * j / steps), dx = sx * c - sy * s, dy = sx * s + sy * c;
            const double nx = way * dx / ease, ny = way * dy / ease;
            out.push_back({cx + dx, cy + dy, nx, ny, nx, ny});
          }
          placed = true;
        }
      }
    }
    if (!placed) out.push_back({x, y, none, none, none, none});
    if (bow != 0 && (closed || i + 1 < n)) {
      const double dx = after[0] - x, dy = after[1] - y, half = length(dx, dy) / 2;
      if (half > 1e-9) {
        const Bow arc(p[i], dx, dy, half, level);
        double ox = 0, oy = 0;
        arc.at(0, ox, oy);
        out.back().out_x = arc.way * ox / arc.radius;
        out.back().out_y = arc.way * oy / arc.radius;
        for (int j = 1; j < arc.steps; ++j) {
          arc.at(j, ox, oy);
          const double nx = arc.way * ox / arc.radius, ny = arc.way * oy / arc.radius;
          out.push_back({arc.cx + ox, arc.cy + oy, nx, ny, nx, ny});
        }
        bowed = true;
      }
    }
  }
  if (out.empty()) return;
  // Two points in one place make one: each is held against the one drawn before it, kept or not.
  std::size_t m = 0;
  double bx = out.back().x, by = out.back().y;
  for (std::size_t k = 0; k < out.size(); ++k) {
    const Lined q = out[k];
    if ((k == 0 && !closed) || length(q.x - bx, q.y - by) > 1e-7) out[m++] = q;
    bx = q.x;
    by = q.y;
  }
  out.resize(m);
  if (!normals || m == 0) return;
  if (bowed)  // the normal with which a bowed edge arrives at its last point
    for (std::size_t i = 0; i < n; ++i) {
      const Row &from = p[i], &to = p[(i + 1) % n];
      const double dx = to[0] - from[0], dy = to[1] - from[1], half = length(dx, dy) / 2;
      if (from[3] == 0 || !(closed || i + 1 < n) || !(half > 1e-9)) continue;
      const auto q = std::find_if(out.begin(), out.end(), [&](const Lined& k) { return k.x == to[0] && k.y == to[1]; });
      if (q == out.end()) continue;
      const Bow arc(from, dx, dy, half, level);
      double ox = 0, oy = 0;
      arc.at(arc.steps, ox, oy);
      q->in_x = arc.way * ox / arc.radius;
      q->in_y = arc.way * oy / arc.radius;
    }
  struct Normal { double x, y; };
  const auto edge = [&](std::size_t k) {
    const Lined &a = out[k], &b = out[(k + 1) % m];
    const double dx = b.x - a.x, dy = b.y - a.y, l = length(dx, dy), long_ = l == 0 ? 1 : l;
    return Normal{dy / long_, -dx / long_};
  };
  Normal a = closed ? edge(m - 1) : edge(0);
  for (std::size_t k = 0; k < m; ++k) {
    Lined& q = out[k];
    const Normal b = k + 1 < m || closed ? edge(k) : a;  // an open line ends with the normal of its last edge
    const bool in = said(q.in_x), away = said(q.out_x);
    if (!in && !away && (closed || (k > 0 && k + 1 < m)) && !(a.x * b.x + a.y * b.y < 0.766)) {  // a turn under 40 degrees is drawn as a curve
      const double l = length(a.x + b.x, a.y + b.y);
      q.in_x = q.out_x = (a.x + b.x) / l;
      q.in_y = q.out_y = (a.y + b.y) / l;
    } else {
      if (!in) { q.in_x = a.x; q.in_y = a.y; }
      if (!away) { q.out_x = b.x; q.out_y = b.y; }
    }
    a = b;
  }
}

bool ring(std::span<const Vec> path) {
  if (path.size() <= 3) return false;
  for (std::size_t k = 0; k < 3; ++k)
    if (!(std::fabs(path.front()[k] - path.back()[k]) < 1e-9)) return false;
  return true;
}

bool bent(std::span<const Vec> path, double bend, int level, std::vector<Vec>& out) {
  out.clear();
  const bool loop = ring(path);
  const std::span<const Vec> p = loop ? path.first(path.size() - 1) : path;
  const std::size_t n = p.size();
  for (std::size_t i = 0; i < n; ++i) {
    const Vec q = p[i];
    if (bend <= 0 || !(loop || (i > 0 && i + 1 < n))) { out.push_back(q); continue; }
    Vec a = p[(i + n - 1) % n], b = p[(i + 1) % n], m{}, c{}, s{}, e{};
    for (std::size_t k = 0; k < 3; ++k) { a[k] -= q[k]; b[k] -= q[k]; }
    const double la = std::sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]), lb = std::sqrt(b[0] * b[0] + b[1] * b[1] + b[2] * b[2]);
    const double wide = std::acos(most(-1, least(1, (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / most(la * lb, 1e-12))));
    if (!(1e-2 < wide && wide < kPi - 1e-2)) { out.push_back(q); continue; }
    if (la == 0 || lb == 0) return false;
    for (std::size_t k = 0; k < 3; ++k) { a[k] /= la; b[k] /= lb; m[k] = a[k] + b[k]; }
    const double half = std::tan(wide / 2), reach = least(least(bend / half, la * (loop || i > 1 ? 0.5 : 1.0)), lb * (loop || i + 2 < n ? 0.5 : 1.0));
    const double turn = kPi - wide;
    const int steps = static_cast<int>(most(1, std::ceil(sides(reach * half, level) * turn / (2 * kPi) / (level == 0 ? 1 : 2) - 1e-9)));
    const double lm = std::sqrt(m[0] * m[0] + m[1] * m[1] + m[2] * m[2]), far = reach * half / std::sin(wide / 2);
    for (std::size_t k = 0; k < 3; ++k) {
      c[k] = q[k] + m[k] / lm * far;
      s[k] = q[k] + a[k] * reach - c[k];
      e[k] = q[k] + b[k] * reach - c[k];
    }
    for (int j = 0; j <= steps; ++j) {
      const double t = turn * j / steps, u = std::sin(turn - t) / std::sin(turn), v = std::sin(t) / std::sin(turn);
      out.push_back({c[0] + s[0] * u + e[0] * v, c[1] + s[1] * u + e[1] * v, c[2] + s[2] * u + e[2] * v});
    }
  }
  if (loop) out.push_back(Vec(out.front()));
  return true;
}

namespace {

/// Turns points about X, then Y, then Z; the sines are worked out once.
struct Turner {
  explicit Turner(const Vec& turn) {
    for (std::size_t k = 0; k < 3; ++k) {
      on[k] = turn[k] != 0;
      if (on[k]) { c[k] = std::cos(turn[k] * kRad); s[k] = std::sin(turn[k] * kRad); }
    }
  }
  Vec operator()(Vec v) const {
    auto& [x, y, z] = v;
    if (on[0]) { const double Y = y * c[0] - z * s[0]; z = y * s[0] + z * c[0]; y = Y; }
    if (on[1]) { const double X = x * c[1] + z * s[1]; z = -x * s[1] + z * c[1]; x = X; }
    if (on[2]) { const double X = x * c[2] - y * s[2]; y = x * s[2] + y * c[2]; x = X; }
    return v;
  }
  bool on[3];
  double c[3] = {1, 1, 1}, s[3] = {};
};

/// Calls `put` with every point a part reaches.
template <class Put>
Fault reach(const Part& p, std::vector<Lined>& line, Put put) {
  const Vec& s = p.size;
  Vec middle = p.at;
  const Turner turn(p.turn);
  const auto local = [&](double x, double y, double z) {
    const Vec q = turn({x, y, z});
    put(Vec{middle[0] + q[0], middle[1] + q[1], middle[2] + q[2]});
  };
  constexpr double both[] = {-1, 1};
  switch (p.shape) {
    case Shape::box: case Shape::puff:
      middle[1] += s[1] / 2;
      for (const double x : both) for (const double y : both) for (const double z : both) local(x * s[0] / 2, y * s[1] / 2, z * s[2] / 2);
      break;
    case Shape::cyl:
      middle[1] += s[1] / 2;
      for (int a = 0; a < 16; ++a) {
        const double c = std::cos(a * kPi / 8), n = std::sin(a * kPi / 8);
        local(s[0] * c, -s[1] / 2, s[0] * n);
        local(s[2] * c, s[1] / 2, s[2] * n);
      }
      break;
    case Shape::ball:
      for (std::size_t axis = 0; axis < 3; ++axis)
        for (const double d : both) {
          Vec q = p.at;
          q[axis] += d * s[0];
          put(q);
        }
      break;
    case Shape::prism: {
      double area = 0;
      for (std::size_t k = 0; k < p.points.size(); ++k) {
        const Row &a = p.points[(k + p.points.size() - 1) % p.points.size()], &b = p.points[k];
        area += a[0] * b[1] - b[0] * a[1];
      }
      if (area < 0) return {"part " + std::to_string(p.part) + ": a prism's outline runs anticlockwise"};
      flat(p.points, 0, true, line, false);
      for (const Lined& q : line) for (const double z : both) local(q.x, q.y, z * s[0] / 2);
      break;
    }
    case Shape::lathe:
      flat(p.points, 0, false, line, false);
      for (int a = 0; a < 17; ++a) {
        const double c = std::cos(a * p.sweep / 16 * kRad), n = -std::sin(a * p.sweep / 16 * kRad);
        for (const Lined& q : line) local(q.x * p.oval * c, q.y, q.x * n);
      }
      break;
    case Shape::tube: {
      double r = p.radius;
      for (const Row& q : p.points) r = most(r, most(std::fabs(q[0]), std::fabs(q[1])));
      if (!p.points.empty()) flat(p.points, 0, true, line, false);  // an arc may rise beyond its points
      else line.clear();
      for (const Lined& q : line) r = most(r, most(std::fabs(q.x), std::fabs(q.y)));
      for (const Vec& q : p.path) for (const double x : both) for (const double y : both) for (const double z : both) local(q[0] + x * r, q[1] + y * r, q[2] + z * r);
      break;
    }
    case Shape::skin: {  // its outer line, without the folds
      std::vector<SkinRow> rows;
      if (skinned(p, 0, rows) == 0) return {"part " + std::to_string(p.part) + ": a skin has a ring for each point of its path"};
      for (const SkinRow& row : rows)
        for (int a = 0; a < 16; ++a) {
          const Vec q = on_skin(p, row, a * std::numbers::pi / 8, 0);
          local(q[0], q[1], q[2]);
        }
      break;
    }
    case Shape::shell: {
      Net net;
      if (!shelled(p, 0, net)) return {"part " + std::to_string(p.part) + ": a shell has `across` points in each row, two at least, and two rows at least"};
      for (const double back : {0.0, s[0]})
        for (std::size_t k = 0; k < net.at.size(); ++k) local(net.at[k][0] - net.normal[k][0] * back, net.at[k][1] - net.normal[k][1] * back, net.at[k][2] - net.normal[k][2] * back);
      break;
    }
    case Shape::sheet: {
      const Row &a = p.points[0], &b = p.points[1], &c = p.points[2], &d = p.points[3];
      if (p.flat) {  // a plain panel between four corners: its own thickness counts
        const double thick = p.given & kThick ? p.thick : s[0];
        const auto less = [](const Row& q, const Row& o) { return Vec{q[0] - o[0], q[1] - o[1], q[2] - o[2]}; };
        const auto corner = [&](const Row& q, const Vec& u, const Vec& w) {
          const Vec across = {w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]};
          double l = std::sqrt(across[0] * across[0] + across[1] * across[1] + across[2] * across[2]);
          if (l == 0) l = 1;
          for (const double way : both) local(q[0] + across[0] / l * way * thick / 2, q[1] + across[1] / l * way * thick / 2, q[2] + across[2] / l * way * thick / 2);
        };
        corner(a, less(b, a), less(d, a));
        corner(b, less(b, a), less(c, b));
        corner(c, less(c, d), less(c, b));
        corner(d, less(c, d), less(d, a));
        break;
      }
      for (int i = 0; i < 7; ++i)
        for (int j = 0; j < 7; ++j) {
          const double u = i / 6.0, v = j / 6.0;
          const auto at = [&](std::size_t k) { return (a[k] * (1 - u) + b[k] * u) * (1 - v) + (d[k] * (1 - u) + c[k] * u) * v; };
          local(at(0), at(1) - p.sag * 16 * u * (1 - u) * v * (1 - v), at(2));
        }
      break;
    }
    case Shape::card:
      for (const double x : both) for (const double y : {0.0, 1.0}) local(x * s[0] / 2, y * s[1], 0);
      break;
  }
  return {};
}

}  // namespace

Vec turned(const Vec& v, const Vec& turn) { return Turner(turn)(v); }

Fault corners(const Part& p, std::vector<Vec>& out) {
  std::vector<Lined> line;
  return reach(p, line, [&](const Vec& q) { out.push_back(q); });
}

Fault bounds(std::span<const Part> parts, Bounds& out) {
  if (parts.empty()) return {"nothing is left of it"};
  constexpr double far = std::numeric_limits<double>::infinity();
  Vec low = {far, far, far}, high = {-far, -far, -far};
  std::vector<Lined> line;
  for (const Part& p : parts)
    if (Fault f = reach(p, line, [&](const Vec& q) {
          for (std::size_t k = 0; k < 3; ++k) { low[k] = least(low[k], q[k]); high[k] = most(high[k], q[k]); }
        }))
      return f;
  out = {low, high};
  return {};
}

int triangles(const Part& p, int level) {
  const Vec& s = p.size;
  const bool near = level == 0;
  const int hidden = static_cast<int>(p.hide.size());
  std::vector<Lined> line;
  const auto many = [&](std::span<const Row> points, bool closed) { flat(points, level, closed, line, false); return static_cast<int>(line.size()); };
  switch (p.shape) {
    case Shape::box: {
      const int label = labelled(p) ? 2 : 0;
      if (near && p.bow > 0) {  // a front that swells: three faces across it
        int less = 0;
        for (const Side h : p.hide) less += h == Side::top || h == Side::bottom ? 4 : 2;
        return label + 20 - less;
      }
      const int e = near && p.round > 0 ? eased(p.round) : 0;
      return label + 12 + 24 * e + 8 * e * e - 2 * hidden;
    }
    case Shape::cyl: return (near && p.round > 0 ? 8 : 4) * sides(most(s[0], s[2]), level) - 4;
    case Shape::ball: {
      const int n = ball_sides(s[0], level);
      return 2 * n * (n / 2 - 1);
    }
    case Shape::puff: {
      const double least = std::min({p.size[0], p.size[1], p.size[2]}) / 2;
      const bool plump = std::min(p.round > 0 ? p.round : least * 0.6, least * 0.98) > 0.035;
      return near ? (plump ? 640 : 336) + (p.seam > 0 ? (plump ? 256 : 192) : 0) : level == 1 ? 108 : 12;
    }
    case Shape::prism: {
      const int holes = static_cast<int>(p.holes.size());
      int n = many(p.points, true);
      for (const auto& h : p.holes) n += many(h, true);
      return 2 * n + 2 * (n - 2 + 2 * holes) + (near && p.round > 0 ? 4 * n : 0);
    }
    case Shape::lathe: {
      const int n = many(p.points, false);
      return 2 * (n - 1) * lathe_sides(p, line, level) + (p.sweep >= 360 ? 0 : 2 * (n - 2));
    }
    case Shape::tube: {
      std::vector<Vec> path;
      if (!bent(p.path, p.bend, level, path)) return -1;
      const int n = tube_sides(p, level);
      return 2 * n * (static_cast<int>(path.size()) - 1) + (ring(path) ? 0 : 2 * (n - 2));
    }
    case Shape::skin: {
      std::vector<SkinRow> rows;
      const int n = skinned(p, level, rows);
      if (n == 0) return -1;
      int caps = 2;
      for (const Side end : {Side::bottom, Side::top})
        if (std::find(p.hide.begin(), p.hide.end(), end) != p.hide.end()) --caps;
      return 2 * n * (static_cast<int>(rows.size()) - 1) + n * caps;
    }
    case Shape::shell: {
      Net net;
      if (!shelled(p, level, net)) return -1;
      const auto shown = [&](std::initializer_list<Side> sides) {
        int n = 0;
        for (const Side side : sides) n += std::find(p.hide.begin(), p.hide.end(), side) == p.hide.end();
        return n;
      };
      const int up = static_cast<int>(net.rows) - 1, over = static_cast<int>(net.wide) - 1;
      const auto same = [&](std::size_t a, std::size_t b) { return net.at[a][0] == net.at[b][0] && net.at[a][1] == net.at[b][1] && net.at[a][2] == net.at[b][2]; };
      int seen = 0;
      for (std::size_t r = 0; r + 1 < net.rows; ++r)
        for (std::size_t c = 0; c + 1 < net.wide; ++c) {
          const std::size_t k = r * net.wide + c, across = k + net.wide + 1;
          if (same(k, across)) continue;  // where corners meet in one point there is nothing to see
          seen += !(same(k, k + 1) || same(k + 1, across));
          seen += !(same(k, k + net.wide) || same(k + net.wide, across));
        }
      return seen * shown({Side::front, Side::back}) + (net.along ? 0 : 2 * over * shown({Side::bottom, Side::top})) + (net.around ? 0 : 2 * up * shown({Side::left, Side::right}));
    }
    case Shape::sheet: return p.flat ? (near ? 12 : level == 1 ? 4 : 2) : near ? 192 : level == 1 ? 16 : 2;
    case Shape::card: return 2;
  }
  return 0;
}

int skin_folds(const Part& p) { return static_cast<int>(most(0, least(512, rounded(p.folds)))); }

int skinned(const Part& p, int level, std::vector<SkinRow>& rows) {
  rows.clear();
  const std::size_t m = p.path.size();
  if (m < 2 || p.points.size() != m) return 0;
  const int steps = static_cast<int>(most(1, least(8, rounded(p.steps))));
  using Ring = std::array<double, 7>;
  std::vector<Ring> v(m), slope(m);
  std::vector<double> h(m - 1);
  double wide = -std::numeric_limits<double>::infinity();
  for (std::size_t i = 0; i < m; ++i) {
    const Vec& q = p.path[i];
    const Row& o = p.points[i];
    v[i] = {q[0], q[1], q[2], o[0], o[1], o[2] > 0 ? o[2] : o[1], o[3]};
    wide = most(wide, most(v[i][3], most(v[i][4], v[i][5])));
  }
  for (std::size_t i = 0; i + 1 < m; ++i) {
    double sum = 0;
    for (std::size_t k = 0; k < 6; ++k) sum += (v[i + 1][k] - v[i][k]) * (v[i + 1][k] - v[i][k]);
    h[i] = most(1e-6, std::sqrt(std::sqrt(sum)));
  }
  for (std::size_t i = 0; i < m; ++i)
    for (std::size_t k = 0; k < 7; ++k) {
      const std::size_t j = i == 0 ? 0 : m - 2;
      slope[i][k] = i == 0 || i == m - 1 ? (v[j + 1][k] - v[j][k]) / h[j]
                                         : ((v[i][k] - v[i - 1][k]) / h[i - 1] * h[i] + (v[i + 1][k] - v[i][k]) / h[i] * h[i - 1]) / (h[i - 1] + h[i]);
    }
  const auto long_ = [](const Vec& d) { return std::sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); };
  Vec way = {0, 1, 0}, front{}, last{};
  for (std::size_t i = 0; i + 1 < m; ++i) {
    const Vec d = {v[i + 1][0] - v[i][0], v[i + 1][1] - v[i][1], v[i + 1][2] - v[i][2]};
    if (const double l = long_(d); l > 1e-9) {
      way = {d[0] / l, d[1] / l, d[2] / l};
      break;
    }
  }
  double run = 0;
  bool begun = false;
  for (std::size_t i = 0; i + 1 < m; ++i)
    for (int j = 0; j < steps + (i == m - 2 ? 1 : 0); ++j) {
      const double u = static_cast<double>(j) / steps, u2 = u * u, u3 = u2 * u;
      double a = 2 * u3 - 3 * u2 + 1, b = (u3 - 2 * u2 + u) * h[i], e = (u3 - u2) * h[i];
      const double c = 3 * u2 - 2 * u3;
      Ring q{};
      for (std::size_t k = 0; k < 7; ++k) q[k] = a * v[i][k] + b * slope[i][k] + c * v[i + 1][k] + e * slope[i + 1][k];
      a = 6 * u2 - 6 * u;
      b = (3 * u2 - 4 * u + 1) * h[i];
      e = (3 * u2 - 2 * u) * h[i];
      Vec d{};
      for (std::size_t k = 0; k < 3; ++k) d[k] = a * v[i][k] + b * slope[i][k] - a * v[i + 1][k] + e * slope[i + 1][k];
      if (const double l = long_(d); l > 1e-9) way = {d[0] / l, d[1] / l, d[2] / l};
      if (!begun) front = std::fabs(way[2]) > 0.9 ? Vec{0, 1, 0} : Vec{0, 0, 1};
      const double on = front[0] * way[0] + front[1] * way[1] + front[2] * way[2];
      const Vec f = {front[0] - way[0] * on, front[1] - way[1] * on, front[2] - way[2] * on};
      if (const double l = long_(f); l > 1e-6) front = {f[0] / l, f[1] / l, f[2] / l};
      const Vec o = {q[0], q[1], q[2]};
      if (begun) run += long_({o[0] - last[0], o[1] - last[1], o[2] - last[2]});
      last = o;
      begun = true;
      rows.push_back({o, {way[1] * front[2] - way[2] * front[1], way[2] * front[0] - way[0] * front[2], way[0] * front[1] - way[1] * front[0]}, front, way,
                      most(0.0004, q[3]), most(0.0004, q[4]), most(0.0004, q[5]), most(0, least(0.95, q[6])), run});
    }
  if (const double twist = p.twist * kRad; twist != 0 && run > 0)
    for (SkinRow& w : rows) {
      const double c = std::cos(twist * w.run / run), e = std::sin(twist * w.run / run);
      const Vec a = w.a, f = w.f;
      for (std::size_t k = 0; k < 3; ++k) {
        w.a[k] = a[k] * c + f[k] * e;
        w.f[k] = f[k] * c - a[k] * e;
      }
    }
  int n = static_cast<int>(p.given & kAround ? most(4, least(64, rounded(p.around))) : most(8, least(32, std::ceil(70 * std::sqrt(most(wide, 0)) - 1e-9))));
  const int folds = skin_folds(p);
  if (level == 2) n = std::max(4, n >> 2);
  else if (folds) {
    const int each = folds * (level == 0 ? 4 : 2);
    n = each * static_cast<int>(most(1, std::ceil((level == 0 ? n : n / 2.0) / each - 1e-9)));
  } else if (level == 1) n = std::max(6, n >> 1);
  if (const int stride = level == 0 ? 1 : level == 1 ? (steps + 1) >> 1 : steps; stride > 1) {
    std::size_t kept = 0;
    for (std::size_t k = 0; k < rows.size(); ++k)
      if (static_cast<int>(k) % steps % stride == 0) rows[kept++] = rows[k];
    rows.resize(kept);
  }
  return n;
}

Vec on_skin(const Part& p, const SkinRow& row, double turn, int folds) {
  double c = std::cos(turn), s = std::sin(turn);
  if (std::fabs(c) < 1e-9) c = 0;
  if (std::fabs(s) < 1e-9) s = 0;
  const double square = most(0, least(1, p.square)), deep = folds ? 1 - row.fold * (0.5 - 0.5 * std::cos(folds * turn)) : 1;
  if (square > 0) {
    const double e = 1 - 0.75 * square;
    c = std::copysign(std::pow(std::fabs(c), e), c);
    s = std::copysign(std::pow(std::fabs(s), e), s);
  }
  const double x = row.x * c * deep, z = (s >= 0 ? row.z : row.y) * s * deep + p.cup * row.x * c * c;
  return {row.o[0] + row.a[0] * x + row.f[0] * z, row.o[1] + row.a[1] * x + row.f[1] * z, row.o[2] + row.a[2] * x + row.f[2] * z};
}

namespace {

double size_of(const Vec& v) { return std::sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); }
Vec less(const Vec& a, const Vec& b) { return {a[0] - b[0], a[1] - b[1], a[2] - b[2]}; }
Vec crossed(const Vec& a, const Vec& b) { return {a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]}; }

/// recipe.py `eased_line`: a smooth line through the points `line[from + step * i]`, put after what `out` holds. `by`: the line whose lengths it
/// goes by, where `line` holds something else that goes along it.
void eased_line(const std::vector<Vec>& line, std::size_t from, std::size_t step, std::size_t m, int steps, bool closed, std::vector<Vec>& out,
                const std::vector<Vec>& by) {
  const auto at = [&](std::size_t i) -> const Vec& { return line[from + step * i]; };
  std::vector<double> h(m - 1);
  std::vector<Vec> way(m - 1), slope(m);
  for (std::size_t i = 0; i + 1 < m; ++i) {
    const Vec l = less(by[from + step * (i + 1)], by[from + step * i]), d = less(at(i + 1), at(i));
    h[i] = most(1e-6, std::sqrt(std::sqrt(l[0] * l[0] + l[1] * l[1] + l[2] * l[2])));
    way[i] = {d[0] / h[i], d[1] / h[i], d[2] / h[i]};
  }
  for (std::size_t i = 0; i < m; ++i) {
    const std::size_t j = i ? i - 1 : m - 2, l = i < m - 1 ? i : 0;
    if ((i > 0 && i < m - 1) || closed)
      for (std::size_t k = 0; k < 3; ++k) slope[i][k] = (way[j][k] * h[l] + way[l][k] * h[j]) / (h[j] + h[l]);
  }
  if (!closed) {
    slope[0] = way[0];
    slope[m - 1] = way[m - 2];
    if (m > 2)
      for (std::size_t k = 0; k < 3; ++k) {
        slope[0][k] = 2 * way[0][k] - slope[1][k];
        slope[m - 1][k] = 2 * way[m - 2][k] - slope[m - 2][k];
      }
  }
  for (std::size_t i = 0; i + 1 < m; ++i)
    for (int j = 0; j < steps; ++j) {
      const double u = static_cast<double>(j) / steps, u2 = u * u, u3 = u2 * u;
      const double a = 2 * u3 - 3 * u2 + 1, b = (u3 - 2 * u2 + u) * h[i], c = 3 * u2 - 2 * u3, e = (u3 - u2) * h[i];
      Vec q{};
      for (std::size_t k = 0; k < 3; ++k) q[k] = a * at(i)[k] + b * slope[i][k] + c * at(i + 1)[k] + e * slope[i + 1][k];
      out.push_back(q);
    }
  out.push_back(at(m - 1));
}

}  // namespace

bool shelled(const Part& p, int level, Net& out) {
  const double said = rounded(p.across);
  if (!(said >= 2) || !(said * 2 <= static_cast<double>(p.path.size()))) return false;
  const std::size_t n = static_cast<std::size_t>(said), m = p.path.size() / n;
  if (n * m != p.path.size() || (!p.points.empty() && p.points.size() != p.path.size())) return false;
  const int steps = p.flat ? 1 : static_cast<int>(most(1, least(8, rounded(p.steps))));
  const auto same = [](const Vec& a, const Vec& b) { return std::fabs(a[0] - b[0]) < 1e-6 && std::fabs(a[1] - b[1]) < 1e-6 && std::fabs(a[2] - b[2]) < 1e-6; };
  const std::vector<Vec> net(p.path.begin(), p.path.end());
  out.around = out.along = true;
  for (std::size_t r = 0; r < m; ++r) out.around = out.around && same(net[r * n], net[r * n + n - 1]);
  for (std::size_t c = 0; c < n; ++c) out.along = out.along && same(net[c], net[(m - 1) * n + c]);
  const std::size_t wide = (n - 1) * static_cast<std::size_t>(steps) + 1, high = (m - 1) * static_cast<std::size_t>(steps) + 1;
  std::vector<Vec> rows, columns;
  rows.reserve(m * wide);
  columns.reserve(wide * high);
  for (std::size_t r = 0; r < m; ++r) eased_line(net, r * n, 1, n, steps, out.around, rows, net);
  for (std::size_t c = 0; c < wide; ++c) eased_line(rows, c, wide, m, steps, out.along, columns, rows);
  std::vector<Vec> places, lines, all;  // its place in the picture bends as the net does
  for (const Row& q : p.points) places.push_back({q[0], q[1], 0});
  if (!places.empty()) {
    for (std::size_t r = 0; r < m; ++r) eased_line(places, r * n, 1, n, steps, out.around, lines, net);
    for (std::size_t c = 0; c < wide; ++c) eased_line(lines, c, wide, m, steps, out.along, all, rows);
  }
  const std::size_t each = static_cast<std::size_t>(steps), stride = level == 0 ? 1 : level == 1 ? (each + 1) >> 1 : each;
  out.at.clear();
  out.laid.clear();
  out.rows = 0;
  for (std::size_t r = 0; r < high; ++r) {
    if (r % each % stride) continue;
    ++out.rows;
    for (std::size_t c = 0; c < wide; ++c)
      if (c % each % stride == 0) {
        out.at.push_back(columns[c * high + r]);
        if (!all.empty()) out.laid.push_back(all[c * high + r]);
      }
  }
  const std::size_t R = out.rows, C = out.wide = out.at.size() / R;
  const std::vector<Vec>& P = out.at;
  const auto way = [&](std::size_t from, std::size_t step, std::size_t k, std::size_t many, bool closed) -> Vec {  // at the ends as an arc would go on
    const auto get = [&](std::size_t i) -> const Vec& { return P[from + step * i]; };
    if (k > 0 && k < many - 1) return less(get(k + 1), get(k - 1));
    if (closed) return less(get(1), get(many - 2));
    const Vec &a = get(k == 0 ? 0 : many - 1), &b = get(k == 0 ? 1 : many - 2);
    Vec d = less(b, a);
    if (many > 2) {
      const Vec& c = get(k == 0 ? 2 : many - 3);
      for (std::size_t i = 0; i < 3; ++i) d[i] = 4 * b[i] - 3 * a[i] - c[i];
    }
    return k == 0 ? d : Vec{-d[0], -d[1], -d[2]};
  };
  const Vec whole = crossed(less(P[R * C - 1], P[0]), less(P[(R - 1) * C], P[C - 1]));
  out.normal.clear();
  out.over.clear();
  out.up.clear();
  for (std::size_t r = 0; r < R; ++r)
    for (std::size_t c = 0; c < C; ++c) {
      Vec t = way(r * C, 1, c, C, out.around), s = way(c, C, r, R, out.along);
      if (size_of(t) < 1e-9) t = way((r < R - 1 ? r + 1 : r - 1) * C, 1, c, C, out.around);  // a row drawn together in one point: as the next one goes
      if (size_of(s) < 1e-9) s = way(c < C - 1 ? c + 1 : c - 1, C, r, R, out.along);
      Vec v = crossed(t, s);
      if (size_of(v) < 1e-14) v = size_of(whole) > 1e-14 ? whole : Vec{0, 0, 1};
      const double l = size_of(v);
      out.normal.push_back({v[0] / l, v[1] / l, v[2] / l});
      out.over.push_back(t);
      out.up.push_back(s);
    }
  const std::size_t rims[4][3] = {{0, 1, C}, {(R - 1) * C, 1, C}, {0, C, R}, {C - 1, C, R}};
  for (const auto& [from, step, many] : rims) {  // a rim drawn together in one point looks one way
    bool one = true;
    Vec v{};
    for (std::size_t j = 0; j < many; ++j) {
      const std::size_t k = from + step * j;
      one = one && size_of(less(P[k], P[from])) < 1e-9;
      for (std::size_t i = 0; i < 3; ++i) v[i] += out.normal[k][i];
    }
    if (const double l = size_of(v); one && l > 1e-9)
      for (std::size_t j = 0; j < many; ++j) out.normal[from + step * j] = {v[0] / l, v[1] / l, v[2] / l};
  }
  return true;
}

int tube_sides(const Part& p, int level) {
  if (!p.points.empty()) {  // a moulding: its own outline drawn along the path
    std::vector<Lined> line;
    flat(p.points, level, true, line, false);
    return static_cast<int>(line.size());
  }
  if (p.section != Section::round) return level == 0 ? 8 : 4;
  const int n = static_cast<int>(most(6, least(16, std::ceil(90 * std::sqrt(most(p.radius, 0))))));
  return level == 0 ? n : level == 1 ? std::max(4, n >> 1) : 3;
}

}  // namespace city::objects::recipes
