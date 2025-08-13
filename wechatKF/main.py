#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
企业微信智能客服主入口文件
"""

from flask import Flask
from handlers.webhook_handler import webhook_bp
from config.settings import config

app = Flask(__name__)

# 注册蓝图
app.register_blueprint(webhook_bp)

if __name__ == '__main__':
    print("🚀 服务启动中...")
    print("📋 功能说明:")
    print("   - 企业微信Webhook接收: /webhook")
    print("   - 服务状态查询: /status")
    print("   - 清空缓存数据: /clear")
    print("   - 重置用户对话: /reset_conversation")
    print("💡 用户可发送 '重置'、'reset'、'重新开始'、'清空对话' 来重置对话上下文")
    app.run(host='0.0.0.0', port=11850)