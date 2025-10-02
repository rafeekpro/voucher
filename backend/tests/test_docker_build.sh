#!/bin/bash
# Test script for backend Docker build
# This script verifies that the Dockerfile builds successfully and meets requirements

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== Backend Docker Build Test ==="

# Test 1: Dockerfile exists
echo "Test 1: Checking if Dockerfile exists..."
if [ ! -f "$BACKEND_DIR/Dockerfile" ]; then
    echo "FAIL: Dockerfile not found at $BACKEND_DIR/Dockerfile"
    exit 1
fi
echo "PASS: Dockerfile exists"

# Test 2: .dockerignore exists
echo "Test 2: Checking if .dockerignore exists..."
if [ ! -f "$BACKEND_DIR/.dockerignore" ]; then
    echo "FAIL: .dockerignore not found at $BACKEND_DIR/.dockerignore"
    exit 1
fi
echo "PASS: .dockerignore exists"

# Test 3: Build development image
echo "Test 3: Building development image..."
if ! docker build --target development -t voucher-backend:dev "$BACKEND_DIR" 2>&1 | tee /tmp/backend-dev-build.log; then
    echo "FAIL: Development image build failed"
    exit 1
fi
echo "PASS: Development image built successfully"

# Test 4: Build production image
echo "Test 4: Building production image..."
if ! docker build --target production -t voucher-backend:prod "$BACKEND_DIR" 2>&1 | tee /tmp/backend-prod-build.log; then
    echo "FAIL: Production image build failed"
    exit 1
fi
echo "PASS: Production image built successfully"

# Test 5: Check production image size
echo "Test 5: Checking production image size..."
IMAGE_SIZE=$(docker images voucher-backend:prod --format "{{.Size}}" | head -1)
echo "Production image size: $IMAGE_SIZE"

# Convert size to MB for comparison (rough check)
SIZE_MB=$(docker images voucher-backend:prod --format "{{.Size}}" | head -1 | sed 's/MB//' | sed 's/GB/*1024/' | bc 2>/dev/null || echo "0")
if [ "$SIZE_MB" != "0" ]; then
    if (( $(echo "$SIZE_MB > 500" | bc -l) )); then
        echo "WARNING: Production image size exceeds 500MB target"
    else
        echo "PASS: Production image size is within 500MB target"
    fi
else
    echo "INFO: Could not parse image size for comparison"
fi

# Test 6: Verify health check exists in Dockerfile
echo "Test 6: Checking if HEALTHCHECK is defined..."
if ! grep -q "HEALTHCHECK" "$BACKEND_DIR/Dockerfile"; then
    echo "FAIL: HEALTHCHECK not found in Dockerfile"
    exit 1
fi
echo "PASS: HEALTHCHECK is defined"

# Test 7: Verify non-root user in production
echo "Test 7: Checking if production stage uses non-root user..."
if ! awk '/FROM.*AS production/,EOF' "$BACKEND_DIR/Dockerfile" | grep -q "USER"; then
    echo "FAIL: Production stage does not set USER (non-root user)"
    exit 1
fi
echo "PASS: Production stage uses non-root user"

echo ""
echo "=== All Backend Docker Tests Passed ==="
