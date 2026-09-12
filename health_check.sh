#!/bin/bash
URL="http://127.0.0.1:9999/health"
TOKEN="***REMOVED_A18_OLD_1***"
CHAT_ID="YOUR_CHAT_ID"  # ваш ID чата (можно узнать у @userinfobot)

RESPONSE=$(curl -s $URL)
if ! echo "$RESPONSE" | grep -q '"status":"healthy"'; then
    curl -s -X POST "https://api.telegram.org/bot$TOKEN/sendMessage" \
        -d "chat_id=$CHAT_ID&text=⚠️ A18 RAG RADAR health check failed! Response: $RESPONSE"
fi
