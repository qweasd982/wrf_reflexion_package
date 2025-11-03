import os
from manager import Manager


def main():

    basedir = os.path.abspath(os.path.dirname(__file__))
    workdir = os.path.join(basedir, "experiments")
    print(workdir)
    os.makedirs(workdir, exist_ok=True)
    wrf_workdir = "/home/zkk/Build_WRF/WRF/test/em_real" 
    best_track_csv = "./data/best_track.csv"  
    mgr = Manager(wrf_work_dir=wrf_workdir, best_track_csv=best_track_csv, persist_memory_path=os.path.join(basedir, "memory.json"))
    start_params = {"w_damping":0, "zdamp":5000, "dampcoef":0.2, "diff_opt":1, "km_opt":4, "diff_6th_opt":0, "diff_6th_factor":0.12}
    history = mgr.run_optimization(start_params, workdir, iterations=2, dry_run=True)
    for rec in history:
        print("=== Run", rec["id"], "summary ===")
        print("params:", rec["params"])
        print("eval:", rec["eval"])
        print("reflection:", rec["reflection"][:200] if isinstance(rec["reflection"], str) else rec["reflection"])
        print("proposals:", rec["proposals"])

if __name__ == "__main__":
    main()
