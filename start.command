#!/bin/bash
# 双击此文件即可启动公众号排版编辑器（macOS）
cd "$(dirname "$0")"

PORT=8501

# 优先使用项目虚拟环境
if [ -x ".venv/bin/streamlit" ]; then
  PYTHON=".venv/bin/python"
  PIP=".venv/bin/pip"
  STREAMLIT=".venv/bin/streamlit"
elif [ -x "/opt/anaconda3/bin/streamlit" ]; then
  PYTHON="/opt/anaconda3/bin/python"
  PIP="/opt/anaconda3/bin/pip"
  STREAMLIT="/opt/anaconda3/bin/streamlit"
else
  PYTHON="python3"
  PIP="pip3"
  STREAMLIT="streamlit"
fi

# 首次或缺依赖时自动安装
if ! "$PYTHON" -c "import openai" 2>/dev/null; then
  echo "正在安装依赖，请稍候..."
  "$PIP" install -r requirements.txt -q
fi

# 若端口已被占用，尝试结束旧进程
if lsof -ti:"$PORT" >/dev/null 2>&1; then
  echo "端口 $PORT 已被占用，正在重启..."
  lsof -ti:"$PORT" | xargs kill -9 2>/dev/null
  sleep 1
fi

echo "正在启动，浏览器将自动打开 http://localhost:$PORT"
echo "关闭此窗口即停止服务。"
echo ""

"$STREAMLIT" run app.py --server.port "$PORT"
