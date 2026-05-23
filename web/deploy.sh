#!/usr/bin/env bash
# Server-side deploy script for 果安扣 Pro demo
# Adds an isolated /guoan/ subpath to existing nginx without touching site config
set -euo pipefail

WEBROOT=/var/www/guoan
NGINX_CFG=/etc/nginx/sites-enabled/guoan-proxy
STAGED_DIR=/tmp/guoan-upload

echo "==> [1/5] 准备 webroot $WEBROOT"
sudo mkdir -p "$WEBROOT"
sudo cp -f "$STAGED_DIR"/index.html "$WEBROOT/"
sudo cp -f "$STAGED_DIR"/app.js "$WEBROOT/"
sudo chown -R www-data:www-data "$WEBROOT"
sudo chmod -R o+rX "$WEBROOT"
ls -la "$WEBROOT"

echo "==> [2/5] 备份 nginx 配置"
BAK="$NGINX_CFG.bak.$(date +%Y%m%d-%H%M%S)"
sudo cp -a "$NGINX_CFG" "$BAK"
echo "    -> $BAK"

echo "==> [3/5] 注入 /guoan/ location（仅当未存在）"
if sudo grep -q 'location ^~ /guoan/' "$NGINX_CFG"; then
    echo "    /guoan/ 已存在 — 跳过注入"
else
    sudo python3 <<'PY'
import io, sys
path = "/etc/nginx/sites-enabled/guoan-proxy"
content = open(path).read()
marker = "    # SPA shell:"
if marker not in content:
    print("FATAL: marker not found", file=sys.stderr); sys.exit(2)
insertion = (
"    # ---- 果安扣 Pro demo (hackathon) ----\n"
"    # ^~ 优先级高于正则 location，确保 /guoan/ 下的 png/jpg/json 等\n"
"    # 不会被现有 \\.(png|jpg|...) 正则块截走\n"
"    location ^~ /guoan/ {\n"
"        alias /var/www/guoan/;\n"
"        index index.html;\n"
"        try_files $uri $uri/ =404;\n"
"        add_header Cache-Control \"no-cache, no-store, must-revalidate\" always;\n"
"        add_header Access-Control-Allow-Origin \"*\" always;\n"
"    }\n"
"\n"
"    # ---- end 果安扣 demo ----\n\n"
)
new = content.replace(marker, insertion + marker, 1)
open(path, "w").write(new)
print("    inserted /guoan/ block")
PY
fi

echo "==> [4/5] nginx -t 验证 + reload"
sudo nginx -t
sudo systemctl reload nginx

echo "==> [5/5] 本地连通性测试"
curl -s -o /dev/null -w "    /guoan/         HTTP=%{http_code}\n" http://127.0.0.1/guoan/
curl -s -o /dev/null -w "    /guoan/app.js   HTTP=%{http_code}\n" http://127.0.0.1/guoan/app.js
echo "✓ 部署完成"
