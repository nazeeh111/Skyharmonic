"""Prepare a local cartographic backdrop. No third-party map calls in the UI."""
from pathlib import Path
import csv,json
from hashlib import sha256

ROOT=Path(__file__).resolve().parents[1]
F=ROOT/".local/sources"
OUT=ROOT/"web/assets"

def features(key):
    return json.loads((F/(key+".geojson")).read_bytes())["features"]

def short(pts):
    return [[round(p[0],4),round(p[1],4)] for p in pts]

def box(pts):
    xs,ys=zip(*pts)
    return [min(xs),min(ys),max(xs),max(ys)]

def polys(name):
    for f in features(name):
        g=f["geometry"]
        for rings in [g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]:
            pts=short(rings[0])
            yield [box(pts),pts,*[short(inner) for inner in rings[1:]]]

def lines(name):
    for f in features(name):
        g=f["geometry"]
        for line in [g["coordinates"]] if g["type"]=="LineString" else g["coordinates"]:
            pts=short(line)
            yield [box(pts),pts]


def store(name,obj):
    (OUT/name).write_text(json.dumps(obj,separators=(',',':'),ensure_ascii=False))

if __name__=="__main__":
    cities=[]
    for f in features("ne_10m_populated_places_simple"):
        p=f['properties']
        cities.append([p['name'],p['adm0name'],*short([f["geometry"]["coordinates"]])[0],p['pop_max'] or 0])
    cities.sort(key=lambda x:-x[4])
    airports=[]
    for p in csv.DictReader((F/'airports.csv').open()):
        if p['type'] not in ('large_airport','medium_airport','small_airport') or not p['iata_code'] or p['scheduled_service']!='yes':continue
        airports.append([p['iata_code'],p['icao_code'],p['name'],p['municipality'],p['iso_country'],
                         round(float(p['longitude_deg']),4),round(float(p['latitude_deg']),4),p['type']=='large_airport'])
    airports.sort(key=lambda x:(not x[-1],x[0]))
    store('atlas.json',dict(land=list(polys("land")),lakes=list(polys("lakes")),cities=cities,
          urban=list(polys("ne_50m_urban_areas")),rivers=list(lines("ne_50m_rivers_lake_centerlines")),
          states=list(lines("ne_50m_admin_1_states_provinces_lines"))))
    store('airports.json',airports)
    print(len(cities),len(airports))
    print({f.name:sha256(f.read_bytes()).hexdigest() for f in [
        F/'airports.csv', F/'land.geojson',F/'lakes.geojson',F/'PublicSans.ttf',*sorted(F.glob('ne_*.geojson'))]})
