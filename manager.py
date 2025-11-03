# -*- coding: utf-8 -*-
# main.py - 包含 Manager（管理器），负责组织一次完整的试验：生成、运行、评估、反思、建议
import os
from memory.long_short_memory import LongShortMemory
from agents.executor import Executor
from agents.evaluator import Evaluator
from agents.reflexion_agent import ReflexionAgent
from typing import Dict, Any
# from template.namelist import namelist

class Manager:
    def __init__(self, wrf_work_dir: str, best_track_csv: str, persist_memory_path: str = None, llm_model: str = "qwen2.5:7b"):
        # 初始化组件：记忆、执行者、评估器、自反思代理
        self.executor = Executor("/home/zkk/op/wrf_reflexion_package/wrf_reflexion_package/template/namelist.py")  # 提供namelist模板
        self.evaluator = Evaluator(best_track_csv)
        self.reflexion = ReflexionAgent(model=llm_model)
        self.run_history = []
        self.wrf_work_dir = wrf_work_dir

        self.short_memory = None  # 存储短期记忆  短期记忆的格式是 observation + action
        self.long_memory = []   # 一个数组，存储长期记忆，长期记忆是反思

    def single_trial(self, params: Dict[str, Any], workdir: str, run_id, dry_run: bool = True, real_exe: str = "real.exe", wrf_exe: str = "wrf.exe", env: dict = None):
        # run_id = len(self.run_history) + 1
        rd = os.path.join(self.wrf_work_dir)
        wrf_out_rd = os.path.join(self.wrf_work_dir, f"wrfout/wrf_run{run_id}")
        os.makedirs(rd, exist_ok=True)
        namelist_path = self.executor.generate_namelist(params, rd, workdir ,run_id) 
        out_path = self.executor.run_wrf(rd, wrf_out_rd, dry_run=dry_run, real_exe=real_exe, wrf_exe=wrf_exe, env=env)  # 输出路径
        eval_info = self.evaluator.evaluate(out_path)  # 返回模拟轨迹和观测轨迹还有距离误差
        # print("哈哈哈哈:",eval_info)
        self.short_memory['模拟结果'] = eval_info  # 将模拟结果也加入到短期记忆
        reflection = self.reflexion.analyze(eval_info, namelist_path)  # 分析

        # print("reflection:",reflection)

        self.long_memory.append(reflection)  # 记录长期记忆
        # 构建新的查询   系统指令+长期记忆+任务+短期记忆+
        proposals = self.reflexion.propose(self.long_memory, self.short_memory, namelist_path) #, reflection)
        # print("proposals:",proposals)
        record = {'id': run_id, 'namelist': namelist_path, 'wrf_output': out_path, 'eval': eval_info, 'reflection': reflection, 'proposals': proposals}
        self.short_memory = proposals
        return record

    def run_optimization(self, start_params: Dict[str, Any], workdir: str, iterations: int = 5, dry_run: bool = True, real_exe: str = "real.exe", wrf_exe: str = "wrf.exe", env: dict = None):
        os.makedirs(workdir, exist_ok=True)
        current = dict(start_params)
        self.short_memory = current  # 短期记忆
        for i in range(iterations):
            if i == 0:
                rec = self.single_trial(current, workdir, i+1 ,dry_run=True, real_exe=real_exe, wrf_exe=wrf_exe, env=env)
            else:
                rec = self.single_trial(current, workdir,i+1 ,dry_run=False, real_exe=real_exe, wrf_exe=wrf_exe, env=env)
            if isinstance(rec.get('proposals'), dict) and rec['proposals']:
                for k, v in rec['proposals'].items():
                    current[k] = v
        return self.run_history
