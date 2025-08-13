#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dify API服务模块
"""

import requests
from config.settings import config
from utils.cache import cache_manager


class DifyService:
    def __init__(self):
        self.config = config.WECHAT_CONFIG
        self.cache_keys = config.CACHE_KEYS

    def get_conversation_id(self, user_id):
        """获取用户的conversation_id"""
        conversation_key = f"{self.cache_keys['CONVERSATION_PREFIX']}{user_id}"
        return cache_manager.get(conversation_key)

    def set_conversation_id(self, user_id, conversation_id):
        """设置用户的conversation_id"""
        conversation_key = f"{self.cache_keys['CONVERSATION_PREFIX']}{user_id}"
        return cache_manager.set(conversation_key, conversation_id, expire=86400 * 30)  # 30天过期

    def reset_user_conversation(self, user_id):
        """重置用户的对话上下文"""
        conversation_key = f"{self.cache_keys['CONVERSATION_PREFIX']}{user_id}"
        result = cache_manager.delete(conversation_key)
        if result:
            print(f"🔄 已重置用户 {user_id} 的对话上下文")
        return result

    def call_dify_api(self, message, user_id):
        """调用Dify API获取回复，自动管理conversation_id"""
        try:
            # 先尝试获取用户的conversation_id
            conversation_id = self.get_conversation_id(user_id)

            url = f"{self.config['dify_api_base']}/chat-messages"
            headers = {
                'Authorization': f"Bearer {self.config['dify_api_key']}",
                'Content-Type': 'application/json'
            }

            data = {
                "inputs": {},
                "query": message,
                "response_mode": "blocking",
                "user": user_id,
            }

            # 如果有conversation_id则加入请求
            if conversation_id:
                data["conversation_id"] = conversation_id
                print(f"🔗 使用已有的conversation_id: {conversation_id}")
            else:
                print(f"🆕 首次对话，将创建新的conversation_id")

            response = requests.post(url, json=data, headers=headers, timeout=30)

            if response.status_code == 200:
                result = response.json()
                answer = result.get('answer', '抱歉，我无法理解您的问题。')

                # 获取并保存conversation_id
                new_conversation_id = result.get('conversation_id')
                if new_conversation_id:
                    if not conversation_id:
                        # 首次对话，保存新的conversation_id
                        self.set_conversation_id(user_id, new_conversation_id)
                        print(f"💾 保存新的conversation_id: {new_conversation_id}")
                    elif new_conversation_id != conversation_id:
                        # conversation_id发生变化，更新缓存
                        self.set_conversation_id(user_id, new_conversation_id)
                        print(f"🔄 更新conversation_id: {conversation_id} -> {new_conversation_id}")

                print(f"✅ Dify API调用成功，回复: {answer[:50]}...")
                return answer
            else:
                print(f"❌ Dify API调用失败: 状态码 {response.status_code} 内容: {response.text}")
                return '抱歉，服务暂时不可用，请稍后再试。'

        except Exception as e:
            print(f"❌ 调用Dify API失败: {e}")
            import traceback
            traceback.print_exc()
            return '抱歉，服务出现异常，请稍后再试。'


# 全局Dify服务实例
dify_service = DifyService()