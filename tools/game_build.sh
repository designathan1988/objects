#!/bin/bash
# The C++ core compiled as the game compiles its own (urbs, BUILD.bazel, platform "game"): C++23, no exceptions, its warnings as errors. Nothing is linked. Usage: tools/game_build.sh [clang++]
cd "$(dirname "$0")/.." || exit 1; CLANG=${1:-clang++}; OUT=$(mktemp -d); trap 'rm -rf "$OUT"' EXIT
FLAGS="-std=c++2b -O1 -Inative -Wall -Wextra -Wpedantic -Werror -fno-exceptions -ffp-contract=off -fno-fast-math -fno-math-errno -fno-trapping-math -march=x86-64-v3 -Werror=global-constructors -Werror=thread-safety -Werror=consumed -Werror=unused-result -Werror=unused-value -Werror=switch -Werror=switch-enum -Werror=cast-qual"
for f in recipe mesh run finish; do ($CLANG $FLAGS -c native/$f.cpp -o "$OUT/$f.o" > "$OUT/$f.log" 2>&1 || touch "$OUT/$f.bad") & done; wait
if ls "$OUT"/*.bad >/dev/null 2>&1; then cat "$OUT"/*.log; echo "the game's compiler would refuse it"; exit 1; fi; echo "4 units compiled as the game compiles its own, no warning"
