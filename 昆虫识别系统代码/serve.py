# -*- coding: utf-8 -*-
import socket
import random
import os
from flask import Flask, render_template, request, jsonify

app = Flask(__name__, template_folder='templates', static_folder='static')

# =========================
# 工具函数
# =========================
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

# 昆虫类别（与前端 JS 保持一致）
INSECT_CLASSES = ['瓢虫', '蚂蚁', '蜜蜂', '蜻蜓', '蝉', '蝗虫', '蝴蝶']

# =========================
# 路由 1：主页（显示 index.html）
# =========================
@app.route("/")
def index():
    local_ip = get_local_ip()
    # render_template 会自动去 templates 文件夹找 index.html
    return render_template("index.html", local_ip=local_ip)

# =========================
# 路由 2：处理图片识别（API接口）
# =========================
@app.route("/predict", methods=["POST"])
def predict():
    if 'image' not in request.files:
        return jsonify({"error": "没有上传图片"}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "没有选择文件"}), 400
    
    # 模拟识别过程（这里你可以替换成真实的模型预测代码）
    # 1. 读取图片
    # image_data = file.read()
    
    # 2. 模拟预测结果
    result = random.choice(INSECT_CLASSES)
    confidence = random.uniform(0.85, 0.99)
    
    # 3. 返回 JSON 结果给前端
    return jsonify({
        "insect": result,
        "confidence": round(confidence * 100, 2)
    })

# =========================
# 服务器启动
# =========================
if __name__ == "__main__":
    local_ip = get_local_ip()
    port = 5000

    print("=" * 60)
    print("🐞 智能昆虫识别系统 - 公网访问模式")
    print("=" * 60)
    print(f"✅ Flask Web 服务已启动")
    print(f"🔹 本地访问:   http://127.0.0.1:{port}")
    print(f"🔹 局域网访问: http://{local_ip}:{port}")
    print(f"🔹 公网访问:   http://1.14.43.238:{port}")
    print("=" * 60)

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )