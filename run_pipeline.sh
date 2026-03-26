#!/bin/bash
# OSINT Data Pipeline - Fetch and Load to Snowflake
# Usage: ./run_pipeline.sh [connection_name]

set -e

CONNECTION="${1:-tspann1}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DATA_FILE="$SCRIPT_DIR/osint_data.json"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_FILE="$SCRIPT_DIR/logs/pipeline_$TIMESTAMP.log"

mkdir -p "$SCRIPT_DIR/logs"

echo "=============================================="
echo "OSINT Data Pipeline"
echo "Started: $(date)"
echo "Connection: $CONNECTION"
echo "=============================================="

# Step 1: Fetch all OSINT data
echo ""
echo "[Step 1/3] Fetching OSINT data from all sources..."
python3 "$SCRIPT_DIR/osint_fetcher.py" 2>&1 | tee -a "$LOG_FILE"

if [ ! -f "$DATA_FILE" ]; then
    echo "ERROR: Data file not created. Aborting."
    exit 1
fi

DATA_SIZE=$(ls -lh "$DATA_FILE" | awk '{print $5}')
echo "  ✓ Data fetched: $DATA_SIZE"

# Step 2: Copy to dashboard
echo ""
echo "[Step 2/3] Copying data to dashboard..."
DASHBOARD_BUILD="$SCRIPT_DIR/dashboard/build"
DASHBOARD_PUBLIC="$SCRIPT_DIR/dashboard/public"

if [ -d "$DASHBOARD_BUILD" ]; then
    cp "$DATA_FILE" "$DASHBOARD_BUILD/osint_data.json"
    echo "  ✓ Copied to dashboard build"
fi
if [ -d "$DASHBOARD_PUBLIC" ]; then
    cp "$DATA_FILE" "$DASHBOARD_PUBLIC/osint_data.json"
    echo "  ✓ Copied to dashboard public"
fi

# Step 3: Load to Snowflake using snowsql
echo ""
echo "[Step 3/3] Loading data to Snowflake..."
if command -v snowsql &> /dev/null; then
    cd "$SCRIPT_DIR"
    snowsql -c "$CONNECTION" -f load_to_snowflake.sql 2>&1 | tee -a "$LOG_FILE"
    echo "  ✓ Data loaded to Snowflake"
else
    echo "  ⚠ snowsql not found. Run manually:"
    echo "    snowsql -c $CONNECTION -f $SCRIPT_DIR/load_to_snowflake.sql"
fi

echo ""
echo "=============================================="
echo "Pipeline Complete: $(date)"
echo "Log file: $LOG_FILE"
echo ""
echo "Dashboard: Open dashboard/build/index.html"
echo "=============================================="
