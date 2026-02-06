

# in app.py
from notifier import send_fcm, telegram_notify
from severity import severity_score
from shapely.geometry import Point, Polygon  # pip install shapely
@app.route("/admin/broadcast", methods=["POST"])
def admin_broadcast():
    # payload: { "admin_id":"x", "polygon":[[lat,lon],...], "message":"...", "animal":"...", "force":false }
    body = request.json
    poly_coords = body.get("polygon")
    if not poly_coords: return jsonify({"error":"polygon required"}),400
    poly = Polygon([(c[1],c[0]) for c in poly_coords])  # shapely uses (x=lon,y=lat)
    # find users with recent location and inside polygon
    recent_threshold = int(time.time()) - 60*60  # last 60 min
    candidates = users_col.find({"location_ts": {"$gte": recent_threshold}})
    tokens=[]
    alerted=[]
    for u in candidates:
        loc = u.get("location")
        if not loc: continue
        pt = Point(loc["lon"], loc["lat"])
        if poly.contains(pt):
            if u.get("device_token"): tokens.append(u["device_token"])
            alerted.append(u["user_id"])
    res = send_fcm(tokens, "ADMIN BROADCAST", body.get("message","Attention"), data={"type":"admin_broadcast"})
    return jsonify({"ok":True, "alerted_count":len(alerted), "fcm":res})