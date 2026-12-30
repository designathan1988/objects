// A run as one body, studio/js/run.js in C++: the straights, corners and ends of a wall are made one by one, cut where two of them would stand in each
// other, their textures led on along the whole path, openings bitten out, and put together. The Finisher then sees one wall without a seam.
#pragma once
#include <array>
#include <limits>
#include <span>
#include <vector>

#include "mesh.h"

namespace city::objects::recipes {

using Spot = std::array<double, 2>;  // x and z on the ground, or x and y of an outline

/// A piece of a run: a straight, a corner or an end, where it stands, how it is turned (degrees), and what it is told.
struct Place {
  List which = List::parts;
  double len = 1, turn = 0;  // Ask::len and Ask::turn
  Spot at{};
  double yaw = 0;
};
/// The path cut into its pieces. A path that ends where it begins closes; a straight over ten metres is broken into stretches.
std::vector<Place> places(std::span<const Spot> path);

/// What is taken out of one straight: an outline without hollows, anticlockwise, x from the straight's middle, y from the foot. Down to the ground it
/// begins below nought. Afterwards `front` and `back` say how far the wall's faces are from its line, all round it.
struct Bite {
  std::size_t place = 0;  // which of the places
  std::vector<Spot> outline;
  double front = std::numeric_limits<double>::infinity(), back = -std::numeric_limits<double>::infinity();
};
/// The outline an opening takes out of a wall, from its `cut` (Details::cut): x from its middle, y from the foot of the wall.
std::vector<Spot> hole(std::span<const Named> cut, double y);

/// The triangles of a whole run, seen from the first of its places. Keep it and make it again. Not for a run in which something moves.
class Run {
 public:
  Run();
  ~Run();
  Run(Run&&) noexcept;
  Run& operator=(Run&&) noexcept;

  Fault make(const Recipe& recipe, const Ask& ask, std::span<const Place> places, int level = 0, std::span<Bite> bites = {});
  std::span<const Bucket> buckets() const;
  std::span<const Span> spans() const;
  std::size_t triangles() const;

 private:
  class Work;
  std::unique_ptr<Work> work_;
};

}  // namespace city::objects::recipes
