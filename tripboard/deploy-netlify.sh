#!/usr/bin/env bash
# 트립보드를 Netlify 사이트에 올린다 (index.html 한 개를 zip으로 배포).
# 토큰은 이 클라우드 환경의 네트워크 비밀값으로 저장돼 있고, 프록시가 Authorization 헤더에 넣어 준다.
set -euo pipefail
SITE="${NETLIFY_SITE:-bf5f54ec-f1a4-49c9-9fb5-756bfcd5ca93}"   # admirable-mermaid-77c72c.netlify.app
DIR="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
cp "$DIR/index.html" "$TMP/index.html"
(cd "$TMP" && python3 -c "import zipfile;z=zipfile.ZipFile('site.zip','w',zipfile.ZIP_DEFLATED);z.write('index.html');z.close()")
curl -sS -X POST "https://api.netlify.com/api/v1/sites/$SITE/deploys" \
  -H "Authorization: Bearer proxy-injected" -H "Content-Type: application/zip" \
  --data-binary @"$TMP/site.zip" -o "$TMP/out.json" -w '%{http_code}\n'
python3 -c "import json,sys;d=json.load(open('$TMP/out.json'));print(d.get('id'),d.get('state'),d.get('deploy_ssl_url') or d.get('message'))"
