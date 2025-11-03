from agents import Evaluator

def main():
    eva = Evaluator('data/best_track.csv')
    eva.extract_track_from_wrf()