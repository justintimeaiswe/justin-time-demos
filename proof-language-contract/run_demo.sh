#!/usr/bin/env bash
# Toy proof from the video: strong contract rejects the broken clamp,
# weak contract lets it pass, strong contract accepts the fixed clamp.
set -u
cd "$(dirname "$0")"
for f in StrongBroken WeakBroken StrongGood; do
  echo "=== $f.lean"
  lean "$f.lean"; echo "exit=$?"
done
