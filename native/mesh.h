// Turns the plain parts of a recipe into triangles: studio/js/mesh.js in C++, vertex for vertex. Every count is the one `triangles` tells.
// Texture coordinates are metres: u runs along the grain.
#pragma once
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <memory>
#include <span>
#include <string>
#include <vector>

#include "recipe.h"

namespace city::objects::recipes {

/// A growing row of plain numbers. Unlike std::vector it leaves new room unwritten, and it keeps its memory when it is emptied.
template <class T>
class Buffer {
 public:
  const T* data() const { return memory_.get(); }
  std::size_t size() const { return size_; }
  bool empty() const { return size_ == 0; }
  const T& operator[](std::size_t k) const { return memory_[k]; }
  std::span<const T> all() const { return {memory_.get(), size_}; }

  void clear() { size_ = 0; }
  T* room(std::size_t more) {  // where the next numbers go; `grew` says how many were written
    if (size_ + more > room_) {
      const std::size_t room = std::max(size_ + more, std::max<std::size_t>(1024, room_ * 2));
      auto memory = std::make_unique_for_overwrite<T[]>(room);
      std::copy_n(memory_.get(), size_, memory.get());
      memory_ = std::move(memory);
      room_ = room;
    }
    return memory_.get() + size_;
  }
  void grew(std::size_t more) { size_ += more; }

 private:
  std::unique_ptr<T[]> memory_;
  std::size_t size_ = 0, room_ = 0;
};

/// Triangles that share one material and move together.
struct Bucket {
  std::string material, picture;
  bool both_sides = false;  // drawn from behind too: leaves, cloths, the far view of a sheet
  std::string moving;       // the id of what moves it, or nothing
  int which = 0;            // and which of those that share the id
  Buffer<float> position, normal, uv;  // three, three and two for each vertex
  Buffer<std::uint32_t> index;         // three for each triangle, anticlockwise seen from outside
  Buffer<std::uint8_t> colour;         // four masks a vertex, once it is finished (finish.h)
};

/// Which triangles are whose part: indices `from` to `to` of a bucket.
struct Span {
  int part = 0, copy = 0;
  bool as_is = false;  // leaves and cushions: the finish leaves them alone
  bool more = false;   // it goes on from the span before: one part of several materials
  std::uint32_t bucket = 0;
  std::size_t from = 0, to = 0;
  bool bough = false;  // a net of leaves: it has a light side and a dark one of its own
};

/// The triangles of one object. Keep it and make it again: its memory is used again. It holds nothing of the Built it was made from.
class Mesh {
 public:
  Mesh();
  ~Mesh();
  Mesh(Mesh&&) noexcept;
  Mesh& operator=(Mesh&&) noexcept;

  /// All the parts at a level (0 near, 1 medium, 2 far). `each`: how many there are of each moving thing (Details::each).
  Fault make(const Built& built, int level = 0, std::span<const Each> each = {});
  /// Some of its parts alone.
  Fault make(const Built& built, std::span<const Part> parts, int level = 0, std::span<const Each> each = {});

  std::span<const Bucket> buckets() const;
  std::span<const Span> spans() const;
  std::size_t triangles() const;
  std::size_t vertices() const;

 private:
  class Maker;
  std::unique_ptr<Maker> maker_;
};

}  // namespace city::objects::recipes
