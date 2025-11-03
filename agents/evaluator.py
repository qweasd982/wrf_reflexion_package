# -*- coding: utf-8 -*-
# evaluator.py - 真实评估模块：计算台风轨迹与强度误差（与 best-track 对比）
import os
import xarray as xr
import pandas as pd
import numpy as np
from math import radians, sin, cos, asin, sqrt
from typing import List, Dict, Any
from wrf import getvar, to_np, latlon_coords
from netCDF4 import Dataset  # 读取netCDF格式文件的库

def haversine(lat1, lon1, lat2, lon2):
    # 计算两点之间大圆距离（公里）
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    R = 6371.0
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return R * c

class Evaluator:
    # 初始化，传入 best-track CSV 路径
    def __init__(self, best_track_csv: str):
        self.best_track_csv = best_track_csv
        self.obs = None

    # 加载并规范化观测数据
    def load_observations(self):
        if not self.best_track_csv or not os.path.exists(self.best_track_csv):
            raise FileNotFoundError("best_track_csv not found; please provide a valid path")
        df = pd.read_csv(self.best_track_csv)
        time_cols = '时间'
        if not time_cols:
            raise ValueError("best-track CSV must contain a time column named 'time'/'datetime'/'date'")
        
        time = []   # 后续进行优化
        for i in df['时间']:
            i = str(i)
            timei = i[:4]+'-'+i[4:6]+ '-' + i[6:8]+'-'+i[8:]
            time.append(timei)

        lat = []
        for i in df['纬度']:
            lat.append(i)
        lon = []
        for i in df['经度']:
            lon.append(i)
        
        result = []
        for i in range(len(lon)):
            result.append({"time":time[i], "lat":lat[i], "lon":lon[i]})

        # df = {"time":time, "lat":lat, "lon":lon}
        # df = pd.DataFrame(df)
        self.obs = result

    # 从 wrf 输出中提取每个时间步的中心位置
    def extract_track_from_wrf(self, wrf_output_path) -> List[Dict[str, Any]]:
        # ds = xr.open_dataset(wrf_output_path)
        # print(ds['ITIMESTEP'].values)
        track_data = []
        
        for file_path in sorted(wrf_output_path):
            # ds = xr.open_dataset(file_path)
            ds = Dataset(file_path)  # 打开netCDF文件
            slp = getvar(ds, "slp", timeidx=0)
            lats, lons = latlon_coords(slp)
            slp_np = to_np(slp)
            lat_np = to_np(lats)
            lon_np = to_np(lons)
            min_idx = np.argmin(slp_np)
            iy, ix = np.unravel_index(min_idx, slp_np.shape)

            # 6️⃣ 获取最低气压及对应经纬度
            min_slp = float(slp_np[iy, ix])
            min_lat = float(lat_np[iy, ix])
            min_lon = float(lon_np[iy, ix])

            # 7️⃣ 获取文件时间
            time_str = str(slp.Time.values)
            track_data.append({
            "time": time_str,
            "min_slp(hPa)": min_slp,
            "lat": min_lat,
            "lon": min_lon
            })

            ds.close()  # ✅ 及时关闭文件，防止句柄泄漏
        return track_data
            # loc = np.where(np.array(ds['PSFC'].values == ds['PSFC'].values.min()) == True)
            # print("哈哈哈哈",loc)
            # p = ds[p_var].values
            
            # 找到气压最小值的位置索引
            # min_idx = np.unravel_index(np.nanargmin(p), p.shape)
            # # 提取最小气压值和对应位置的经纬度
            # min_p = float(p[min_idx])
            # center_lat = float(lat_grid[min_idx[0], min_idx[1]])
            # center_lon = float(lon_grid[min_idx[0], min_idx[1]])


        # times = None
        # if 'XTIME' in ds.variables:
        #     try:
        #         times = pd.to_datetime(ds['XTIME'].values)
        #     except Exception:
        #         times = None
        # if times is None and 'Times' in ds.variables:
        #     try:
        #         times = pd.to_datetime([''.join([c.decode('utf-8') for c in t]) if isinstance(t[0], bytes) else str(t) for t in ds['Times'].values])
        #     except Exception:
        #         try:
        #             times = pd.to_datetime(ds['Times'].astype(str).values)
        #         except Exception:
        #             times = None
        # lat_var = None; lon_var = None
        # for cand in ('XLAT', 'XLAT_M', 'lat', 'latitude'):
        #     if cand in ds.variables or cand in ds.coords:
        #         lat_var = cand; break
        # for cand in ('XLONG', 'XLONG_M', 'lon', 'longitude'):
        #     if cand in ds.variables or cand in ds.coords:
        #         lon_var = cand; break
        # if not lat_var or not lon_var:
        #     raise ValueError("Cannot find XLAT/XLONG in WRF output; ensure grid lat/lon present")
        # u_candidates = [v for v in ('U10', 'U_10M', 'u10') if v in ds.variables]
        # v_candidates = [v for v in ('V10', 'V_10M', 'v10') if v in ds.variables]
        # use_wind = False
        # if u_candidates and v_candidates:
        #     u_var = u_candidates[0]; v_var = v_candidates[0]; use_wind = True
        # p_var = None; use_pressure = False
        # for cand in ('PSFC', 'P', 'pressure'):
        #     if cand in ds.variables:
        #         p_var = cand; use_pressure = True; break
        # lat_arr = ds[lat_var].values; lon_arr = ds[lon_var].values
        # if lat_arr.ndim == 3:
        #     lat_grid = lat_arr[0,:,:]; lon_grid = lon_arr[0,:,:]
        # else:
        #     lat_grid = lat_arr; lon_grid = lon_arr
        # results = []
        # if use_wind:
        #     time_len = ds[u_var].shape[0]
        # elif use_pressure:
        #     time_len = ds[p_var].shape[0]
        # elif times is not None:
        #     time_len = len(times)
        # else:
        #     raise ValueError("Cannot determine timesteps in WRF output")
        # for t_idx in range(time_len):
        #     if use_wind:
        #         try:
        #             u = ds[u_var][t_idx,:,:].values; v = ds[v_var][t_idx,:,:].values
        #         except Exception:
        #             u = ds[u_var].values; v = ds[v_var].values
        #         speed = np.sqrt(np.nan_to_num(u)**2 + np.nan_to_num(v)**2)
        #         max_idx = np.unravel_index(np.nanargmax(speed), speed.shape)
        #         max_wind = float(speed[max_idx])
        #         center_lat = float(lat_grid[max_idx[0], max_idx[1]])
        #         center_lon = float(lon_grid[max_idx[0], max_idx[1]])
        #         results.append({'time_idx': t_idx, 'time': None if times is None else times[t_idx], 'lat': center_lat, 'lon': center_lon, 'max_wind': max_wind})
        #     elif use_pressure:
        #         try:
        #             p = ds[p_var][t_idx,:,:].values
        #         except Exception:
        #             p = ds[p_var].values
        #         min_idx = np.unravel_index(np.nanargmin(p), p.shape)
        #         min_p = float(p[min_idx])
        #         center_lat = float(lat_grid[min_idx[0], min_idx[1]])
        #         center_lon = float(lon_grid[min_idx[0], min_idx[1]])
        #         results.append({'time_idx': t_idx, 'time': None if times is None else times[t_idx], 'lat': center_lat, 'lon': center_lon, 'min_pressure': min_p})
        #     else:
        #         raise ValueError("No suitable variables found for track extraction")
        # ds.close()
        # return results

    # 评估模型输出并与观测对比，返回平均轨迹误差与平均强度误差
    def evaluate(self, wrf_output_path: str) -> Dict[str, Any]:
        print("-------------------------模拟数据整合----------------------------")
        if self.obs is None:   # 加载真实数据
            self.load_observations()
        model_track = self.extract_track_from_wrf(wrf_output_path)
        # result = []
        # for i in range(len(model_track)):
        #     time = self.obs[i]['time']
        #     ob_lat = self.obs[i]['lat']
        #     sim_lat = model_track[i]['lat']
        #     ob_lon = self.obs[i]['lon']
        #     sim_lon = model_track[i]['lon']
        #     distance_err = haversine(ob_lat,ob_lon, sim_lat, sim_lon)
        #     result.append({"time":time, "ob_lat":round(ob_lat, 4), "ob_lon":round(ob_lon, 4),"sim_lat":round(sim_lat, 4), "sim_lon":round(sim_lon, 4), "distance_err":round(distance_err, 4)})

        time = self.obs[0]['time']
        ob_lat = self.obs[0]['lat']
        sim_lat = model_track[0]['lat']
        ob_lon = self.obs[0]['lon']
        sim_lon = model_track[0]['lon']
        distance_err = haversine(ob_lat,ob_lon, sim_lat, sim_lon)
        result = {'time':str(time),'ob_lat_lon':str((round(ob_lat,4),round(ob_lon,4))),'sim_lat_lon':str((round(sim_lat,4),round(sim_lon,4))),'distance_err':str(round(distance_err, 4))}
        for i in range(1, len(model_track)):

            time = self.obs[i]['time']
            ob_lat =  self.obs[i]['lat']
            sim_lat = model_track[i]['lat']
            ob_lon = self.obs[i]['lon']
            sim_lon = model_track[i]['lon']
            distance_err = haversine(ob_lat,ob_lon, sim_lat, sim_lon)

            ob_lat =  round(ob_lat, 4)
            sim_lat = round(sim_lat, 4)
            ob_lon = round(ob_lon, 4)
            sim_lon = round(sim_lon, 4)
            distance_err = round(distance_err, 4)

            result['time'] += ('->' + str(time))
            result['ob_lat_lon'] += ('->' + str((ob_lat,4,ob_lon,4)))
            result['sim_lat_lon'] += ('->' + str((sim_lat,4,sim_lon,4)))
            result['distance_err'] += ('->' + str(distance_err))

        return result
        # mdf = pd.DataFrame(model_track)
        # if 'time' not in mdf.columns or mdf['time'].isnull().all():
        #     mdf['time'] = pd.to_datetime(mdf['time_idx'], unit='m')
        # model_times = pd.to_datetime(mdf['time']).values
        # obs_times = pd.to_datetime(self.obs['time']).values
        # distances = []; wind_diffs = []; pairs = []
        # for i, ot in enumerate(obs_times):
        #     deltas = np.abs(model_times - ot)
        #     argmin = int(np.argmin(deltas))
        #     ml = mdf.iloc[argmin]
        #     mlat = float(ml['lat']); mlon = float(ml['lon'])
        #     olat = float(self.obs.iloc[i]['lat']); olon = float(self.obs.iloc[i]['lon'])
        #     dkm = haversine(olat, olon, mlat, mlon)
        #     distances.append(dkm)
        #     if 'max_wind' in ml and 'wind' in self.obs.columns:
        #         wind_diff = float(self.obs.iloc[i]['wind']) - float(ml['max_wind'])
        #         wind_diffs.append(wind_diff)
        #     pairs.append({'obs_time': str(self.obs.iloc[i]['time']), 'obs_lat': olat, 'obs_lon': olon, 'model_lat': mlat, 'model_lon': mlon, 'distance_km': dkm})
        # mean_track_error_km = float(np.mean(distances)) if distances else None
        # mean_wind_error = float(np.mean(wind_diffs)) if wind_diffs else None
        # return {'success': True, 'mean_track_error_km': mean_track_error_km, 'mean_wind_error': mean_wind_error, 'pairs': pairs}
