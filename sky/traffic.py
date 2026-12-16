"""One unit contract for the globe-history archive and the live readsb API.

Seconds UTC, decimal degrees, pressure altitude in feet, knots and true track
in degrees. No ownership fields or receiver identifiers are retained.
"""
from __future__ import annotations

import bisect
import math
import re
from dataclasses import dataclass
from typing import NamedTuple

# Restrict the explorer to identifiable airline services. Do not infer
# civilian status from a blank military bit or an unclassified airframe.
AIRLINES = frozenset("""
AAL ACA AFR AIC AIZ ALK ANA ANZ ASA ASL AUA AVA AWE AZA AZU BAW BEL BER BTI
CCA CES CHH CKS CMP CPA CSN CTN DAL DKH DLH EDV EIN ELY ENY ETD ETH EVA EWG
EZY EJU EZS FDX FFT FIN FJI FLE GFA GIA GLO HAL HDA HVN IBE IBS IGO IAW IRA
ITY JAL JAT JBU JJA JST JZA KAL KLM KQA LAN LNI LOT MAS NKS NWA OMA PAL PGT
PIA QFA QTR RAM RJA RPA RYR SAS SIA SKW SVA SWA SWR TAM TAP THA THY TSC UAL
UAE UPS VIR VOI VLG VOZ WJA WZZ WUK WMT WSW AEE ADR AAR ABL ABX AEW AFE APL
ARG ASQ ATN AWC AZG BEE BWA CAL CEB CFE CHK CLH CLX CMB CXA CCA CKK CQN CYP
DAT DCM EIN EJA ENA EXS FBU FDY FHY FIN FJI GJS GTI HKE HKR IBK ICE JAI JIN
JSA JTA KAP KLC KLM KZR LAV LPE LRC LXG LXP MDA MEA MMO NAX NOZ NSZ OAL OHY
OMN OWA PAC PDY PDT PIA PSC PUE QLK QXE RBA REX RJA ROU SAR SCX SDM SEJ SFX
SIA SJC SKY SLI SND SOL SWG SWI SYR TAY TFL TGW THT TUI TVF UBT UCA UEA UTA
VDA VIV VJC VJT VNE VRD VTM WEN WIF WMT XAX XTH YVJ ZAA EIN TXW JIA GJS AWI
FIA ASI ISK BEL HOP BCS CAO GWI ELY BOX EZY RUK RYS MAY IAD AXM AAV MXD BTK
SJI CQH KNE FDB ABY SYX UAL ASH THY ATG ADB CXT MXY VXP JIA QTR WFL REU SEY
APK NOS WVL DLA SXS TUI TOM TRA LGL AZA ACA ROU LDA SAA KLM GEC PAC CFG TSI
""".split()) - {"CMB","EJA","VJT","ADB","VDA","OMN","DCM"}
AIRLINERS = re.compile(
    r"^(A(20[1N]|21[NF]|3(0[B0]|1[089]|1[9N]|2[01N]|3[02389]|4[2356]|5[9K]|88)|1[89]N|2[01]N|22[013])"
    r"|B(7(0[78]|1[27]|2[27]|3[3456789M]|4[3478]|5[237]|6[234]|7[2378LWFX]|8[89X])|3[89]M|3XM|3JM|CS[13])"
    r"|E(1[79][05]|7[05][LS]|[19][79][25]|29[05]|35L|45X|14[05]|145|135)|CRJ[1279X]|DH8[ABCD]|AT[47][2356]|F(70|100)|SU95|C919|BCS[13]|MD(1[01]|8[0-9]|90))$"
)
MODES = ("adsb_icao", "adsb_icao_nt", "adsr_icao", "mlat", "tisb_icao")
MODE_LABEL = ("ADS-B", "ADS-B NT", "ADS-R", "MLAT", "TIS-B")
MAX_GAP = 45.0


class Point(NamedTuple):
    t: float
    lat: float
    lon: float
    ft: int | None
    kt: float | None
    deg: float | None
    mode: int
    geo: int | None
    ground: bool


@dataclass(frozen=True)
class Airframe:
    hex: str
    reg: str
    model: str
    name: str


def text_field(value, length=16):
    return re.sub(r"[^ A-Z0-9./()+-]", "", str(value or "").strip().upper())[:length]


