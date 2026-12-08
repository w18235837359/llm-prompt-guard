FROM pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# ① 先只复制 requirements.txt 并用清华源安装依赖（利用分层缓存）
COPY requirements.txt .
RUN pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# ② 再复制剩余项目代码到容器当前目录 /app
COPY . .

EXPOSE 8000

# ③ 容器默认启动命令（用 exec 数组格式 ["python", "-m", "uvicorn", ...] 监听 0.0.0.0:8000）
CMD ["python","-m","uvicorn","api.main:app","--host","0.0.0.0","--port","8000"]