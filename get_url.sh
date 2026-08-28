#!/bin/bash
grep -o 'https://.*\.trycloudflare\.com' ~/AntiVavilon/data/cloudflared.log | tail -n 1
