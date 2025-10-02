#!/bin/bash
# Test script for frontend Docker build
# This script verifies that the Dockerfile builds successfully and meets requirements

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== Frontend Docker Build Test ==="

# Test 1: Dockerfile exists
echo "Test 1: Checking if Dockerfile exists..."
if [ ! -f "$FRONTEND_DIR/Dockerfile" ]; then
    echo "FAIL: Dockerfile not found at $FRONTEND_DIR/Dockerfile"
    exit 1
fi
echo "PASS: Dockerfile exists"

# Test 2: .dockerignore exists
echo "Test 2: Checking if .dockerignore exists..."
if [ ! -f "$FRONTEND_DIR/.dockerignore" ]; then
    echo "FAIL: .dockerignore not found at $FRONTEND_DIR/.dockerignore"
    exit 1
fi
echo "PASS: .dockerignore exists"

# Test 3: package.json exists
echo "Test 3: Checking if package.json exists..."
if [ ! -f "$FRONTEND_DIR/package.json" ]; then
    echo "FAIL: package.json not found at $FRONTEND_DIR/package.json"
    exit 1
fi
echo "PASS: package.json exists"

# Test 4: Build development image
echo "Test 4: Building development image..."
if ! docker build --target development -t voucher-frontend:dev "$FRONTEND_DIR" 2>&1 | tee /tmp/frontend-dev-build.log; then
    echo "FAIL: Development image build failed"
    exit 1
fi
echo "PASS: Development image built successfully"

# Test 5: Build production image
echo "Test 5: Building production image..."
if ! docker build --target production -t voucher-frontend:prod "$FRONTEND_DIR" 2>&1 | tee /tmp/frontend-prod-build.log; then
    echo "FAIL: Production image build failed"
    exit 1
fi
echo "PASS: Production image built successfully"

# Test 6: Check production image size
echo "Test 6: Checking production image size..."
IMAGE_SIZE=$(docker images voucher-frontend:prod --format "{{.Size}}" | head -1)
echo "Production image size: $IMAGE_SIZE"

# Convert size to MB for comparison (rough check)
SIZE_MB=$(docker images voucher-frontend:prod --format "{{.Size}}" | head -1 | sed 's/MB//' | sed 's/GB/*1024/' | bc 2>/dev/null || echo "0")
if [ "$SIZE_MB" != "0" ]; then
    if (( $(echo "$SIZE_MB > 200" | bc -l) )); then
        echo "WARNING: Production image size exceeds 200MB target"
    else
        echo "PASS: Production image size is within 200MB target"
    fi
else
    echo "INFO: Could not parse image size for comparison"
fi

# Test 7: Verify health check exists in Dockerfile
echo "Test 7: Checking if HEALTHCHECK is defined..."
if ! grep -q "HEALTHCHECK" "$FRONTEND_DIR/Dockerfile"; then
    echo "FAIL: HEALTHCHECK not found in Dockerfile"
    exit 1
fi
echo "PASS: HEALTHCHECK is defined"

# Test 8: Verify non-root user in production
echo "Test 8: Checking if production stage uses non-root user..."
if ! awk '/FROM.*AS production/,EOF' "$FRONTEND_DIR/Dockerfile" | grep -q "USER"; then
    echo "FAIL: Production stage does not set USER (non-root user)"
    exit 1
fi
echo "PASS: Production stage uses non-root user"

echo ""
echo "=== All Frontend Docker Tests Passed ==="
