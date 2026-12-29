#!/bin/bash
set -euo pipefail

OVPN_FILE="${OVPN_FILE:-/vpn/config.ovpn}"
AUTH_FILE="${AUTH_FILE:-/tmp/auth.txt}"
SOCKS_PORT="${SOCKS_PORT:-1080}"
HTTP_PORT="${HTTP_PORT:-3128}"
PROXY_USER="${PROXY_USER:-}"
PROXY_PASS="${PROXY_PASS:-}"
ALLOW_LAN="${ALLOW_LAN:-1}"
KILL_SWITCH="${KILL_SWITCH:-1}"
TINY_CFG="/tmp/tinyproxy.conf"
OVPN_PID_FILE="/var/run/openvpn.pid"
OVPN_LOG="/var/log/openvpn.log"

echo "[provpn] Starting OpenVPN with config: $OVPN_FILE"

if [ ! -f "$OVPN_FILE" ]; then
    echo "[provpn] ERROR: OVPN file not found: $OVPN_FILE"
    exit 1
fi

if [ -n "${VPN_USERNAME:-}" ] && [ -n "${VPN_PASSWORD:-}" ]; then
    printf '%s\n%s\n' "$VPN_USERNAME" "$VPN_PASSWORD" > "$AUTH_FILE"
    chmod 600 "$AUTH_FILE"
fi

WORK_OVPN="/tmp/config.ovpn"
cp "$OVPN_FILE" "$WORK_OVPN"

if grep -q "auth-user-pass" "$WORK_OVPN"; then
    sed -i 's|auth-user-pass.*|auth-user-pass '"$AUTH_FILE"'|g' "$WORK_OVPN"
elif [ -f "$AUTH_FILE" ]; then
    echo "auth-user-pass $AUTH_FILE" >> "$WORK_OVPN"
fi

# Capture Docker bridge interface & local subnet before OpenVPN changes routes
DEFAULT_IF=$(ip -o -4 route show to default | awk '{print $5}' | head -1 || true)
LOCAL_NET=""
if [ -n "$DEFAULT_IF" ]; then
    LOCAL_NET=$(ip -o -4 route show dev "$DEFAULT_IF" scope link | awk '{print $1}' | head -1 || true)
fi

# Extract VPN remote hosts before starting OpenVPN (for Kill-Switch allowlist)
REMOTE_HOSTS=()
while read -r _ host _rest; do
    if [ -n "${host:-}" ]; then
        REMOTE_HOSTS+=("$host")
    fi
done < <(grep -E '^[[:space:]]*remote[[:space:]]+' "$WORK_OVPN" 2>/dev/null || true)

