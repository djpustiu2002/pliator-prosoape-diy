"""Find positive-volume intersections between groups of CAD solids."""

import numpy as np


def checks(a, b, volumes):
    entries = []
    candidates = 0
    for ia, (left, lc, lbound) in enumerate(volumes[a],1):
        for ib, (right, rc, rbound) in enumerate(volumes[b],1):
            common_low = np.maximum(lbound[:3],rbound[:3])
            common_high = np.minimum(lbound[3:],rbound[3:])
            if any(common_high - common_low <= 0.01):
                continue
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
