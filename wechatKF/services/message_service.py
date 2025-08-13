#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
消息处理服务模块
"""

import xml.etree.ElementTree as ET
from config.settings import config
from utils.cache import cache_manager
from utils.helpers import format_timestamp, generate_unique_msg_id, is_user_message, is_reset_command
from services.wechat_service import wechat_service
from services.dify_service import dify_service


class MessageService:
    def __init__(self):
        self.cache_keys = config.CACHE_KEYS

    def process_message(self, xml_content):
        """处理解密后的XML消息"""
        try:
            print(f"📥 开始处理消息: {xml_content}")

            # 解析XML消息
            msg_data = self.parse_xml_message(xml_content)
            if not msg_data:
                return False

            msg_type = msg_data.get('MsgType', '')

            if msg_type == 'event':
                return self.process_event_message(msg_data)
            elif msg_type == 'text':
                return self.process_text_message(msg_data)
            else:
                print(f"❓ 未处理的消息类型: {msg_type}")
                return True  # 返回True避免重复处理

        except Exception as e:
            print(f"❌ 消息处理失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    def parse_xml_message(self, xml_content):
        """解析XML消息"""
        try:
            root = ET.fromstring(xml_content)
            msg_data = {}

            for child in root:
                msg_data[child.tag] = child.text

            return msg_data
        except Exception as e:
            print(f"❌ XML解析失败: {e}")
            return None

    def process_event_message(self, msg_data):
        """处理事件消息"""
        try:
            event = msg_data.get('Event', '')
            print(f"🎯 事件类型: {event}")

            if event == 'kf_msg_or_event':
                # 客服消息事件
                token = msg_data.get('Token', '')
                open_kf_id = msg_data.get('OpenKfId', '')

                if token and open_kf_id:
                    return self.fetch_and_process_kf_messages(token, open_kf_id)
                else:
                    print("❌ 缺少token或open_kf_id")
                    return False
            else:
                print(f"❓ 未处理的事件类型: {event}")
                return True

        except Exception as e:
            print(f"❌ 事件消息处理失败: {e}")
            return False

    def process_text_message(self, msg_data):
        """处理普通文本消息"""
        try:
            from_user = msg_data.get('FromUserName', '')
            content = msg_data.get('Content', '')
            message_id = msg_data.get('MsgId', '')
            create_time = msg_data.get('CreateTime', '')

            print(f"💬 普通文本消息:")
            print(f"   发送用户: {from_user}")
            print(f"   消息内容: {content}")
            print(f"   消息ID: {message_id}")
            print(f"   发送时间: {format_timestamp(create_time)}")

            # 这里可以添加对普通文本消息的处理逻辑
            return True

        except Exception as e:
            print(f"❌ 文本消息处理失败: {e}")
            return False

    def fetch_and_process_kf_messages(self, token, open_kf_id):
        """获取并处理企业微信客服消息"""
        try:
            access_token = wechat_service.get_access_token()
            if not access_token:
                print("❌ 无法获取access_token")
                return False

            # 调用客服API获取消息
            url = f"https://qyapi.weixin.qq.com/cgi-bin/kf/sync_msg?access_token={access_token}"

            # 从缓存获取cursor
            cursor = self.get_message_cursor(open_kf_id)

            # 构建请求数据
            data = {
                "token": token,
                "limit": 100,
                "voice_format": 0,
                "open_kfid": open_kf_id
            }

            if cursor:
                data["cursor"] = cursor

            import requests
            response = requests.post(url, json=data, timeout=10)
            result = response.json()

            print(f"📨 客服API响应: {result}")

            if result.get('errcode') == 0:
                msg_list = result.get('msg_list', [])
                next_cursor = result.get('next_cursor', "")

                print(f"📊 获取到 {len(msg_list)} 条消息")

                # 处理消息
                for msg in msg_list:
                    self.process_single_kf_message(msg, open_kf_id)

                # 更新cursor
                if next_cursor:
                    self.set_message_cursor(open_kf_id, next_cursor)

                return True
            else:
                print(f"❌ 客服API调用失败: {result}")
                return False

        except Exception as e:
            print(f"❌ 获取客服消息失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    def process_single_kf_message(self, msg, open_kf_id):
        """处理单条客服消息"""
        try:
            msgtype = msg.get('msgtype', '')
            msgid = msg.get('msgid', '')
            send_time = msg.get('send_time', 0)
            origin = msg.get('origin', 0)
            external_userid = msg.get('external_userid', '')

            print(f"📨 消息: {msgtype} from {external_userid}")

            # 生成唯一消息ID
            unique_msg_id = generate_unique_msg_id(msgid, external_userid, send_time)

            # 检查是否已处理
            if self.is_duplicate_message(unique_msg_id):
                print(f"⚠️ 重复消息，跳过")
                return

            # 只处理来自用户的消息
            if not is_user_message(origin):
                print(f"📤 跳过非用户消息")
                self.mark_message_processed(unique_msg_id)
                return

            # 处理不同类型的消息
            if msgtype == 'text':
                content = msg.get('text', {}).get('content', '')
                print(f"💬 用户文本: {content}")

                # 检查重置命令
                if is_reset_command(content):
                    reply = "对话已重置，我们重新开始吧！"
                    dify_service.reset_user_conversation(external_userid)
                else:
                    # 调用Dify API
                    reply = dify_service.call_dify_api(content, external_userid)

                # 发送回复
                wechat_service.send_kf_message(open_kf_id, external_userid, reply)

            else:
                # 其他类型消息的默认回复
                reply = "抱歉，我暂时无法处理这种类型的消息。请发送文字消息。"
                wechat_service.send_kf_message(open_kf_id, external_userid, reply)

            # 标记已处理
            self.mark_message_processed(unique_msg_id)

        except Exception as e:
            print(f"❌ 处理单条消息失败: {e}")
            import traceback
            traceback.print_exc()

    def get_message_cursor(self, open_kf_id):
        """获取消息游标"""
        cursor_key = f"{self.cache_keys['CURSOR_PREFIX']}{open_kf_id}"
        return cache_manager.get(cursor_key) or ""

    def set_message_cursor(self, open_kf_id, cursor):
        """设置消息游标"""
        cursor_key = f"{self.cache_keys['CURSOR_PREFIX']}{open_kf_id}"
        return cache_manager.set(cursor_key, cursor, expire=86400 * 7)  # 7天过期

    def is_duplicate_message(self, msg_id):
        """检查是否为重复消息"""
        key = f"{self.cache_keys['PROCESSED_MSG_PREFIX']}{msg_id}"
        return cache_manager.exists(key)

    def mark_message_processed(self, msg_id):
        """标记消息已处理"""
        key = f"{self.cache_keys['PROCESSED_MSG_PREFIX']}{msg_id}"
        cache_manager.set(key, "processed", expire=86400)  # 24小时过期


# 全局消息服务实例
message_service = MessageService()