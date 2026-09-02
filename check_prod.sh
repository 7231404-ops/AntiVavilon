#!/bin/bash
echo "=== $(date) ==="
curl -s --max-time 5 https://a18.a18.systems/ | grep -q "A18.Interface" && echo "a18.a18.systems OK" || echo "a18.a18.systems FAIL"
curl -s --max-time 5 https://api.a18.systems/ | grep -q "AntiVavilon" && echo "api.a18.systems OK" || echo "api.a18.systems FAIL"
ps aux | grep -E "cloudflared.*a18-prod" | grep -v grep | wc -l | xargs echo "cloudflared procs:"
ps aux | grep "a18_interface.*8765" | grep -v grep | wc -l | xargs echo "interface procs:"
