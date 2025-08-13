#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
"""

from configparser import ConfigParser
import os

class Config:
    def __init__(self, config_file='./config.ini'):
        self.cfg = ConfigParser()
        self.cfg.read(config_file)

        # 企业微信配置
        self.WECHAT_CONFIG = dict(self.cfg.items('CONFIG'))

        # Memcache配置
        self.MEMCACHE_CONFIG = dict(self.cfg.items('MEMCACHE'))

        # 缓存键名常量
        self.CACHE_KEYS = {
            'ACCESS_TOKEN': 'wechat_access_token',
            'CURSOR_PREFIX': 'wechat_cursor_',
            'PROCESSED_MSG_PREFIX': 'wechat_processed_',
            'REQUEST_PREFIX': 'wechat_request_',
            'CONVERSATION_PREFIX': 'dify_conversation_'
        }

# 全局配置实例
config = Config()