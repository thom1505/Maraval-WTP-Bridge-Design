"""Sampled simple-span strength moment envelope for the inherited trial section."""
import csv
import importlib.util
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent


def load_module(path):
    spec=importlib.util.spec_from_file_location("r09",path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def factored_moment(span,x,live,share):
    if not all(math.isfinite(v) for v in (span,x,live,share)):
        raise ValueError("Finite inputs required")
    if span<=0 or not 0<=x<=span or live<0 or not 0<=share<=1:
        raise ValueError("Invalid span, station, live moment or share")
    # R32 trial DC = girder + wet slab + barrier; DW = surfacing.
    uniform=1.25*(11.25+5.76+2.0)+1.5*2.07
    return uniform*x*(span-x)/2 + 1.75*share*live


def calculate():
    r09=load_module(HERE.parent/"R22"/"revisions"/"R09"/"hl93_screen.py")
    with (HERE.parent/"R41"/"lrfd_trial_checks.csv").open(newline="",encoding="utf-8-sig") as f:
        cases=list(csv.DictReader(f))
    if len(cases)!=9:
        raise ValueError("Expected nine R41 cases")
    result=[]
    for row in cases:
        span=float(row["span_m"]);share=float(row["assumed_live_share"])
        resistance=float(row["phi_Mn_kNm"])
        if resistance<=0:
            raise ValueError("Invalid trial resistance")
        samples=[]
        for i in range(201):
            x=span*i/200
            live=r09.envelope_at(span,x,"moment")["live_with_IM_and_MP"]
            samples.append((factored_moment(span,x,live,share),x))
        peak,x=max(samples)
        mid=samples[100][0]
        result.append(dict(span_m=span,assumed_live_share=share,
            sampled_peak_Mu_kNm=peak,peak_station_m=x,midspan_Mu_kNm=mid,
            trial_phi_Mn_kNm=resistance,sampled_peak_ratio=peak/resistance,
            sampled_peak_minus_midspan_kNm=peak-mid))
    return result


def main():
    rows=calculate()
    with (HERE/"moment_envelope.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(f"Wrote {len(rows)} sampled moment summaries")


if __name__=="__main__":
    main()
