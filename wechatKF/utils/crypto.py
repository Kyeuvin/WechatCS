#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
企业微信消息加解密模块
"""

import hashlib
import base64
import struct
from Crypto.Cipher import AES

class WXBizMsgCrypt:
    """企业微信消息加解密类"""

    def __init__(self, token, encoding_aes_key, corp_id):
        self.token = token
        self.encoding_aes_key = encoding_aes_key
        self.corp_id = corp_id

    def sha1(self, token, timestamp, nonce, encrypt):
        """SHA1签名"""
        sortlist = [token, timestamp, nonce, encrypt]
        sortlist.sort()
        sha = hashlib.sha1("".join(sortlist).encode('utf-8'))
        return sha.hexdigest()

    def decrypt(self, text, corp_id):
        """解密消息"""
        try:
            # 补齐Base64填充
            key_with_padding = self.encoding_aes_key + "=" * (4 - len(self.encoding_aes_key) % 4)
            key = base64.b64decode(key_with_padding)

            # 补齐Base64填充
            msg_with_padding = text + "=" * (4 - len(text) % 4)
            encrypt_msg_bytes = base64.b64decode(msg_with_padding)

            # AES解密
            iv = key[:16]
            cipher = AES.new(key, AES.MODE_CBC, iv)
            decrypted = cipher.decrypt(encrypt_msg_bytes)

            # 去除PKCS7填充
            pad_len = decrypted[-1]
            if isinstance(pad_len, str):
                pad_len = ord(pad_len)
            decrypted = decrypted[:-pad_len]

            # 跳过16字节随机数
            content = decrypted[16:]

            # 使用大端序读取长度
            xml_len = struct.unpack(">I", content[:4])[0]

            # 提取XML内容和corp_id
            xml_content = content[4:4 + xml_len]
            remaining = content[4 + xml_len:]
            from_corp_id = remaining.decode('utf-8').rstrip('\0')

            if from_corp_id != corp_id:
                print(f"⚠️  Corp ID不匹配: 期望={corp_id}, 实际={from_corp_id}")
                return None

            return xml_content.decode('utf-8')
        except Exception as e:
            print(f"❌ 解密失败: {e}")
            return None