def airframe(raw):
    code = text_field(raw.get("icao") or raw.get("hex"))
    model = text_field(raw.get("t"), 6)
    # Match against the original address too. Non-ICAO '~' addresses must
    # never become ordinary addresses through punctuation stripping.
    addr = str(raw.get("icao") or raw.get("hex") or "").strip().upper()
    if (not re.fullmatch(r"[0-9A-F]{6}", addr) or code in ("000000", "FFFFFF")
            or raw.get("dbFlags") != 0 or not AIRLINERS.fullmatch(model)):
        return None
    return Airframe(code, text_field(raw.get("r")), model, text_field(raw.get("desc"), 64))


def service(flight):
    f = str(flight or "").strip().upper()
    return f if f[:3] in AIRLINES and re.fullmatch("[A-Z]{3}[0-9][A-Z0-9]{0,4}", f) else ""


def number(n, lo, hi):
    return n if type(n) in (int, float) and lo <= n <= hi else None


def point(t, lat, lon, alt, speed, angle, source, geometric=None):
    if (source not in MODES or number(t, 0, 4_102_444_800) is None
            or number(lat, -90, 90) is None or number(lon, -180, 180) is None):
        return None
    ft = number(alt, -2500, 80000)
    geo = number(geometric, -2500, 85000)
    return Point(t, lat, lon, round(ft) if ft is not None else None,
                 number(speed, 0, 800), number(angle, 0, 360), MODES.index(source),
                 round(geo) if geo is not None else None, alt == "ground")


def traces(raw):
    """Emit callsign segments without inventing an identity before it appears."""
    air = airframe(raw)
    base = raw.get("timestamp")
    if air is None or number(base, 0, 4102444800) is None:
        return
    call, last_tag, segment = "", -1e12, []
    for row in raw["trace"]:
        if len(row) < 10 or not isinstance(row[0], (float,int)):
            continue
        t = base + row[0]
        extra = row[8] if isinstance(row[8], dict) else {}
        new = service(extra.get("flight")) if "flight" in extra else call
        if new != call or t - last_tag > 600 or (segment and t - segment[-1].t > 1200):
            if segment:
                yield air, call, segment
            segment = []
            call = service(extra.get("flight"))
        if "flight" in extra:
            last_tag = t
        if not call:
            continue
        p = point(t,*row[1:6],row[9],row[10] if len(row)>10 else extra.get("alt_geom"))
        if p and (not segment or p.t > segment[-1].t):
            segment.append(p)
    if segment:
        yield air, call, segment


def delta_lon(x):
    return (x + 180) % 360 - 180


def continuous(a, b):
    dt = b.t - a.t
    if not 0 < dt <= MAX_GAP or a.ground != b.ground:
        return False
    dx = delta_lon(b.lon-a.lon) * math.cos(math.radians((a.lat+b.lat)*0.5))
    return math.hypot(dx, b.lat-a.lat) * 111200 <= 450*dt + 250


def sample(points, t):
    """Only bounded interpolation. Return the support interval with the point."""
    i = bisect.bisect_left(points, t, key=lambda p: p.t)
    if i < len(points) and points[i].t == t:
        return points[i], (t, t)
    if i == 0 or i == len(points):
        return None
    a, b = points[i-1:i+1]
    if not continuous(a,b):
        return None
    w = (t-a.t)/(b.t-a.t)
    def blend(x,y,angle=False):
        if x is None or y is None:
            return None
        return (x+w*delta_lon(y-x))%360 if angle else x+w*(y-x)
    return Point(t, blend(a.lat,b.lat), delta_lon(a.lon + w*delta_lon(b.lon-a.lon)),
                 blend(a.ft,b.ft),blend(a.kt,b.kt),blend(a.deg,b.deg,True),
                 a.mode if a.mode==b.mode else -1,blend(a.geo,b.geo),a.ground), (a.t,b.t)


def parse_live(payload):
    """Normalize a readsb response and retain the position clock, not just contact."""
    now = payload.get("now")
    if number(now, 1e12, 4.1e12) is not None:
        now /= 1000
    if number(now, 1e9, 4.1e9) is None or not isinstance(payload.get("ac"), list):
        raise ValueError("Expected an adsb.lol snapshot with an observation time.")
    records = []
    for obj in payload["ac"]:
        if not isinstance(obj, dict):
            continue
        # The live serializer omits dbFlags when zero. A positive match
        # still requires both an airline flight identifier and a listed type.
        air = airframe({"dbFlags": 0, **obj})
        call = service(obj.get("flight"))
        age = number(obj.get("seen_pos"), 0, 90)
        if not air or not call or age is None:
            continue
        p = point(now-age, obj.get("lat"),obj.get("lon"),obj.get("alt_baro"),
                  obj.get("gs"),obj.get("track"),obj.get("type"),obj.get("alt_geom"))
        if p is not None:
            records.append((air,call,p))
    return now, records
