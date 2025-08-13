#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Webhook处理器模块
"""

import time
from flask import Blueprint, request, jsonify
from config.settings import config
from utils.cache import cache_manager
from utils.crypto import WXBizMsgCrypt
from services.message_service import message_service
from services.dify_service import dify_service

# 创建蓝图
webhook_bp = Blueprint('webhook', __name__)

# 初始化加解密工具
wx_crypt = WXBizMsgCrypt(
    config.WECHAT_CONFIG['token'],
    config.WECHAT_CONFIG['encoding_aes_key'],
    config.WECHAT_CONFIG['corp_id']
)


@webhook_bp.route('/webhook', methods=['GET', 'POST'])
def webhook():
    """企业微信Webhook处理"""
    try:
        if request.method == 'GET':
            # 验证URL有效性
            return verify_url()
        else:
            # 处理消息
            return handle_message()
    except Exception as e:
        print(f"❌ Webhook处理异常: {e}")
        import traceback
        traceback.print_exc()
        return "error", 500


def verify_url():
    """验证URL有效性（GET请求）"""
    try:
        msg_signature = request.args.get('msg_signature')
        timestamp = request.args.get('timestamp')
        nonce = request.args.get('nonce')
        echostr = request.args.get('echostr')

        if not all([msg_signature, timestamp, nonce, echostr]):
            return "参数缺失", 400

        # 验证签名
        signature = wx_crypt.sha1(config.WECHAT_CONFIG['token'], timestamp, nonce, echostr)

        if signature == msg_signature:
            print("✅ URL验证成功")
            # 解密echostr
            decrypted = wx_crypt.decrypt(echostr, config.WECHAT_CONFIG['corp_id'])
            return decrypted if decrypted else echostr
        else:
            print("❌ URL验证失败：签名不匹配")
            return "签名验证失败", 403

    except Exception as e:
        print(f"❌ URL验证异常: {e}")
        return "验证失败", 500


def handle_message():
    """处理POST消息"""
    try:
        # 防重放检查
        if not check_request_validity():
            return "重复请求", 400

        msg_signature = request.args.get('msg_signature')
        timestamp = request.args.get('timestamp')
        nonce = request.args.get('nonce')

        if not all([msg_signature, timestamp, nonce]):
            return "参数缺失", 400

        # 获取加密的消息内容
        encrypt_msg = request.data.decode('utf-8')

        # 提取Encrypt字段
        import xml.etree.ElementTree as ET
        root = ET.fromstring(encrypt_msg)
        encrypt_content = root.find('Encrypt').text

        # 验证签名
        signature = wx_crypt.sha1(config.WECHAT_CONFIG['token'], timestamp, nonce, encrypt_content)

        if signature != msg_signature:
            print("❌ 消息签名验证失败")
            return "签名验证失败", 403

        # 解密消息
        decrypted_msg = wx_crypt.decrypt(encrypt_content, config.WECHAT_CONFIG['corp_id'])

        if not decrypted_msg:
            print("❌ 消息解密失败")
            return "解密失败", 400

        print(f"📥 收到解密消息: {decrypted_msg}")

        # 处理消息
        success = message_service.process_message(decrypted_msg)

        if success:
            return "success"
        else:
            return "处理失败", 500

    except Exception as e:
        print(f"❌ 消息处理异常: {e}")
        import traceback
        traceback.print_exc()
        return "处理异常", 500


def check_request_validity():
    """检查请求有效性，防止重放攻击"""
    try:
        timestamp = request.args.get('timestamp')
        nonce = request.args.get('nonce')

        if not timestamp or not nonce:
            return False

        # 检查时间戳（5分钟内有效）
        current_time = int(time.time())
        request_time = int(timestamp)

        if abs(current_time - request_time) > 300:  # 5分钟
            print(f"⚠️ 请求时间戳过期: {request_time}")
            return False

        # 检查请求是否已处理（防重放）
        request_key = f"{config.CACHE_KEYS['REQUEST_PREFIX']}{timestamp}_{nonce}"

        if cache_manager.exists(request_key):
            print(f"⚠️ 重复请求: {request_key}")
            return False

        # 标记请求已处理
        cache_manager.set(request_key, "processed", expire=600)  # 10分钟过期
        return True

    except Exception as e:
        print(f"❌ 请求有效性检查失败: {e}")
        return False


@webhook_bp.route('/status', methods=['GET'])
def status():
    """服务状态检查"""
    try:
        status_info = {
            "service": "企业微信智能客服",
            "status": "running",
            "timestamp": int(time.time()),
            "cache_status": "connected" if cache_manager.mc else "disconnected"
        }
        return jsonify(status_info)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@webhook_bp.route('/clear', methods=['POST'])
def clear_cache():
    """清空缓存数据"""
    try:
        # 这里可以添加具体的清理逻辑
        return jsonify({"message": "缓存清理完成"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@webhook_bp.route('/reset_conversation', methods=['POST'])
def reset_conversation():
    """重置用户对话"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')

        if not user_id:
            return jsonify({"error": "缺少user_id参数"}), 400

        success = dify_service.reset_user_conversation(user_id)

        if success:
            return jsonify({"message": f"用户 {user_id} 的对话已重置"})
        else:
            return jsonify({"error": "重置失败"}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500