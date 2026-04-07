#!/usr/bin/env bash
# ============================================================
# OSINT Platform Management Script
# Usage: ./manage.sh <command> [options]
# ============================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DATA_FILE="$SCRIPT_DIR/osint_data.json"
BACKUP_DATA="$SCRIPT_DIR/dashboard_data.json"
DASHBOARD_DIR="$SCRIPT_DIR/dashboard"
DASHBOARD_BUILD="$DASHBOARD_DIR/build"
DASHBOARD_PUBLIC="$DASHBOARD_DIR/public"
LOG_DIR="$SCRIPT_DIR/logs"
BACKUP_DIR="$SCRIPT_DIR/backups"
REQUIREMENTS="$SCRIPT_DIR/requirements.txt"
DASHBOARD_PORT=3000
PID_FILE="$SCRIPT_DIR/.dashboard.pid"

# Default Snowflake connection (override with --connection NAME)
CONNECTION="tspann1"

# ---- Colors & Output Helpers ----
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

info()  { echo -e "${BLUE}[INFO]${NC}  $*"; }
ok()    { echo -e "${GREEN}  ✓${NC} $*"; }
warn()  { echo -e "${YELLOW}  ⚠${NC} $*"; }
err()   { echo -e "${RED}  ✗${NC} $*"; }
header() {
    echo ""
    echo -e "${BOLD}${CYAN}=== $* ===${NC}"
}

# ---- Parse global flags ----
parse_global_flags() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --connection|-c)
                CONNECTION="$2"
                shift 2
                ;;
            *)
                REMAINING_ARGS+=("$1")
                shift
                ;;
        esac
    done
}

REMAINING_ARGS=()
parse_global_flags "$@"
set -- "${REMAINING_ARGS[@]+"${REMAINING_ARGS[@]}"}"

# ============================================================
# Commands
# ============================================================

cmd_help() {
    echo -e "${BOLD}OSINT Platform Manager${NC}"
    echo ""
    echo "Usage: ./manage.sh <command> [options]"
    echo ""
    echo -e "${BOLD}Commands:${NC}"
    echo "  install      Install Python and Node.js dependencies"
    echo "  setup        Create Snowflake schema and tables"
    echo "  start        Start the dashboard dev server"
    echo "  stop         Stop the dashboard dev server"
    echo "  status       Show project status (processes, data, logs)"
    echo "  fetch        Fetch fresh OSINT data from all sources"
    echo "  load         Load data into Snowflake"
    echo "  pipeline     Full pipeline: fetch + dashboard update + Snowflake load"
    echo "  validate     Validate Python, TypeScript, data files, and SQL"
    echo "  test         Run dashboard tests and validation checks"
    echo "  logs [N]     Show recent pipeline logs (default: last 30 lines)"
    echo "  analyze      Run AI analysis notebook (Cortex AI functions)"
    echo "  backup       Backup data files with timestamp"
    echo "  help         Show this help message"
    echo ""
    echo -e "${BOLD}Global Options:${NC}"
    echo "  --connection, -c NAME   Snowflake connection name (default: tspann1)"
    echo ""
    echo -e "${BOLD}Examples:${NC}"
    echo "  ./manage.sh install"
    echo "  ./manage.sh start"
    echo "  ./manage.sh fetch"
    echo "  ./manage.sh pipeline --connection myconn"
    echo "  ./manage.sh logs 50"
    echo "  ./manage.sh backup"
}

cmd_install() {
    header "Installing Dependencies"

    # Python
    info "Installing Python dependencies..."
    if [ -f "$REQUIREMENTS" ]; then
        python3 -m pip install -r "$REQUIREMENTS" --quiet && ok "Python dependencies installed" || err "Python install failed"
    else
        err "requirements.txt not found"
    fi

    # Node.js / Dashboard
    info "Installing dashboard dependencies..."
    if [ -f "$DASHBOARD_DIR/package.json" ]; then
        (cd "$DASHBOARD_DIR" && npm install --silent) && ok "Dashboard dependencies installed" || err "npm install failed"
    else
        err "dashboard/package.json not found"
    fi

    ok "Install complete"
}

cmd_setup() {
    header "Setting Up Snowflake Schema"

    info "Connection: $CONNECTION"
    python3 "$SCRIPT_DIR/snowflake_loader.py" --connection "$CONNECTION" --setup-only
    ok "Snowflake schema and tables ready"
}

