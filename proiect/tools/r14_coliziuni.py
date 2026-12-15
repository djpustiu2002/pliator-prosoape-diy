"""Find positive-volume intersections between groups of CAD solids."""

import numpy as np


def checks(a, b, volumes):
    entries = []
    candidates = 0
    if not volumes[a] or not volumes[b]:
        return {"perechi_candidate":0, "intersectii":[]}
    bounds_b = np.stack([v[2] for v in volumes[b]])
    for ia, (left, lc, lbound) in enumerate(volumes[a],1):
        widths = np.minimum(lbound[3:],bounds_b[:,3:]) - np.maximum(lbound[:3],bounds_b[:,:3])
        for pos in np.flatnonzero((widths > 0.01).all(axis=1)):
            ib = int(pos) + 1
            right,rc,rbound = volumes[b][pos]
            candidates += 1
            same_volume = left ^ right
            if same_volume.is_empty():
                continue
            ov = same_volume.volume()
            if ov > 0.5:
                bounds=[round(float(v),2) for v in same_volume.bounding_box()]
                entries.append({"corpuri":[ia,ib],"culori":[lc,rc],"mm3":round(float(ov),2),
                                "intersectie_XYZ_min_max_mm":bounds})
    return {"perechi_candidate":candidates, "intersectii":entries}
