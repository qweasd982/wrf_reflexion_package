import os
import re
import subprocess
from pathlib import Path

class Executor:
    # 初始化，支持可选的 namelist 模板路径
    def __init__(self, template_namelist: str = None):
        self.template_namelist = Path(template_namelist) if template_namelist else None

    
    def generate_namelist(self, params: dict, out_dir: str, workdir ,run_id: int) -> str:
        print("-------------------------开始生成namelist.input----------------------------")
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        out_namelist_dir = os.path.join(workdir, f"run_{run_id}")
        
        os.makedirs(out_namelist_dir, exist_ok=True)
        out_namelist_dir = Path(out_namelist_dir)
        namelist = f"""&time_control
run_days                            = 4,
run_hours                           = 18,
run_minutes                         = 0,
run_seconds                         = 0,
start_year                          = 2011, 
start_month                         = 09,   
start_day                           = 25,   
start_hour                          = 00,   
end_year                            = 2011, 
end_month                           = 09,   
end_day                             = 29,   
end_hour                            = 18,   
interval_seconds                    = 21600,
input_from_file                     = .true.,
history_interval                    = 360,  
frames_per_outfile                  = 1, 
restart                             = .false.,
restart_interval                    = 360,
io_form_history                     = 2,
io_form_restart                     = 2,
io_form_input                       = 2,
io_form_boundary                    = 2,
history_outname = '/home/zkk/Build_WRF/WRF/test/em_real/wrfout/wrf_run{run_id}/wrfout_d<domain>_<date>'
/

&domains
time_step                           = 30,
time_step_fract_num                 = 0,
time_step_fract_den                 = 1,
max_dom                             = 1,
e_we                                = 256,    
e_sn                                = 158,    
e_vert                              = 33,    
p_top_requested                     = 5000,
num_metgrid_levels                  = 27,
num_metgrid_soil_levels             = 4,
dx                                  = 9000, 
dy                                  = 9000, 
grid_id                             = 1,     
parent_id                           = 0,     
i_parent_start                      = 1,    
j_parent_start                      = 1,     
parent_grid_ratio                   = 1,     
parent_time_step_ratio              = 1,    
feedback                            = 1,
smooth_option                       = 0,
sfcp_to_sfcp = .true.,
/

&physics
mp_physics                          = 3,     
ra_lw_physics                       = 1,     
ra_sw_physics                       = 1,     
radt                                = 30,    
sf_sfclay_physics                   = 1,     
sf_surface_physics                  = 2,     
bl_pbl_physics                      = 1,     
bldt                                = 0,    
cu_physics                          = 1,     
cudt                                = 5,     
isfflx                              = 1,
ifsnow                              = 1,
icloud                              = 1,
surface_input_source                = 1,
num_soil_layers                     = 4,
sf_urban_physics                    = 0,   
/

&fdda
/

&dynamics
hybrid_opt                          = 2, 
w_damping                           = {params.get('w_damping')},
diff_opt                            = {params.get('diff_opt')},      
km_opt                              = {params.get('km_opt')},      
diff_6th_opt                        = {params.get('diff_6th_opt')},      
diff_6th_factor                     = {params.get('diff_6th_factor')},   
base_temp                           = 290.
damp_opt                            = 3,
zdamp                               = {params.get('zdamp')}.,  
dampcoef                            = {params.get('dampcoef')},    
khdif                               = 0,      
kvdif                               = 0,      
non_hydrostatic                     = .true., 
moist_adv_opt                       = 1,      
scalar_adv_opt                      = 1,         
gwd_opt                             = 1,
/

&bdy_control
spec_bdy_width                      = 5,
specified                           = .true.
/

&grib2
/

&namelist_quilt
nio_tasks_per_group = 0,
nio_groups = 1,
/

"""

        out_path = out_dir / "namelist.input"
        out_namelist_dir = out_namelist_dir / "namelist.input"
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(namelist)
        with open(out_namelist_dir, 'w', encoding="utf-8") as f:
            f.write(namelist)
        print("-------------------------结束生成namelist.input----------------------------")
        return str(out_namelist_dir)


    # 生成 namelist.input 并写入指定目录
    # def generate_namelist(self, params: dict, out_dir: str, workdir ,run_id: int) -> str:
    #     print("-------------------------开始生成namelist.input----------------------------")
    #     out_dir = Path(out_dir)
    #     out_dir.mkdir(parents=True, exist_ok=True)
    #     out_namelist_dir = os.path.join(workdir, f"run_{run_id}")
        
    #     os.makedirs(out_namelist_dir, exist_ok=True)
    #     out_namelist_dir = Path(out_namelist_dir)
    #     target_params = {
    #         'w_damping': r'w_damping\s*=\s*\d+',
    #         'zdamp': r'zdamp\s*=\s*\d+\.?\d*',
    #         'dampcoef': r'dampcoef\s*=\s*\d+\.?\d*',
    #         'diff_opt': r'diff_opt\s*=\s*\d+',
    #         'km_opt': r'km_opt\s*=\s*\d+',
    #         'diff_6th_opt': r'diff_6th_opt\s*=\s*\d+',
    #         'diff_6th_factor': r'diff_6th_factor\s*=\s*\d+\.?\d*'
    #     }
    #     # 读取模板或使用简易默认模板
    #     if self.template_namelist and self.template_namelist.exists():
    #         with open(self.template_namelist, "r", encoding="utf-8") as fh:
    #             content = fh.read()
    #     else:
    #         content = "&physics\n mp_physics = 3,\n ra_lw_physics = 1,\n ra_sw_physics = 1,\n/\n&dynamics\n time_step = 90,\n/\n"
    #     # 替换参数：键格式 "section:key"
    #     for composite_key, val in params.items():
    #         if composite_key in target_params:
    #             # 构建精确匹配模式
    #             pattern = target_params[composite_key]
    #             # 使用捕获组保留参数名和等号部分
    #             pattern_with_capture = f'({composite_key}\\s*=\\s*)[^,\\n\\r]+'
    #             # 执行替换
    #             content = re.sub(pattern_with_capture, f'\\g<1>{val}', content, flags=re.IGNORECASE)
    #     out_path = out_dir / "namelist.input"
    #     out_namelist_dir = out_namelist_dir / "namelist.input"
    #     with open(out_path, "w", encoding="utf-8") as fh:
    #         fh.write(content)
    #     with open(out_namelist_dir, 'w', encoding="utf-8") as f:
    #         f.write(content)
    #     print("-------------------------结束生成namelist.input----------------------------")
    #     return str(out_namelist_dir)

    # 运行 WRF：dry_run=True 时模拟输出，dry_run=False 时尝试调用 real.exe 与 wrf.exe
    def run_wrf(self, run_dir: str, wrf_out_dir:str ,dry_run: bool = True, real_exe: str = "real.exe", wrf_exe: str = "wrf.exe", env: dict = None) -> str:
        print("-------------------------开始运行WRF----------------------------")
        run_dir = Path(run_dir)
        wrf_out_dir = Path(wrf_out_dir)
        """
        if dry_run:
            simulated = "/home/zkk/Build_WRF/WRF/test/em_real/wrfout/wrf_run1" 
            # with open(simulated, "w", encoding="utf-8") as fh:
            #     fh.write("SIMULATED WRF OUTPUT\n")
            return simulated
        # 真实运行路径：检查 namelist
        namelist = run_dir / "namelist.input"
        if not namelist.exists():
            raise FileNotFoundError("namelist.input not found in run_dir; please generate it first.")
        proc_env = os.environ.copy()
        if env:
            proc_env.update(env)
        # 调用 real.exe
        subprocess.run([real_exe], cwd=str(run_dir), env=proc_env, check=True)
        # 调用 wrf.exe（实际可能需要 mpirun 前缀）
        subprocess.run([wrf_exe], cwd=str(run_dir), env=proc_env, check=True)
        """
        if dry_run:
            files = list(wrf_out_dir.glob("wrfout*"))
            if not files:
                raise FileNotFoundError("WRF did not produce any wrfout files")
            files.sort(key=lambda p: p.name, reverse=False)
            print("-------------------------结束运行WRF----------------------------")
            return files
        else:
            # # 真实运行路径：检查 namelist
            namelist = run_dir / "namelist.input"
            if not namelist.exists():
                raise FileNotFoundError("namelist.input not found in run_dir; please generate it first.")
            proc_env = os.environ.copy()
            if env:
                proc_env.update(env)
            # 调用 real.exe
            # print(f"实际工作目录: {str(run_dir)}")  # 检查输出路径是否正确
            real_cmd = os.path.join(run_dir,real_exe)
            # subprocess.run([real_exe], cwd=str(run_dir), env=proc_env, check=True)
            print("-------------------------开始执行real.exe----------------------------")
            subprocess.run(real_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,text=True, cwd=run_dir)
            # print("result",result)
            print("-------------------------结束执行real.exe----------------------------")
            # 调用 wrf.exe（实际可能需要 mpirun 前缀）
            print("-------------------------开始执行wrf.exe----------------------------")
            wrf_cmd = os.path.join(run_dir, wrf_exe)
            mpirun_cmd = [
                "mpirun",
                "-np",str(20),
                wrf_cmd
            ]
            # subprocess.run([wrf_exe], cwd=str(run_dir), env=proc_env, check=True)
            subprocess.run(mpirun_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,text=True, cwd=run_dir)
            print("-------------------------结束执行wrf.exe----------------------------")
            files = list(wrf_out_dir.glob("wrfout*"))
            if not files:
                raise FileNotFoundError("WRF did not produce any wrfout files")
            files.sort(key=lambda p: p.name, reverse=False)
            print("-------------------------结束运行WRF----------------------------")
            return files
