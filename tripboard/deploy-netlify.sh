#!/usr/bin/env bash
# 트립보드를 Netlify에 올린다: 앱 화면(index.html = web/head.html + 본문), 휴대폰 설치용 파일(web/),
# 함수 share(같이 하기) · hours(구글 영업시간) · account(계정).
# 토큰은 이 클라우드 환경의 네트워크 비밀값으로 저장돼 있고, 프록시가 Authorization 헤더에 넣어 준다.
# 사용: deploy-netlify.sh [index.html 경로(첫 7줄은 머리말)]
set -euo pipefail
SITE="${NETLIFY_SITE:-bf5f54ec-f1a4-49c9-9fb5-756bfcd5ca93}"   # admirable-mermaid-77c72c.netlify.app
DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="${1:-$DIR/index.html}"; FNS=(share hours account)
API="https://api.netlify.com/api/v1"; AUTH="Authorization: Bearer proxy-injected"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
{ cat "$DIR/web/head.html"; tail -n +8 "$SRC"; } > "$TMP/index.html"
declare -A FILES=( ["/index.html"]="$TMP/index.html" )
for f in manifest.webmanifest sw.js icon-192.png icon-512.png apple-touch-icon.png favicon.png _headers privacy.html terms.html; do FILES["/$f"]="$DIR/web/$f"; done
FJ=""; for k in "${!FILES[@]}"; do FJ+="\"$k\":\"$(sha1sum "${FILES[$k]}" | cut -d' ' -f1)\","; done
NJ=""; for f in "${FNS[@]}"; do NJ+="\"$f\":\"$(sha256sum "$DIR/netlify/$f.zip" | cut -d' ' -f1)\","; done
RES=$(curl -sS -X POST "$API/sites/$SITE/deploys" -H "$AUTH" -H "Content-Type: application/json" -d "{\"files\":{${FJ%,}},\"functions\":{${NJ%,}}}")
ID=$(echo "$RES" | python3 -c "import json,sys;print(json.load(sys.stdin).get('id',''))" 2>/dev/null || true)
if [ -z "$ID" ]; then echo "넷이 배포를 거절했어요: $(echo "$RES" | head -c 400)"; exit 3; fi
NEED=$(echo "$RES" | python3 -c "import json,sys;d=json.load(sys.stdin);print(' '.join(d.get('required') or []),'|',' '.join(d.get('required_functions') or []))")
for k in "${!FILES[@]}"; do
  if echo "$NEED" | grep -q "$(sha1sum "${FILES[$k]}" | cut -d' ' -f1)"; then curl -sS -X PUT "$API/deploys/$ID/files${k}" -H "$AUTH" -H "Content-Type: application/octet-stream" --data-binary @"${FILES[$k]}" -o /dev/null -w "$k %{http_code}\n"; fi
done
for f in "${FNS[@]}"; do
  if echo "$NEED" | grep -q "$(sha256sum "$DIR/netlify/$f.zip" | cut -d' ' -f1)"; then curl -sS -X PUT "$API/deploys/$ID/functions/$f?runtime=js" -H "$AUTH" -H "Content-Type: application/octet-stream" --data-binary @"$DIR/netlify/$f.zip" -o /dev/null -w "$f %{http_code}\n"; fi
done
for i in $(seq 1 30); do ST=$(curl -sS "$API/deploys/$ID" -H "$AUTH" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('state'),d.get('error_message') or '')"); case "$ST" in ready*|error*) break;; esac; sleep 2; done
echo "deploy $ID: $ST"
