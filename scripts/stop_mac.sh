#!/usr/bin/env bash
set -euo pipefail

CONTAINER_NAME="finally-app"

if docker ps -q -f name="$CONTAINER_NAME" | grep -q .; then
  echo "Stopping FinAlly..."
  docker stop "$CONTAINER_NAME" >/dev/null 2>&1
  docker rm "$CONTAINER_NAME" >/dev/null 2>&1
  echo "Stopped."
elif docker ps -aq -f name="$CONTAINER_NAME" | grep -q .; then
  echo "Removing stopped container..."
  docker rm "$CONTAINER_NAME" >/dev/null 2>&1
  echo "Removed."
else
  echo "FinAlly is not running."
fi
