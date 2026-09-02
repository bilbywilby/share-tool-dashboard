#!/usr/bin/env bash
# repair_autostart.sh — Sanitizes shell configuration files (~/.bashrc, ~/.profile)
# and installs a clean, error-free auto-start setup for the backend service.

set -euo pipefail

echo "============================================================"
echo "          REPAIRING SHELL AUTO-START CONFIGURATION          "
echo "============================================================"

BASHRC="${HOME}/.bashrc"
PROFILE="${HOME}/.profile"
BIN_DIR="${HOME}/bin"

mkdir -p "$BIN_DIR"

# ---------------------------------------------------------------------------
# 1. Clean up corrupted entries in ~/.bashrc and ~/.profile
# ---------------------------------------------------------------------------
echo "--> Backing up existing configuration files..."
[ -f "$BASHRC" ] && cp "$BASHRC" "${BASHRC}.bak.$(date +%s)"
[ -f "$PROFILE" ] && cp "$PROFILE" "${PROFILE}.bak.$(date +%s)"

echo "--> Sanitizing ~/.bashrc and ~/.profile from broken heredoc insertions..."

# Remove unclosed/corrupted AUTOSTART blocks and syntax glitches
if [ -f "$BASHRC" ]; stream; then
    sed -i '/AUTOSTART_EOF/d' "$BASHRC"
    sed -i '/TERMLEGACY_EOF/d' "$BASHRC"
    sed -i '/backend_guarantee/d' "$BASHRC"
    sed -i '/backend_trap_handler/d' "$BASHRC"
fi

if [ -f "$PROFILE" ]; then
    sed -i '/backend_guarantee/d' "$PROFILE"
fi

# ---------------------------------------------------------------------------
# 2. Re-create robust management scripts in ~/bin
# ---------------------------------------------------------------------------
echo "--> Generating reliable helper management scripts in $BIN_DIR..."

# Start script
cat > "${BIN_DIR}/start-share-tool" << 'EOF'
#!/usr/bin/env bash
BACKEND_DIR="${HOME}/share-tool-dashboard/backend"
if [ -d "$BACKEND_DIR" ]; then
    cd "$BACKEND_DIR"
    if [ -f ".venv/bin/activate" ]; then
        source .venv/bin/activate
    fi
    exec uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2 &
    echo "🚀 Share-Tool backend started in background (PID: $!)."
else
    echo "❌ Error: Backend directory $BACKEND_DIR does not exist."
fi
EOF
chmod +x "${BIN_DIR}/start-share-tool"

# Stop script
cat > "${BIN_DIR}/stop-share-tool" << 'EOF'
#!/usr/bin/env bash
PIDS=$(pgrep -f "uvicorn main:app" || true)
if [ -n "$PIDS" ]; then
    kill $PIDS
    echo "🛑 Stopped Share-Tool backend processes: $PIDS"
else
    echo "ℹ️  No Share-Tool backend running."
fi
EOF
chmod +x "${BIN_DIR}/stop-share-tool"

# Status script
cat > "${BIN_DIR}/status-share-tool" << 'EOF'
#!/usr/bin/env bash
if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo "✅ Share-Tool backend is HEALTHY and responding on port 8000."
else
    echo "⚠️  Share-Tool backend is NOT running or unresponsive."
fi
EOF
chmod +x "${BIN_DIR}/status-share-tool"

# ---------------------------------------------------------------------------
# 3. Add clean Terminal Auto-Start function to ~/.bashrc
# ---------------------------------------------------------------------------
echo "--> Injecting clean Auto-Start guard into ~/.bashrc..."

MARKER="# >>> share-tool-autostart >>>"

if ! grep -qF "$MARKER" "$BASHRC" 2>/dev/null; then
    cat >> "$BASHRC" << 'EOF'

# >>> share-tool-autostart >>>
auto_start_backend() {
    if ! curl -s http://localhost:8000/health >/dev/null 2>&1; then
        echo "⚡ Auto-starting Share-Tool Backend..."
        "${HOME}/bin/start-share-tool" >/dev/null 2>&1 &
    fi
}
# To enable automatic start on terminal open, uncomment the line below:
# auto_start_backend
# <<< share-tool-autostart <<<
EOF
fi

# Ensure ~/bin is on PATH
if ! echo "$PATH" | grep -q "${HOME}/bin"; then
    echo 'export PATH="${HOME}/bin:${PATH}"' >> "$BASHRC"
fi

echo ""
echo "============================================================"
echo "✅ REPAIR COMPLETE"
echo "============================================================"
echo "1. Run: source ~/.bashrc"
echo "2. Use commands: start-share-tool | stop-share-tool | status-share-tool"
echo "3. To auto-start on terminal launch, uncomment 'auto_start_backend' in ~/.bashrc"
echo "============================================================"
