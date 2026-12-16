"""An unambiguously simulated lesson for a clean offline installation."""
import math
import random
from .traffic import Airframe, Point
from .archive import write_index

EPOCH=1767225600+16*3600
SITES=[(-74,40.7),(-0.4,51.5),(4.76,52.3),(-122.4,37.7),(139.8,35.6),(55.4,25.25),
       (103.99,1.35),(151.2,-33.9),(-46.5,-23.5),(28.2,-26.13),(-87.9,41.9)]

def tracks():
    rng=random.Random(20261215)
    for z,(x,y) in enumerate(SITES):
        for i in range(64 if not z else 16):
            key=100*z+i
            model,description=rng.choice([("A320","AIRBUS A320"),("B738","BOEING 737-800"),("E75L","EMBRAER E175")])
            bearing=rng.choice([52,72,223,256,339,167])+rng.uniform(-14,14)
            speed=rng.randint(250,450)
            flight=f"SIM{key+101}"
            air=Airframe(f"X{key:05d}",f"DEMO-{key+1:03d}",model,description)
            cx=x+rng.uniform(-6,6)
            cy=y+rng.uniform(-3,3)
            h=rng.randrange(12000,38000,1000)
            points=[]
            for j in range(0,1801,10):
                if i%5==0 and 1020<j<1130:
                    continue
                s=(j-900)*speed*.514444/111200
                direction=math.radians(bearing)
                lon=cx+s*math.sin(direction)/math.cos(math.radians(cy))
                lat=cy+s*math.cos(direction)
                points.append(Point(EPOCH+j,lat,lon,round(h+1200*math.sin(j/380)),speed,bearing,0,None,False))
            yield air,flight,points

def build(path):
    return write_index(path,tracks(),{"kind":"demo","provider":"Simulation","release":"Offline example",
                                      "license":"Synthetic data","member_limit":None})
