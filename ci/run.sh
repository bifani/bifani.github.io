#!/usr/bin/env bash
set -euo pipefail
# No GitHub token, private home directory or Docker socket is mounted.
docker run --rm --init \
  --user "$(id -u):$(id -g)" \
  --env HOME=/tmp \
  --env UV_CACHE_DIR=/cache/uv \
  --env PLAYWRIGHT_BROWSERS_PATH=/cache/playwright \
  --volume "$PWD:/workspace" \
  --volume "$RUNNER_TEMP/profile-uv:/cache/uv" \
  --volume "$RUNNER_TEMP/profile-playwright:/cache/playwright" \
  --workdir /workspace \
  profile-ci:local "$@"
