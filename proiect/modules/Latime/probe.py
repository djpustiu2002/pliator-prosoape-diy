"""Reproduce synthetic profile tests without hardware or third-party packages."""

from dataclasses import asdict
from math import radians, tan
from pathlib import Path
import json

from masoara import extract_edges, reduce_towel


def synthetic(width, length, center=700, tilt_deg=0, thickness=3, blank=None):
    grid = list(range(150,1251))
    empty = [
        914.35 if any(start<=x<=start+95 for start in range(153,1153,111)) else 910.0
        for x in grid
    ]
    slope = tan(radians(tilt_deg))
    rows = []
    for travel in range(0,length+1,10):
        local_center = center + slope*(travel-length/2)
        height = [
            914.35+thickness+(0.1 if (x+travel)%2 else -0.1)
            if abs(x-local_center)<=width/2 else base
            for x,base in zip(grid,empty)
        ]
        if blank:
            a,b=blank
            height[a:b]=[None]*(b-a)
        rows.append(extract_edges(travel,grid,height,empty))
    return rows


def main():
    cases = {}
    for width,length in ((500,900),(700,1400),(900,1800),(1000,2000)):
        result = reduce_towel(synthetic(width,length),0,length)
        assert abs(result.width_mm-width)<=1.1
        assert abs(result.center_mm-700)<0.2
        cases[f"{width}×{length}"] = asdict(result)
    extra = reduce_towel(synthetic(500,900,center=704,tilt_deg=0.4,blank=(530,544)),0,900)
    assert abs(extra.width_mm-500)<1.1 and abs(extra.center_mm-704)<0.6
    cases["decalaj mic și gol optic interior 14 mm"] = asdict(extra)

    for label, kwargs in (
        ("decalaj lateral 22 mm",{"center":722}),
        ("rotație 2,5°",{"tilt_deg":2.5}),
        ("gol optic larg la interior",{"blank":(420,570)}),
        ("margine stângă fără date",{"blank":(287,315)}),
    ):
        try:
            reduce_towel(synthetic(500,900,**kwargs),0,900)
        except ValueError as exc:
            cases[label] = {"refuz":str(exc)}
        else:
            raise AssertionError(f"acceptare nedorită: {label}")
    path = Path(__file__).with_name("Audit_profile_sintetice.json")
    path.write_text(json.dumps(cases,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"{len(cases)} probe sintetice verificate")


if __name__ == "__main__":
    main()
