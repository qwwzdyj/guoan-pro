#!/usr/bin/env bash
# 部署果安扣 Pro：后端代理 + 前端更新 + nginx /api/ 反代
set -euo pipefail

STAGED=/tmp/guoan-upload
WEBROOT=/var/www/guoan
NGINX_CFG=/etc/nginx/sites-enabled/guoan-proxy
NGINX_BAK_DIR=/etc/nginx/backups
SERVICE_NAME=guoan-backend

echo "==> [1/7] 安装 Python 依赖（flask + requests）"
if ! python3 -c "import flask, requests" 2>/dev/null; then
    sudo apt-get update -qq
    sudo apt-get install -y -qq python3-flask python3-requests
fi
python3 -c "import flask, requests; print('   flask=', flask.__version__, ' requests=', requests.__version__)"

echo "==> [2/7] 复制前端 + 后端到 $WEBROOT"
sudo cp -f "$STAGED/index.html" "$WEBROOT/"
sudo cp -f "$STAGED/app.js"     "$WEBROOT/"
sudo cp -f "$STAGED/backend.py" "$WEBROOT/"
sudo cp -f "$STAGED/qr.png" "$STAGED/qr-label.png" "$STAGED/qr-strip.png" "$WEBROOT/" 2>/dev/null || true
sudo chown -R www-data:www-data "$WEBROOT"
sudo chmod -R o+rX "$WEBROOT"
# backend.py 必须 ubuntu 用户能读（systemd 用 ubuntu 启动）
sudo chmod o+r "$WEBROOT/backend.py"

echo "==> [3/7] 安装 systemd 单元"
sudo cp -f "$STAGED/guoan-backend.service" "/etc/systemd/system/$SERVICE_NAME.service"
sudo systemctl daemon-reload

echo "==> [4/7] 启动 / 重启后端"
sudo systemctl enable "$SERVICE_NAME" >/dev/null
sudo systemctl restart "$SERVICE_NAME"
sleep 1.5
sudo systemctl --no-pager --lines=10 status "$SERVICE_NAME" || true
echo "   本地健康检查："
curl -s http://127.0.0.1:8765/api/health || true
echo

echo "==> [5/7] 注入 nginx /guoan/api/ 反代（仅当未存在）"
sudo mkdir -p "$NGINX_BAK_DIR"
sudo cp -a "$NGINX_CFG" "$NGINX_BAK_DIR/guoan-proxy.bak.$(date +%Y%m%d-%H%M%S)"

if sudo grep -q 'location ^~ /guoan/api/' "$NGINX_CFG"; then
    echo "   /guoan/api/ 已存在 — 跳过"
else
    sudo python3 <<'PY'
path = "/etc/nginx/sites-enabled/guoan-proxy"
content = open(path).read()
marker = "    # ---- 果安扣 Pro demo (hackathon) ----"
if marker not in content:
    # 兜底：找到 SPA shell 之前插入
    marker = "    # SPA shell:"
insertion = (
"    # ---- 果安扣 Pro · 后端 API 反代 ----\n"
"    location ^~ /guoan/api/ {\n"
"        proxy_pass http://127.0.0.1:8765/api/;\n"
"        proxy_http_version 1.1;\n"
"        proxy_set_header Host $host;\n"
"        proxy_set_header X-Real-IP $remote_addr;\n"
"        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n"
"        proxy_set_header X-Forwarded-Proto $scheme;\n"
"        client_max_body_size 20M;\n"
"        proxy_read_timeout 120s;\n"
"        proxy_send_timeout 120s;\n"
"        add_header Cache-Control \"no-store\" always;\n"
"    }\n\n"
)
new = content.replace(marker, insertion + marker, 1)
open(path, "w").write(new)
print("   inserted /guoan/api/ proxy block")
PY
fi

echo "==> [6/7] nginx -t + reload"
sudo nginx -t
sudo systemctl reload nginx

echo "==> [7/7] 端到端测试"
curl -s -o /dev/null -w "   /guoan/             HTTP=%{http_code}\n" http://127.0.0.1/guoan/
curl -s -o /dev/null -w "   /guoan/qr.png       HTTP=%{http_code}\n" http://127.0.0.1/guoan/qr.png
curl -s -o /dev/null -w "   /guoan/api/health   HTTP=%{http_code}\n" http://127.0.0.1/guoan/api/health
echo "✓ 部署完成"
