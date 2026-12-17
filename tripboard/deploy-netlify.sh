#!/usr/bin/env bash
# 트립보드를 Netlify에 올린다: index.html + 함수 share(같이 하기), hours(구글 영업시간).
# 토큰은 이 클라우드 환경의 네트워크 비밀값으로 저장돼 있고, 프록시가 Authorization 헤더에 넣어 준다.
# 사용: deploy-netlify.sh [index.html 경로]
set -euo pipefail
SITE="${NETLIFY_SITE:-bf5f54ec-f1a4-49c9-9fb5-756bfcd5ca93}"   # admirable-mermaid-77c72c.netlify.app
DIR="$(cd "$(dirname "$0")" && pwd)"
HTML="${1:-$DIR/index.html}"; FNS=(share hours)
API="https://api.netlify.com/api/v1"; AUTH="Authorization: Bearer proxy-injected"
SHA1=$(sha1sum "$HTML" | cut -d' ' -f1)
FJSON=$(for f in "${FNS[@]}"; do printf '"%s":"%s",' "$f" "$(sha256sum "$DIR/netlify/$f.zip" | cut -d' ' -f1)"; done)
RES=$(curl -sS -X POST "$API/sites/$SITE/deploys" -H "$AUTH" -H "Content-Type: application/json" \
  -d "{\"files\":{\"/index.html\":\"$SHA1\"},\"functions\":{${FJSON%,}}}")
ID=$(echo "$RES" | python3 -c "import json,sys;print(json.load(sys.stdin)['id'])")
NEED=$(echo "$RES" | python3 -c "import json,sys;d=json.load(sys.stdin);print(' '.join(d.get('required') or []),'|',' '.join(d.get('required_functions') or []))")
if echo "$NEED" | grep -q "$SHA1"; then curl -sS -X PUT "$API/deploys/$ID/files/index.html" -H "$AUTH" -H "Content-Type: application/octet-stream" --data-binary @"$HTML" -o /dev/null -w 'index %{http_code}\n'; fi
for f in "${FNS[@]}"; do
  FS=$(sha256sum "$DIR/netlify/$f.zip" | cut -d' ' -f1)
  if echo "$NEED" | grep -q "$FS"; then curl -sS -X PUT "$API/deploys/$ID/functions/$f?runtime=js" -H "$AUTH" -H "Content-Type: application/octet-stream" --data-binary @"$DIR/netlify/$f.zip" -o /dev/null -w "$f %{http_code}\n"; fi
done
for i in $(seq 1 30); do ST=$(curl -sS "$API/deploys/$ID" -H "$AUTH" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('state'),d.get('error_message') or '')"); case "$ST" in ready*|error*) break;; esac; sleep 2; done
echo "deploy $ID: $ST"
