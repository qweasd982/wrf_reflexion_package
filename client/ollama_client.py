import requests
import time
from typing import Dict, Any, Optional

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", model_name: str = "qwen2.5:7b"):
        self.base_url = base_url
        self.model_name = model_name
        self.generate_url = f"{base_url}/api/generate"
        self.chat_url = f"{base_url}/api/chat"
        
        # 测试连接
        self.test_connection()

    # 可以供用户进行选择的，获取所有模型
    def get_available_models(self) -> list:
        """获取可用的模型列表"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                return response.json().get("models", [])
            return []
        except:
            return []
    
    def test_connection(self):
        """测试Ollama服务连接"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                print("✅ Ollama服务连接成功")
                # 检查模型是否可用
                models = response.json().get("models", [])
                available_models = [model["name"] for model in models]
                if self.model_name not in available_models:
                    print(f"⚠️  模型 {self.model_name} 未找到，可用模型: {available_models}")
            else:
                print("❌ Ollama服务连接失败")
        except requests.exceptions.ConnectionError:
            print("❌ 无法连接到Ollama服务，请确保Ollama正在运行")
            raise

    def generate_response(self, 
                         prompt: str, 
                         system_prompt: Optional[str] = None,
                         temperature: float = 0.3,
                         max_tokens: int = 3000,
                         **kwargs) -> Dict[str, Any]:
        """
        生成响应 - 基础生成API
        """
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "top_p": 0.9,
                "top_k": 40,
                "repeat_penalty": 1.1
            }
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        payload.update(kwargs)
        
        try:
            start_time = time.time()
            response = requests.post(self.generate_url, json=payload, timeout=300)
            response.raise_for_status()
            elapsed_time = time.time() - start_time
            
            result = response.json()
            
            return {
                "success": True,
                "response": result.get("response", ""),
                "model": result.get("model", self.model_name),
                "prompt_eval_count": result.get("prompt_eval_count", 0),
                "eval_count": result.get("eval_count", 0),
                "total_duration": result.get("total_duration", 0),
                "elapsed_time": elapsed_time
            }
        
        # 都是一些异常处理
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "请求超时",
                "response": ""
            }
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "连接错误",
                "response": ""
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"API错误: {str(e)}",
                "response": ""
            }
