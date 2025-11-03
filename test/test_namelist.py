import re

import sys
from pathlib import Path
# 步骤1：获取项目根目录的绝对路径
# a.py的路径是：project/A/a.py → 父目录是A → 再上一级就是根目录project
root_dir = str(Path(__file__).parent.parent)  # 向上两级找到根目录

# 步骤2：将根目录添加到Python搜索路径
sys.path.append(root_dir)

start_params = {"w_damping":111110, "zdamp":8000, "dampcoef":100, "diff_opt":1000000000000, "km_opt":40000000000, "diff_6th_opt":1000000000000000, "diff_6th_factor":0.10000000000000002}

from template.namelist import namelist

result = namelist

target_params = {
        'w_damping': r'w_damping\s*=\s*\d+',
        'zdamp': r'zdamp\s*=\s*\d+\.?\d*',
        'dampcoef': r'dampcoef\s*=\s*\d+\.?\d*',
        'diff_opt': r'diff_opt\s*=\s*\d+',
        'km_opt': r'km_opt\s*=\s*\d+',
        'diff_6th_opt': r'diff_6th_opt\s*=\s*\d+',
        'diff_6th_factor': r'diff_6th_factor\s*=\s*\d+\.?\d*'
    }
    
for param, new_value in start_params.items():
    if param in target_params:
            # 构建精确匹配模式
        pattern = target_params[param]
            # 使用捕获组保留参数名和等号部分
        pattern_with_capture = f'({param}\\s*=\\s*)[^,\\n\\r]+'
            
            # 执行替换
        result = re.sub(pattern_with_capture, f'\\g<1>{new_value}', result, flags=re.IGNORECASE)



print(result)