RESOLVED_REMOTES=()
for h in "${REMOTE_HOSTS[@]}"; do
    if [[ "$h" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        RESOLVED_REMOTES+=("$h")
    else
        while read -r ip; do
            [ -n "$ip" ] && RESOLVED_REMOTES+=("$ip")
        done < <(getent ahostsv4 "$h" 2>/dev/null | awk '{print $1}' | sort -u || true)
    fi
done

openvpn --config "$WORK_OVPN" --daemon --log "$OVPN_LOG" --writepid "$OVPN_PID_FILE"

echo "[provpn] Waiting for VPN tunnel..."
TUN_IF=""
for i in $(seq 1 60); do
    TUN_IF=$(ip -o link show type tun 2>/dev/null | awk -F': ' '{print $2}' | head -1 || true)
    if [ -z "$TUN_IF" ]; then
        TUN_IF=$(ip -o link show type tap 2>/dev/null | awk -F': ' '{print $2}' | head -1 || true)
    fi
    if [ -n "$TUN_IF" ]; then
        echo "[provpn] VPN tunnel established on $TUN_IF"
        break
    fi
    if [ "$i" -eq 60 ]; then
        echo "[provpn] ERROR: VPN tunnel failed to establish"
        cat "$OVPN_LOG" 2>/dev/null || true
        exit 1
    fi
    sleep 2
done

# Ensure default traffic routes through TUN_IF without fragile /24 gateway assumptions
if [ -n "$TUN_IF" ]; then
    if ! ip route show | grep -qE "^(default|0\.0\.0\.0/1) .*dev ${TUN_IF}\b"; then
        ip route replace default dev "$TUN_IF" 2>/dev/null || true
        echo "[provpn] Added fallback default route via $TUN_IF"
    else
        echo "[provpn] Verified VPN route via $TUN_IF"
    fi
fi

# --- VPN Kill-Switch (iptables) ---
if [ "$KILL_SWITCH" = "1" ] && [ -n "$TUN_IF" ]; then
    echo "[provpn] Enabling iptables VPN Kill-Switch..."
    if iptables -F OUTPUT 2>/dev/null; then
        iptables -A OUTPUT -o lo -j ACCEPT
        iptables -A OUTPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT 2>/dev/null \
            || iptables -A OUTPUT -m state --state ESTABLISHED,RELATED -j ACCEPT 2>/dev/null || true
        # Allow local Docker bridge network so host <-> proxy port mapping keeps working
        if [ -n "$LOCAL_NET" ]; then
            iptables -A OUTPUT -d "$LOCAL_NET" -j ACCEPT
        fi
        # Allow OpenVPN re-keying / keepalive to remote VPN servers
        for rip in "${RESOLVED_REMOTES[@]}"; do
            iptables -A OUTPUT -d "$rip" -j ACCEPT
        done
        # Allow all traffic exiting through the VPN tunnel
        iptables -A OUTPUT -o "$TUN_IF" -j ACCEPT
        # Block any non-VPN outbound leak
        iptables -A OUTPUT -j REJECT --reject-with icmp-net-prohibited 2>/dev/null \
            || iptables -A OUTPUT -j DROP
        echo "[provpn] Kill-Switch active (strictly routed via $TUN_IF)"
    else
        echo "[provpn] WARNING: iptables unavailable; continuing without Kill-Switch"
    fi
fi

# Inside container bind 0.0.0.0 so Docker host port mapping (127.0.0.1 vs 0.0.0.0) controls LAN exposure
BIND_ADDR="0.0.0.0"

# --- SOCKS5 (microsocks) ---
MICROSOCKS_ARGS=(-i "$BIND_ADDR" -p "$SOCKS_PORT")
if [ -n "$PROXY_USER" ] && [ -n "$PROXY_PASS" ]; then
    MICROSOCKS_ARGS+=(-u "$PROXY_USER" -P "$PROXY_PASS")
fi
echo "[provpn] Starting microsocks SOCKS5 on ${BIND_ADDR}:${SOCKS_PORT}"
microsocks "${MICROSOCKS_ARGS[@]}" &
SOCKS_PID=$!

# --- HTTP (tinyproxy) ---
{
    echo "User nobody"
    echo "Group nogroup"
    echo "Port ${HTTP_PORT}"
    echo "Listen ${BIND_ADDR}"
    echo "Timeout 600"
    echo "MaxClients 100"
    echo "Allow 0.0.0.0/0"
    if [ -n "$PROXY_USER" ] && [ -n "$PROXY_PASS" ]; then
        echo "BasicAuth ${PROXY_USER} ${PROXY_PASS}"
    fi
    echo "DisableViaHeader Yes"
} > "$TINY_CFG"

echo "[provpn] Starting tinyproxy HTTP on ${BIND_ADDR}:${HTTP_PORT}"
tinyproxy -d -c "$TINY_CFG" &
HTTP_PID=$!

OVPN_PID=""
if [ -f "$OVPN_PID_FILE" ]; then
    OVPN_PID=$(cat "$OVPN_PID_FILE" 2>/dev/null || true)
fi

cleanup() {
    kill "$SOCKS_PID" "$HTTP_PID" 2>/dev/null || true
    if [ -n "$OVPN_PID" ]; then
        kill "$OVPN_PID" 2>/dev/null || true
    fi
}
trap cleanup EXIT INT TERM

# Watchdog: keep container alive only while SOCKS5, HTTP, OpenVPN, and TUN interface are healthy
while kill -0 "$SOCKS_PID" 2>/dev/null && kill -0 "$HTTP_PID" 2>/dev/null; do
    if [ -n "$OVPN_PID" ] && ! kill -0 "$OVPN_PID" 2>/dev/null; then
        echo "[provpn] ERROR: OpenVPN process exited"
        tail -n 40 "$OVPN_LOG" 2>/dev/null || true
        exit 1
    fi
    if ! ip link show "$TUN_IF" >/dev/null 2>&1; then
        echo "[provpn] ERROR: VPN tunnel interface $TUN_IF went down"
        tail -n 40 "$OVPN_LOG" 2>/dev/null || true
        exit 1
    fi
    sleep 5
done

echo "[provpn] ERROR: proxy process exited"
wait "$SOCKS_PID" || true
wait "$HTTP_PID" || true
exit 1
