// The finish of a mesh, studio/js/wear.js in C++: what no recipe has to say for itself. It takes the triangles of any object and
//   1. rounds every edge that stands free, as wide as its material asks; where the material is old the width changes along the edge: that is a chipped edge;
//   2. cuts broad old faces smaller and lets them lie uneven;
//   3. gives every corner four masks for the layered shader: openness, edge, sky, a number of the part's own.
// It never goes over the triangles the object may have. While a handle is dragged the bare mesh will do: finish it when the hand rests, on any thread.
#pragma once
#include <cstdint>
#include <functional>
#include <memory>
#include <span>
#include <string_view>

#include "mesh.h"

namespace city::objects::recipes {

/// How a material is finished: `wear`, `weather` and `soft` of objects/materials.json. Metres.
struct Wear {
  double round = 0, chip = 0, uneven = 0;
  bool masks = false;  // it has weather: its corners are asked how open they lie
  bool soft = false;   // a tuft: lit as the ground it stands on
  bool crown = false;  // the leaves of one crown: lit as the body they make together, darker within
  /// What a material is rounded by when it does not say so itself.
  static double usual_round(std::string_view finish);
};

struct Want {
  double most = 1e9;  // triangles the object may have at this level
  int level = 0;      // 0: everything; 1: great breaks, uneven walls and masks; 2: masks
  std::uint32_t seed = 1;
  bool grounded = true;  // it stands on the ground at y = 0
};

/// Keep it and use it again: its memory is used again.
class Finisher {
 public:
  Finisher();
  ~Finisher();
  Finisher(Finisher&&) noexcept;
  Finisher& operator=(Finisher&&) noexcept;

  /// `of`: the wear of a material, by its name without the colour after '#'.
  void make(const Mesh& mesh, const std::function<Wear(std::string_view)>& of, const Want& want = {});
  void make(std::span<const Bucket> buckets, std::span<const Span> spans, const std::function<Wear(std::string_view)>& of, const Want& want = {});  // of a Run
  std::span<const Bucket> buckets() const;  // with `colour`: openness, edge, sky, own; four bytes a corner
  std::size_t triangles() const;

 private:
  class Work;
  std::unique_ptr<Work> work_;
};

}  // namespace city::objects::recipes
