# severity.py
def severity_score(animal, distance_km, confidence, time_of_day_hour):
    base = {"elephant":9, "tiger":10, "boar":6, "deer":2}.get(animal.lower(),5)
    # closer increases score, higher confidence increases, night increases
    dist_factor = max(0, (2.0 - distance_km) / 2.0)  # 0..1 for up to 2km
    conf_factor = min(1.0, confidence)
    time_factor = 1.2 if (time_of_day_hour < 6 or time_of_day_hour > 18) else 1.0
    score = base * (0.5 + 0.5*dist_factor) * (0.5 + 0.5*conf_factor) * time_factor
    return round(score, 2)  # 0..~12

