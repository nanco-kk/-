#!/bin/bash
# 终端一键启动：./start.sh
cd "$(dirname "$0")"

PORT=8501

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

if ! "$PYTHON" -c "import openai" 2>/dev/null; then
  echo "正在安装依赖..."
  "$PIP" install -r requirements.txt -q
fi

lsof -ti:"$PORT" | xargs kill -9 2>/dev/null
sleep 1

echo "启动中 → http://localhost:$PORT"
exec "$STREAMLIT" run app.py --server.port "$PORT"