cmd_start() {
    header "Starting Dashboard"

    # Check if already running
    if lsof -i ":$DASHBOARD_PORT" -sTCP:LISTEN &>/dev/null; then
        warn "Dashboard already running on port $DASHBOARD_PORT"
        return 0
    fi

    if [ ! -d "$DASHBOARD_DIR/node_modules" ]; then
        warn "Dependencies not installed. Run: ./manage.sh install"
        return 1
    fi

    # Copy latest data to public dir
    if [ -f "$DATA_FILE" ] && [ -d "$DASHBOARD_PUBLIC" ]; then
        cp "$DATA_FILE" "$DASHBOARD_PUBLIC/osint_data.json"
        ok "Data synced to dashboard"
    fi

    info "Starting dev server on port $DASHBOARD_PORT..."
    cd "$DASHBOARD_DIR"
    PORT=$DASHBOARD_PORT npm start &>/dev/null &
    local dash_pid=$!
    cd "$SCRIPT_DIR"
    echo "$dash_pid" > "$PID_FILE"

    # Wait briefly for startup
    sleep 3
    if lsof -i ":$DASHBOARD_PORT" -sTCP:LISTEN &>/dev/null; then
        ok "Dashboard running at http://localhost:$DASHBOARD_PORT (PID: $dash_pid)"
    else
        info "Server starting up... check http://localhost:$DASHBOARD_PORT in a few seconds"
    fi
}

