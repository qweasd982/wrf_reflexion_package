"""
utils/get_completion.py
本模块用于与本地 Ollama 大模型交互，以获取优化建议或反思结果。
模型名称: qwen2.5:7b
"""

import subprocess  # 用于在Python中调用系统命令
import json

def get_completion(prompt: str, max_tokens: int = 1024) -> str:
    """
    使用本地 Ollama 模型 qwen2.5:7b 生成回复。
    参数:
        prompt (str): 输入给模型的提示词
        max_tokens (int): 输出的最大token数量（可选）
    返回:
        str: 模型输出的文本内容
    """
    try:
        # 调用 Ollama 命令行接口运行本地模型 qwen2.5:7b
        # 传入提示词 prompt，并捕获标准输出
        result = subprocess.run(
            ["ollama", "run", "qwen2.5:7b"],
            input=prompt.encode("utf-8"),  # 将prompt以UTF-8编码传入模型
            capture_output=True,            # 捕获模型输出
            timeout=600                     # 设置超时时间，避免死锁
        )

        # 如果执行成功，result.stdout将包含模型生成的文本
        output = result.stdout.decode("utf-8").strip()

        # 有时模型输出中可能包含JSON字符串或其他结构化内容
        # 若检测到JSON格式，则尝试解析并格式化返回
        try:
            parsed = json.loads(output)
            if isinstance(parsed, dict):
                return json.dumps(parsed, ensure_ascii=False, indent=2)
        except json.JSONDecodeError:
            pass

        # 否则直接返回原始文本
        return output

    except subprocess.TimeoutExpired:
        return "错误：Ollama 调用超时（超过600秒）。"
    except FileNotFoundError:
        return "错误：未找到 Ollama 命令，请确认 Ollama 已安装并在系统 PATH 中。"
    except Exception as e:
        return f"错误：调用 Ollama 时出现异常 - {str(e)}"
