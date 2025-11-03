import pandas as pd
import os

def load_observations():
    df = pd.read_csv('data/best_track.csv')
    time = []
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
        
    df = {"time":time, "lat":lat, "lon":lon}
    df = pd.DataFrame(df)
    print(df)




if __name__ == "__main__":
      load_observations()