cmd_stop() {
    header "Stopping Dashboard"

    local stopped=false

    # Try PID file first
    if [ -f "$PID_FILE" ]; then
        local pid
        pid=$(cat "$PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then
            kill "$pid" 2>/dev/null && ok "Stopped dashboard (PID: $pid)" && stopped=true
        fi
        rm -f "$PID_FILE"
    fi

    # Also kill anything on the port
    local port_pids
    port_pids=$(lsof -ti ":$DASHBOARD_PORT" 2>/dev/null || true)
    if [ -n "$port_pids" ]; then
        echo "$port_pids" | xargs kill 2>/dev/null
        ok "Killed processes on port $DASHBOARD_PORT"
        stopped=true
    fi

    if [ "$stopped" = false ]; then
        info "No dashboard process found"
    fi
}

cmd_status() {
    header "Project Status"

    # Dashboard process
    echo -e "\n${BOLD}Dashboard:${NC}"
    if lsof -i ":$DASHBOARD_PORT" -sTCP:LISTEN &>/dev/null; then
        ok "Running on port $DASHBOARD_PORT"
    else
        info "Not running"
    fi

    # Data file
    echo -e "\n${BOLD}Data Files:${NC}"
    if [ -f "$DATA_FILE" ]; then
        local size age_seconds age_label
        size=$(ls -lh "$DATA_FILE" | awk '{print $5}')
        age_seconds=$(( $(date +%s) - $(stat -f %m "$DATA_FILE" 2>/dev/null || stat -c %Y "$DATA_FILE" 2>/dev/null) ))
        if [ "$age_seconds" -lt 3600 ]; then
            age_label="$((age_seconds / 60)) minutes ago"
        elif [ "$age_seconds" -lt 86400 ]; then
            age_label="$((age_seconds / 3600)) hours ago"
        else
            age_label="$((age_seconds / 86400)) days ago"
        fi
        ok "osint_data.json: $size (updated $age_label)"
    else
        warn "osint_data.json: not found (run: ./manage.sh fetch)"
    fi

    if [ -f "$BACKUP_DATA" ]; then
        local bsize
        bsize=$(ls -lh "$BACKUP_DATA" | awk '{print $5}')
        ok "dashboard_data.json: $bsize"
    else
        info "dashboard_data.json: not found"
    fi

    # Dashboard build
    echo -e "\n${BOLD}Dashboard Build:${NC}"
    if [ -f "$DASHBOARD_BUILD/index.html" ]; then
        ok "Build exists"
    else
        warn "No build (run: cd dashboard && npm run build)"
    fi
    if [ -d "$DASHBOARD_DIR/node_modules" ]; then
        ok "node_modules installed"
    else
        warn "node_modules missing (run: ./manage.sh install)"
    fi

    # Logs
    echo -e "\n${BOLD}Logs:${NC}"
    if [ -d "$LOG_DIR" ]; then
        local log_count
        log_count=$(find "$LOG_DIR" -name "*.log" 2>/dev/null | wc -l | tr -d ' ')
        ok "$log_count log file(s) in logs/"
    else
        info "No logs directory"
    fi

    # Backups
    echo -e "\n${BOLD}Backups:${NC}"
    if [ -d "$BACKUP_DIR" ]; then
        local backup_count
        backup_count=$(find "$BACKUP_DIR" -name "*.json" 2>/dev/null | wc -l | tr -d ' ')
        ok "$backup_count backup(s) in backups/"
    else
        info "No backups yet"
    fi

    # Python deps
    echo -e "\n${BOLD}Python:${NC}"
    if python3 -c "import requests" 2>/dev/null; then
        ok "requests installed"
    else
        warn "requests not installed"
    fi
    if python3 -c "import snowflake.connector" 2>/dev/null; then
        ok "snowflake-connector-python installed"
    else
        warn "snowflake-connector-python not installed"
    fi
    if python3 -c "import feedparser" 2>/dev/null; then
        ok "feedparser installed"
    else
        warn "feedparser not installed (needed for RSS feeds)"
    fi
    if python3 -c "import pandas" 2>/dev/null; then
        ok "pandas installed"
    else
        warn "pandas not installed (needed for AI notebook)"
    fi

    echo ""
}

cmd_fetch() {
    header "Fetching OSINT Data"

    mkdir -p "$LOG_DIR"
    local timestamp
    timestamp=$(date +%Y%m%d_%H%M%S)
    local log_file="$LOG_DIR/fetch_${timestamp}.log"

    info "Fetching from all sources..."
    python3 "$SCRIPT_DIR/osint_fetcher.py" 2>&1 | tee "$log_file"

    if [ -f "$DATA_FILE" ]; then
        local size
        size=$(ls -lh "$DATA_FILE" | awk '{print $5}')
        ok "Data saved: $DATA_FILE ($size)"

        # Copy to dashboard directories
        for dest in "$DASHBOARD_BUILD" "$DASHBOARD_PUBLIC"; do
            if [ -d "$dest" ]; then
                cp "$DATA_FILE" "$dest/osint_data.json"
                ok "Synced to $(basename "$dest")/"
            fi
        done
    else
        err "Data file was not created"
        return 1
    fi

    info "Log: $log_file"
}

cmd_load() {
    header "Loading Data to Snowflake"

    if [ ! -f "$DATA_FILE" ]; then
        err "No data file found. Run: ./manage.sh fetch"
        return 1
    fi

    info "Connection: $CONNECTION"
    info "Data file: $DATA_FILE"

    python3 "$SCRIPT_DIR/snowflake_loader.py" \
        --connection "$CONNECTION" \
        --data "$DATA_FILE"

    ok "Snowflake load complete"
}

cmd_pipeline() {
    header "Running Full Pipeline"

    info "Connection: $CONNECTION"

    # Step 1: Fetch
    cmd_fetch

    # Step 2: Load to Snowflake
    cmd_load

    ok "Pipeline complete"
}

cmd_validate() {
    header "Validating Project"

    local errors=0

    # Python syntax
    echo -e "\n${BOLD}Python Files:${NC}"
    for pyfile in "$SCRIPT_DIR"/*.py; do
        if [ -f "$pyfile" ]; then
            local name
            name=$(basename "$pyfile")
            if python3 -c "import py_compile; py_compile.compile('$pyfile', doraise=True)" 2>/dev/null; then
                ok "$name"
            else
                err "$name has syntax errors"
                errors=$((errors + 1))
            fi
        fi
    done

    # Data file JSON validity
    echo -e "\n${BOLD}Data Files:${NC}"
    if [ -f "$DATA_FILE" ]; then
        if python3 -c "import json; json.load(open('$DATA_FILE'))" 2>/dev/null; then
            local sources
            sources=$(python3 -c "import json; d=json.load(open('$DATA_FILE')); print(len([k for k in d if not k.startswith('_')]))")
            ok "osint_data.json (valid JSON, $sources sources)"
        else
            err "osint_data.json is not valid JSON"
            errors=$((errors + 1))
        fi
    else
        warn "osint_data.json not found (run: ./manage.sh fetch)"
    fi

    if [ -f "$BACKUP_DATA" ]; then
        if python3 -c "import json; json.load(open('$BACKUP_DATA'))" 2>/dev/null; then
            ok "dashboard_data.json (valid JSON)"
        else
            err "dashboard_data.json is not valid JSON"
            errors=$((errors + 1))
        fi
    fi

    # SQL files
    echo -e "\n${BOLD}SQL Files:${NC}"
    for sqlfile in "$SCRIPT_DIR"/*.sql; do
        if [ -f "$sqlfile" ]; then
            ok "$(basename "$sqlfile") exists"
        fi
    done

    # Dashboard TypeScript
    echo -e "\n${BOLD}Dashboard:${NC}"
    if [ -d "$DASHBOARD_DIR/node_modules" ]; then
        if (cd "$DASHBOARD_DIR" && npx tsc --noEmit 2>/dev/null); then
            ok "TypeScript compiles"
        else
            err "TypeScript errors found"
            errors=$((errors + 1))
        fi
    else
        warn "Skipping TypeScript check (node_modules not installed)"
    fi

    # Required files
    echo -e "\n${BOLD}Required Files:${NC}"
    for reqfile in osint_fetcher.py snowflake_loader.py pipeline.py requirements.txt \
                   load_to_snowflake.sql run_pipeline.sh manage.sh osint_ai_analysis.ipynb \
                   dashboard/package.json dashboard/src/App.tsx dashboard/src/App.css; do
        if [ -f "$SCRIPT_DIR/$reqfile" ]; then
            ok "$reqfile"
        else
            err "$reqfile MISSING"
            errors=$((errors + 1))
        fi
    done

    echo ""
    if [ "$errors" -eq 0 ]; then
        ok "All validation checks passed"
    else
        err "$errors validation error(s) found"
        return 1
    fi
}

cmd_test() {
    header "Running Tests"

    # Validate first
    info "Running validation..."
    cmd_validate || true
    echo ""

    # Dashboard tests
    echo -e "${BOLD}Dashboard Tests:${NC}"
    if [ -d "$DASHBOARD_DIR/node_modules" ]; then
        info "Running React tests..."
        (cd "$DASHBOARD_DIR" && CI=true npm test -- --watchAll=false 2>&1) && ok "Dashboard tests passed" || err "Dashboard tests failed"
    else
        warn "Skipping dashboard tests (run: ./manage.sh install)"
    fi

    # Quick API smoke test
    echo ""
    echo -e "${BOLD}API Smoke Test:${NC}"
    info "Testing USGS Earthquake API..."
    local status_code
    status_code=$(python3 -c "
import requests
try:
    r = requests.get('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson', timeout=10)
    print(r.status_code)
except:
    print('0')
" 2>/dev/null)
    if [ "$status_code" = "200" ]; then
        ok "USGS API reachable (HTTP 200)"
    else
        warn "USGS API returned $status_code (may be offline)"
    fi

    info "Testing CISA KEV API..."
    local cisa_code
    cisa_code=$(python3 -c "
import requests
try:
    r = requests.get('https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json', timeout=15)
    print(r.status_code)
except:
    print('0')
" 2>/dev/null)
    if [ "$cisa_code" = "200" ]; then
        ok "CISA KEV API reachable (HTTP 200)"
    else
        warn "CISA KEV API returned $cisa_code (may be offline)"
    fi

    echo ""
}

cmd_logs() {
    header "Pipeline Logs"

    if [ ! -d "$LOG_DIR" ]; then
        info "No logs directory found"
        return 0
    fi

    local num_lines="${1:-30}"

    # List log files
    local log_files
    log_files=$(find "$LOG_DIR" -name "*.log" -type f 2>/dev/null | sort)

    if [ -z "$log_files" ]; then
        info "No log files found"
        return 0
    fi

    local log_count
    log_count=$(echo "$log_files" | wc -l | tr -d ' ')
    info "$log_count log file(s):"
    echo "$log_files" | while read -r f; do
        local fname fsize
        fname=$(basename "$f")
        fsize=$(ls -lh "$f" | awk '{print $5}')
        echo "    $fname ($fsize)"
    done

    # Show tail of most recent
    local latest
    latest=$(echo "$log_files" | tail -1)
    echo ""
    info "Last $num_lines lines of $(basename "$latest"):"
    echo "---"
    tail -n "$num_lines" "$latest"
    echo "---"
}

cmd_backup() {
    header "Backing Up Data"

    mkdir -p "$BACKUP_DIR"
    local timestamp
    timestamp=$(date +%Y%m%d_%H%M%S)
    local count=0

    if [ -f "$DATA_FILE" ]; then
        local dest="$BACKUP_DIR/osint_data_${timestamp}.json"
        cp "$DATA_FILE" "$dest"
        local size
        size=$(ls -lh "$dest" | awk '{print $5}')
        ok "osint_data.json -> backups/osint_data_${timestamp}.json ($size)"
        count=$((count + 1))
    else
        warn "osint_data.json not found, skipping"
    fi

    if [ -f "$BACKUP_DATA" ]; then
        local dest="$BACKUP_DIR/dashboard_data_${timestamp}.json"
        cp "$BACKUP_DATA" "$dest"
        local size
        size=$(ls -lh "$dest" | awk '{print $5}')
        ok "dashboard_data.json -> backups/dashboard_data_${timestamp}.json ($size)"
        count=$((count + 1))
    else
        info "dashboard_data.json not found, skipping"
    fi

    # List existing backups
    local total
    total=$(find "$BACKUP_DIR" -name "*.json" 2>/dev/null | wc -l | tr -d ' ')
    info "$total total backup(s) in backups/"

    if [ "$count" -eq 0 ]; then
        warn "No files to back up"
    else
        ok "$count file(s) backed up"
    fi
}

cmd_analyze() {
    header "Running AI Analysis"

    local notebook="$SCRIPT_DIR/osint_ai_analysis.ipynb"
    if [ ! -f "$notebook" ]; then
        err "Notebook not found: osint_ai_analysis.ipynb"
        return 1
    fi

    # Check for jupyter/papermill
    if python3 -c "import papermill" 2>/dev/null; then
        info "Running notebook via papermill..."
        mkdir -p "$LOG_DIR"
        local timestamp
        timestamp=$(date +%Y%m%d_%H%M%S)
        local output="$LOG_DIR/ai_analysis_${timestamp}.ipynb"
        python3 -m papermill "$notebook" "$output" --no-progress-bar 2>&1 | tee "$LOG_DIR/analyze_${timestamp}.log"
        ok "Analysis complete: $output"
    elif python3 -c "import jupyter" 2>/dev/null || command -v jupyter &>/dev/null; then
        info "Running notebook via jupyter nbconvert..."
        mkdir -p "$LOG_DIR"
        local timestamp
        timestamp=$(date +%Y%m%d_%H%M%S)
        jupyter nbconvert --to notebook --execute "$notebook" \
            --output "$LOG_DIR/ai_analysis_${timestamp}.ipynb" \
            --ExecutePreprocessor.timeout=300 2>&1 | tee "$LOG_DIR/analyze_${timestamp}.log"
        ok "Analysis complete"
    else
        info "Neither papermill nor jupyter found."
        info "Install with: pip install papermill  OR  pip install jupyter"
        info ""
        info "Alternatively, run the notebook interactively:"
        info "  jupyter notebook $notebook"
        info ""
        info "Or run the key queries directly via Snowflake SQL:"
        info "  -- Earthquake threat assessment"
        info "  SELECT SNOWFLAKE.CORTEX.COMPLETE('mistral-large2', 'Analyze earthquake data...');"
        info "  -- Weather alert sentiment"
        info "  SELECT HEADLINE, SNOWFLAKE.CORTEX.SENTIMENT(HEADLINE) FROM OSINT_DB.OSINT.WEATHER_ALERTS LIMIT 10;"
        info "  -- Raw data summarization"
        info "  SELECT SOURCE_NAME, SNOWFLAKE.CORTEX.SUMMARIZE(TO_VARCHAR(RAW_DATA)) FROM OSINT_DB.OSINT.RAW_OSINT_DATA LIMIT 5;"
    fi
}

# ============================================================
# Main dispatch
# ============================================================
COMMAND="${1:-help}"
shift || true

case "$COMMAND" in
    install)    cmd_install "$@" ;;
    setup)      cmd_setup "$@" ;;
    start)      cmd_start "$@" ;;
    stop)       cmd_stop "$@" ;;
    status)     cmd_status "$@" ;;
    fetch)      cmd_fetch "$@" ;;
    load)       cmd_load "$@" ;;
    pipeline)   cmd_pipeline "$@" ;;
    validate)   cmd_validate "$@" ;;
    test)       cmd_test "$@" ;;
    logs)       cmd_logs "$@" ;;
    analyze)    cmd_analyze "$@" ;;
    backup)     cmd_backup "$@" ;;
    help|--help|-h)
                cmd_help ;;
    *)
        err "Unknown command: $COMMAND"
        echo ""
        cmd_help
        exit 1
        ;;
esac
