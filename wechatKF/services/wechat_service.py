#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
企业微信API服务模块
"""

import time
import requests
from config.settings import config
from utils.cache import cache_manager
from utils.helpers import format_timestamp


class WeChatService:
    def __init__(self):
        self.config = config.WECHAT_CONFIG
        self.cache_keys = config.CACHE_KEYS

    def get_access_token(self):
        """获取企业微信access_token（使用Memcache缓存）"""
        try:
            # 从缓存获取
            token_data = cache_manager.get(self.cache_keys['ACCESS_TOKEN'])

            if token_data and isinstance(token_data, dict):
                current_time = time.time()
                if current_time < token_data.get('expires_at', 0) - 300:  # 提前5分钟刷新
                    return token_data.get('token')

            # 重新获取
            url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={self.config['corp_id']}&corpsecret={self.config['corp_secret']}"

            response = requests.get(url, timeout=10)
            result = response.json()

            if result.get('errcode') == 0:
                token = result.get('access_token')
                expires_in = result.get('expires_in', 7200)
                current_time = time.time()

                # 保存到缓存
                token_data = {
                    "token": token,
                    "expires_at": current_time + expires_in
                }
                cache_manager.set(self.cache_keys['ACCESS_TOKEN'], token_data, expire=expires_in - 300)

                print(f"✅ 获取新的access_token，有效期至: {format_timestamp(token_data['expires_at'])}")
                return token
            else:
                print(f"❌ 获取access_token失败: {result}")
                return None

        except Exception as e:
            print(f"❌ 获取access_token异常: {e}")
            return None

    def send_kf_message(self, open_kf_id, external_userid, content):
        """发送客服消息"""
        try:
            access_token = self.get_access_token()
            if not access_token:
                print("❌ 无法获取access_token")
                return False

            url = f"https://qyapi.weixin.qq.com/cgi-bin/kf/send_msg?access_token={access_token}"
            data = {
                "touser": external_userid,
                "open_kfid": open_kf_id,
                "msgtype": "text",
                "text": {
                    "content": content
                }
            }

            response = requests.post(url, json=data, timeout=10)
            result = response.json()

            if result.get('errcode') == 0:
                print(f"✅ 客服消息发送成功: {content[:50]}...")
                return True
            else:
                print(f"❌ 客服消息发送失败: {result}")
                return False

        except Exception as e:
            print(f"❌ 发送客服消息异常: {e}")
            return False


# 全局微信服务实例
wechat_service = WeChatService()