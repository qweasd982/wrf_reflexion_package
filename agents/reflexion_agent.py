# -*- coding: utf-8 -*-
# reflexion_agent.py - 仅使用大模型（LLM）生成反思与参数建议，要求 LLM 返回 JSON 格式的 proposals
import json
from typing import Dict, Any, List
from utils.get_completion import get_completion
from client.ollama_client import OllamaClient

class ReflexionAgent:
    def __init__(self, model: str = "qwen2.5:7b", max_tokens: int = 512, temperature: float = 0.2):
        self.model = model
        self.max_tokens = int(max_tokens)
        self.temperature = float(temperature)
        self.ollama_client = OllamaClient()

    def analyze(self, eval_info,namelist_path:str ) -> str:
        print("-------------------------开始分析结果----------------------------")
        eval_info = json.dumps(eval_info, ensure_ascii=False, indent=2)

        # print('111111111111:',namelist_path) 
        # /home/zkk/op/wrf_reflexion_package/wrf_reflexion_package/experiments/run_1/namelist.input
        # /home/zkk/op/wrf_reflexion_package/wrf_reflexion_package/experiments/experiments/run_1/namelist.input

        with open(namelist_path, 'r') as f:
            content = f.read()

        prompt = f"""
你是一位资深数值天气预报专家，专注于热带气旋（台风）模拟与诊断。
你熟悉WRF（Weather Research and Forecasting Model）及其物理方案（微物理、积云、边界层、地表层、辐射等）的敏感性分析。
你的任务是基于给定的模拟结果与真实观测数据，撰写一份结构化的科学反思（Reflection），分析台风路径模拟的偏差、可能原因及改进方向。

在回答中请保持逻辑清晰、语言正式、具有科研报告的风格。
我将提供以下两类信息，请根据它们撰写一份结构化的模型反思报告，最终的字数要控制在400字以内，且使用中文：
1.模拟结果内容
包含以下字段：
time：模拟时间
ob_lat_lon：观测的台风中心纬度与经度。
sim_lat_lon：WRF模拟得到的台风中心纬度与经度。
distance_err：模拟与观测之间的空间误差（单位 km）。
内容为：{eval_info}。
2.namelist.input
我将提供该文件的完整内容。
内容为：{content}。
请你综合分析以上两类信息，撰写一份结构化的 Reflection（反思报告），包含以下部分：
1.描述模拟与观测路径的总体偏差（空间误差变化趋势、偏移方向等）。
2.指出误差较大的时段或区域。
3.分析可能的原因，但仅能从namelist.input中这些参数选项进行分析问题原因，参数为：w_damping,zdamp,dampcoef,diff_opt,km_opt,diff_6th_opt，diff_6th_factor。
4.分析的结果需包含w_damping,zdamp,dampcoef,diff_opt,km_opt,diff_6th_opt，diff_6th_factor参数当前的选择，要结合这些参数进行分析。
        """
        # prompt += json.dumps(eval_info, ensure_ascii=False, indent=2)
    
        # resp = get_completion(prompt, model=self.model, max_tokens=self.max_tokens, temperature=self.temperature)
        resp = self.ollama_client.generate_response(prompt)['response']
        # print(resp)
        # raise ValueError("终止程序!!!!!!!")
        print("-------------------------分析结果结束----------------------------")
        return resp

    def propose(self, long_memory, short_memory, namelist_path) -> Dict[str, Any]:
        print("-------------------------开始生成新的参数----------------------------")
        
        prompt = """
你是一位资深的WRF数值天气模式专家。你的任务是基于给定的评估结果、短期记忆与当前反思，
请提出针对 namelist.input 的参数优化建议。请严格输出一个 可解析的 JSON 对象，格式如下且仅包含这些参数：
{
"proposals": {
    "w_damping": 0,
    "zdamp": 0,
    "dampcoef":0.2,
    "diff_opt":1,
    "km_opt":4,
    "diff_6th_opt":0, 
    "diff_6th_factor":0.12
},
"rationale": "简要说明修改理由，包括诊断结果支持与物理机理依据。"
}
要求：
1.所有键值必须使用 "参数名": 值 的命名方式。
2.参数需满足可调节范围，w_damping:0或1，推荐1, zdamp:5000~8000, 
dampcoef:0.1~0.2, diff_opt:1或2, km_opt:1或2或3或4,
diff_6th_opt:0或1或2, diff_6th_factor:0.1~0.2
3.proposals 中仅包含需要修改的参数，不输出未改动的部分。
4.rationale 中需简明说明修改逻辑（如数值稳定性、台风路径偏差等原因）。
5.禁止输出除JSON内容以外的任何内容（如文字说明、代码块外的注释等，绝对不要包含任何格式标记，如```json或类似标记，
不要出现json这个单词，确保输出内容可以直接使用）。
"""
        prompt += ('\n'+'下面是每一次运行WRF后对结果的反思'+'\n')
        for i in range(len(long_memory)):
            prompt += (f'第{i+1}次模拟的反思' + '\n' + long_memory[i] + '\n')
        
        prompt += ('下面是最近一次运行参数的选择和评测结果（短期记忆）'+'\n')
        prompt += str(short_memory) + '\n' + '下面是短期记忆中参数说明：' + '\n'
        prompt += """
time：模拟时间
ob_lat_lon：观测的台风中心纬度与经度。
sim_lat_lon：WRF模拟得到的台风中心纬度与经度。
distance_err：模拟与观测之间的空间误差（单位 km）。
        """

        # print("1111111111111111111:",prompt)

        # resp = get_completion(prompt, model=self.model, max_tokens=self.max_tokens, temperature=self.temperature)
        resp = self.ollama_client.generate_response(prompt)['response']
        # print("resp:",resp)
        try:
            parsed = json.loads(resp)
            if isinstance(parsed, dict):
                print("-------------------------结束生成新的参数----------------------------")
                return parsed.get("proposals", {})
            else:
                return {}
        except Exception:
            return {}
