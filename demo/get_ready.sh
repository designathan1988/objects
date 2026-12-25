#!/bin/sh
# Brings the add-on and the objects into this project. Run it again after either has changed.
cd "$(dirname "$0")" || exit 1
mkdir -p addons/objects objects
cp -R ../addons/objects/. addons/objects/
cp -R ../objects/materials.json ../objects/objects ../objects/textures objects/
