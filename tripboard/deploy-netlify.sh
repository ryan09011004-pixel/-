#!/usr/bin/env bash
# 트립보드를 Netlify에 올린다: index.html + '같이 하기' 함수(share).
# 토큰은 이 클라우드 환경의 네트워크 비밀값으로 저장돼 있고, 프록시가 Authorization 헤더에 넣어 준다.
# 사용: deploy-netlify.sh [index.html 경로] [share.zip 경로]
set -euo pipefail
SITE="${NETLIFY_SITE:-bf5f54ec-f1a4-49c9-9fb5-756bfcd5ca93}"   # admirable-mermaid-77c72c.netlify.app
DIR="$(cd "$(dirname "$0")" && pwd)"
HTML="${1:-$DIR/index.html}"; FN="${2:-$DIR/netlify/share.zip}"
API="https://api.netlify.com/api/v1"; AUTH="Authorization: Bearer proxy-injected"
SHA1=$(sha1sum "$HTML" | cut -d' ' -f1); FSHA=$(sha256sum "$FN" | cut -d' ' -f1)
RES=$(curl -sS -X POST "$API/sites/$SITE/deploys" -H "$AUTH" -H "Content-Type: application/json" \
  -d "{\"files\":{\"/index.html\":\"$SHA1\"},\"functions\":{\"share\":\"$FSHA\"}}")
ID=$(echo "$RES" | python3 -c "import json,sys;print(json.load(sys.stdin)['id'])")
NEED=$(echo "$RES" | python3 -c "import json,sys;d=json.load(sys.stdin);print(' '.join(d.get('required') or []),'|',' '.join(d.get('required_functions') or []))")
if echo "$NEED" | grep -q "$SHA1"; then curl -sS -X PUT "$API/deploys/$ID/files/index.html" -H "$AUTH" -H "Content-Type: application/octet-stream" --data-binary @"$HTML" -o /dev/null -w 'index %{http_code}\n'; fi
if echo "$NEED" | grep -q "$FSHA"; then curl -sS -X PUT "$API/deploys/$ID/functions/share?runtime=js" -H "$AUTH" -H "Content-Type: application/octet-stream" --data-binary @"$FN" -o /dev/null -w 'share %{http_code}\n'; fi
for i in $(seq 1 30); do ST=$(curl -sS "$API/deploys/$ID" -H "$AUTH" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('state'),d.get('error_message') or '')"); case "$ST" in ready*|error*) break;; esac; sleep 2; done
echo "deploy $ID: $ST"
