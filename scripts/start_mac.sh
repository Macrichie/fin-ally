#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="finally"
CONTAINER_NAME="finally-app"
VOLUME_NAME="finally-data"
PORT=8000

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Parse flags
BUILD=false
for arg in "$@"; do
  case "$arg" in
    --build) BUILD=true ;;
  esac
done

# Build if image doesn't exist or --build flag passed
if [ "$BUILD" = true ] || ! docker image inspect "$IMAGE_NAME" >/dev/null 2>&1; then
  echo "Building Docker image..."
  docker build -t "$IMAGE_NAME" "$PROJECT_DIR"
fi

# Stop existing container if running
if docker ps -q -f name="$CONTAINER_NAME" | grep -q .; then
  echo "Stopping existing container..."
  docker stop "$CONTAINER_NAME" >/dev/null 2>&1
  docker rm "$CONTAINER_NAME" >/dev/null 2>&1
elif docker ps -aq -f name="$CONTAINER_NAME" | grep -q .; then
  docker rm "$CONTAINER_NAME" >/dev/null 2>&1
fi

# Run container
echo "Starting FinAlly..."
docker run -d \
  --name "$CONTAINER_NAME" \
  -p "$PORT:$PORT" \
  -v "$VOLUME_NAME:/app/db" \
  --env-file "$PROJECT_DIR/.env" \
  "$IMAGE_NAME"

echo ""
echo "FinAlly is running at http://localhost:$PORT"
echo "To stop: ./scripts/stop_mac.sh"

# Open browser if on macOS
if command -v open >/dev/null 2>&1; then
  open "http://localhost:$PORT" 2>/dev/null || true
fi
