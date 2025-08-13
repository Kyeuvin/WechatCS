#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
缓存操作模块
"""

import json
from pymemcache.client import base
from config.settings import config


class CacheManager:
    def __init__(self):
        self.mc = None
        self._init_memcache()

    def _init_memcache(self):
        """初始化Memcache连接"""
        try:
            self.mc = base.Client(
                (config.MEMCACHE_CONFIG['host'], int(config.MEMCACHE_CONFIG['port'])),
                connect_timeout=int(config.MEMCACHE_CONFIG['connect_timeout']),
                timeout=int(config.MEMCACHE_CONFIG['timeout'])
            )
            # 测试连接
            self.mc.set('test_connection', 'ok', expire=10)
            test_result = self.mc.get('test_connection')
            if test_result == b'ok':
                print("✅ Memcache 连接成功")
            else:
                print("⚠️ Memcache 连接测试失败")
        except Exception as e:
            print(f"❌ Memcache 连接失败: {e}")
            self.mc = None

    def set(self, key, value, expire=7200):
        """设置缓存"""
        if self.mc:
            try:
                if isinstance(value, (dict, list)):
                    value = json.dumps(value)
                self.mc.set(key.encode('utf-8'), value, expire=expire)
                return True
            except Exception as e:
                print(f"❌ 缓存设置失败 {key}: {e}")
        return False

    def get(self, key):
        """获取缓存"""
        if self.mc:
            try:
                result = self.mc.get(key.encode('utf-8'))
                if result:
                    result = result.decode('utf-8')
                    try:
                        return json.loads(result)
                    except:
                        return result
            except Exception as e:
                print(f"❌ 缓存获取失败 {key}: {e}")
        return None

    def delete(self, key):
        """删除缓存"""
        if self.mc:
            try:
                self.mc.delete(key.encode('utf-8'))
                return True
            except Exception as e:
                print(f"❌ 缓存删除失败 {key}: {e}")
        return False

    def exists(self, key):
        """检查缓存是否存在"""
        result = self.get(key)
        return result is not None


# 全局缓存管理器实例
cache_manager = CacheManager()