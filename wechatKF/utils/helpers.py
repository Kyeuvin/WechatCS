#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
辅助函数模块
"""

from datetime import datetime


def format_timestamp(timestamp):
    """格式化时间戳"""
    if isinstance(timestamp, str):
        timestamp = int(timestamp)
    if timestamp > 1000000000000:  # 毫秒时间戳
        timestamp = timestamp / 1000
    return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')


def generate_unique_msg_id(msgid, external_userid, send_time):
    """生成唯一消息ID"""
    return f"kf_{msgid}_{external_userid}_{send_time}"


def is_user_message(origin):
    """检查是否为用户消息"""
    return origin == 3


def is_reset_command(content):
    """检查是否为重置对话命令"""
    if not content:
        return False

    reset_keywords = ['重置', 'reset', '重新开始', '清空对话', '重新来', '重置对话']
    content_lower = content.lower().strip()
    return any(keyword in content_lower for keyword in reset_keywords)


def truncate_text(text, max_length=50):
    """截断文本"""
    if not text:
        return ""

    if len(text) <= max_length:
        return text

    return text[:max_length] + "..."


def safe_get_nested_value(data, keys, default=None):
    """安全获取嵌套字典的值"""
    try:
        result = data
        for key in keys:
            result = result[key]
        return result
    except (KeyError, TypeError):
        return default
