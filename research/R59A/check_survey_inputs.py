"""Preflight a site-data JSON file before preparing a hydraulic model.

Checks completeness and basic consistency only. It cannot verify field evidence,
vertical transformations, hydraulic suitability or engineering approval.
"""
import argparse
import json
import math
from pathlib import Path


def number(v):
    return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)


def check(data):
    errors = []
    def require_text(obj,key,path):
        if not isinstance(obj.get(key),str) or not obj[key].strip():
            errors.append(f"{path}.{key}: supply a reference or description")
    def require_number(obj,key,path,positive=False):
        value = obj.get(key)
        if not number(value) or (positive and value <= 0):
            errors.append(f"{path}.{key}: supply a finite" + (" positive" if positive else "") + " number")
            return None
        return value

    if not isinstance(data,dict):
        return ["Input must be a JSON object"]
    if data.get("units") != "SI":
        errors.append("units: expected SI")
    control = data.get("control") or {}
    if not isinstance(control,dict):
        return errors + ["control: expected an object"]
    for key in ("horizontal_crs","vertical_datum","benchmark_id","survey_reference"):
        require_text(control,key,"control")
    require_number(control,"benchmark_elevation_m","control")
    flow = data.get("flow") or {}
    if not isinstance(flow,dict):
        errors.append("flow: expected an object")
        flow = {}
    require_number(flow,"discharge_m3s","flow",True)
    for key in ("discharge_source","boundary_type","boundary_source"):
        require_text(flow,key,"flow")
    if flow.get("boundary_type") == "known_stage":
        require_number(flow,"downstream_stage_m","flow")
        require_text(flow,"stage_vertical_datum","flow")
        if flow.get("stage_vertical_datum") != control.get("vertical_datum"):
            errors.append("flow.stage_vertical_datum: reconcile to the survey datum first")
    elif flow.get("boundary_type") == "normal_depth":
        require_number(flow,"energy_slope","flow",True)
        require_text(flow,"slope_source","flow")
    else:
        errors.append("flow.boundary_type: use known_stage or normal_depth after review")
    structure = data.get("structure") or {}
    if not isinstance(structure,dict):
        errors.append("structure: expected an object")
        structure = {}
    require_number(structure,"clear_opening_m","structure",True)
    require_number(structure,"low_chord_elevation_m","structure")
    require_text(structure,"survey_reference","structure")
    require_text(structure,"vertical_datum","structure")
    if structure.get("vertical_datum") != control.get("vertical_datum"):
        errors.append("structure.vertical_datum: reconcile to the survey datum first")

    sections = data.get("sections")
    if not isinstance(sections,list) or len(sections)<2:
        errors.append("sections: supply at least two surveyed sections; assess spacing separately")
        sections = sections if isinstance(sections,list) else []
    previous = None
    for i,s in enumerate(sections):
        path = f"sections[{i}]"
        if not isinstance(s,dict):
            errors.append(path + ": expected an object")
            continue
        rs = require_number(s,"river_station_m",path)
        if rs is not None and previous is not None and rs >= previous:
            errors.append(path + ": river stations must decrease downstream")
        if rs is not None:
            previous = rs
        require_text(s,"survey_reference",path)
        require_number(s,"manning_n",path,True)
        left = require_number(s,"left_bank_m",path)
        right = require_number(s,"right_bank_m",path)
        points = s.get("station_elevation")
        if (not isinstance(points,list) or len(points)<3 or
            any(not isinstance(p,list) or len(p)!=2 or not all(number(v) for v in p)
                for p in points)):
            errors.append(path + ": supply at least three finite [station, elevation] pairs")
            continue
        x = [p[0] for p in points]
        if any(b<a for a,b in zip(x,x[1:])) or x[-1]<=x[0]:
            errors.append(path + ": lateral stations must be nondecreasing with positive span")
        if left is not None and right is not None and not (x[0]<=left<right<=x[-1]):
            errors.append(path + ": bank stations must be ordered within the section")
    return errors


def main():
    p = argparse.ArgumentParser()
    p.add_argument("input",type=Path)
    args = p.parse_args()
    try:
        errors = check(json.loads(args.input.read_text(encoding="utf-8-sig")))
    except (OSError,ValueError,TypeError) as e:
        errors = [str(e)]
    print(json.dumps({"status":"incomplete" if errors else "ready_for_engineering_review",
                      "errors":errors,
                      "design_approval":False},indent=2))
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()
