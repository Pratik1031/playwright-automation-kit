#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
#  run_tests.sh — convenient test runner with common presets
#
#  Usage:
#    ./scripts/run_tests.sh smoke           # smoke tests
#    ./scripts/run_tests.sh regression      # full regression
#    ./scripts/run_tests.sh api             # API tests only
#    ./scripts/run_tests.sh pdf             # PDF tests only
#    ./scripts/run_tests.sh parallel        # regression in parallel
#    ./scripts/run_tests.sh debug           # headed mode, no retries
#    ENV=staging ./scripts/run_tests.sh smoke
# ─────────────────────────────────────────────────────────────────────────────

set -e

ENV=${ENV:-qa}
MODE=${1:-smoke}
REPORT_DIR="reports"

mkdir -p "$REPORT_DIR/downloads" "$REPORT_DIR/traces" "$REPORT_DIR/videos"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Playwright Automation Starter Kit"
echo "  Mode: $MODE | Env: $ENV"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

case "$MODE" in
  smoke)
    pytest -m smoke \
      --html="$REPORT_DIR/smoke-report.html" \
      --self-contained-html \
      -v
    ;;

  regression)
    pytest -m regression \
      --html="$REPORT_DIR/regression-report.html" \
      --self-contained-html \
      -v \
      --reruns 2 \
      --reruns-delay 3
    ;;

  api)
    pytest -m api \
      --html="$REPORT_DIR/api-report.html" \
      --self-contained-html \
      -v
    ;;

  pdf)
    pytest -m pdf \
      --html="$REPORT_DIR/pdf-report.html" \
      --self-contained-html \
      -v
    ;;

  parallel)
    pytest -m regression \
      --html="$REPORT_DIR/parallel-report.html" \
      --self-contained-html \
      -v \
      -n auto \
      --reruns 2 \
      --reruns-delay 3
    ;;

  debug)
    # Headed mode, no retries, verbose — useful for local debugging
    HEADLESS=false pytest \
      --html="$REPORT_DIR/debug-report.html" \
      --self-contained-html \
      -v -s
    ;;

  all)
    pytest \
      --html="$REPORT_DIR/full-report.html" \
      --self-contained-html \
      -v \
      -n auto \
      --reruns 2
    ;;

  *)
    echo "Unknown mode: $MODE"
    echo "Available: smoke | regression | api | pdf | parallel | debug | all"
    exit 1
    ;;
esac

echo ""
echo "✅ Done. Report: $REPORT_DIR/"
