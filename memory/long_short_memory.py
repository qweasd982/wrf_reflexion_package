# -*- coding: utf-8 -*-
# long_short_memory.py - 长短期记忆模块（字符串列表形式），与原仓库风格兼容
import os  # 文件与路径操作
import json  # JSON 序列化/反序列化

class LongShortMemory:
    # 初始化长短期记忆，支持持久化路径与短期窗口大小
    def __init__(self, persist_path: str = None, short_window: int = 3):
        self.persist_path = persist_path  # 持久化文件路径
        self.short_window = int(short_window)  # 短期窗口大小
        self.long_memory = []  # 长期记忆保存为字符串列表
        # 如果持久化文件存在则尝试加载
        if self.persist_path and os.path.exists(self.persist_path):
            try:
                with open(self.persist_path, "r", encoding="utf-8") as fh:
                    data = json.load(fh)  # 解析 JSON 文件
                if isinstance(data, list):
                    self.long_memory = data  # 恢复长期记忆
            except Exception:
                # 加载失败则忽略，保持空记忆
                self.long_memory = []

    # 追加新的反思到长期记忆并写回磁盘（如果配置了持久化路径）
    def append(self, reflection: str):
        if not isinstance(reflection, str):
            raise ValueError("reflection must be a string")  # 类型校验，确保为字符串
        self.long_memory.append(reflection)  # 将反思追加到列表末尾
        if self.persist_path:
            try:
                with open(self.persist_path, "w", encoding="utf-8") as fh:
                    json.dump(self.long_memory, fh, ensure_ascii=False, indent=2)  # 写入持久化文件
            except Exception:
                # 忽略写入错误，不影响主流程
                pass

    # 返回短期记忆（最近 short_window 条）
    def short_memory(self):
        return list(self.long_memory[-self.short_window:])

    # 返回长期记忆的完整副本
    def all_memory(self):
        return list(self.long_memory)
