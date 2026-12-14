"""Prototype reduction of calibrated 1-D height profiles in the R26 machine coordinates."""

from dataclasses import dataclass
from math import atan, degrees, hypot, isfinite
from statistics import median


@dataclass(frozen=True)
class Edges:
    travel_mm: float
    left_mm: float
    right_mm: float


@dataclass(frozen=True)
class Measurement:
    width_mm: float
    center_mm: float
    skew_deg: float
    fold_left_mm: float
    fold_right_mm: float
    samples: int


def extract_edges(travel_mm, grid_mm, height_mm, empty_mm, threshold_mm=1.5):
    """Take a row already resampled on a registered, uniform final X grid.

    Height is positive away from the table. Invalid optical returns are None.
    Width is rejected when a gap between positive returns is >18 mm, or
    the measured exterior does not have confirmed empty returns.
    """
    count = len(grid_mm)
    if count < 10 or len(height_mm) != count or len(empty_mm) != count:
        raise ValueError("Invalid image grid")
    pitch = grid_mm[1] - grid_mm[0]
    if not 0 < pitch <= 1.1 or any(abs(b-a-pitch)>0.001 for a,b in zip(grid_mm,grid_mm[1:])):
        raise ValueError("Expected a calibrated uniform X grid with pitch <=1.1 mm")

    valid = [h is not None and e is not None and isfinite(h) and isfinite(e)
             for h,e in zip(height_mm,empty_mm)]
    occupied = [i for i in range(count) if valid[i] and height_mm[i]-empty_mm[i]>=threshold_mm]
    if not occupied:
        return None

    left, right = occupied[0], occupied[-1]
    margin = max(3, round(6/pitch))
    if left < margin or right >= count-margin:
        return None
    prior = list(range(left-margin,left))
    after = list(range(right+1,right+1+margin))
    if not all(valid[i] for i in prior+after):
        return None
    if any((b-a-1)*pitch>18 for a,b in zip(occupied,occupied[1:])):
        return None
    return Edges(travel_mm,grid_mm[left]-0.5*pitch,grid_mm[right]+0.5*pitch)


def reduce_towel(samples, scan_start_mm, length_mm, machine_center_mm=700,
                 edge_error_mm=8, max_center_error_mm=12, max_step_mm=10):
    """Combine valid middle profiles of one towel, or reject before folding.

    scan_start_mm is the encoder position for the leading edge at this sensor,
    derived from the calibrated offset to the R17 length light barrier.
    """
    if not 400 <= length_mm <= 2200:
        raise ValueError("Length outside setup range")
    start = scan_start_mm + 0.2*length_mm
    end = scan_start_mm + 0.8*length_mm
    positions = {}
    for row in samples:
        if row is not None and start <= row.travel_mm <= end:
            if not (isfinite(row.left_mm) and isfinite(row.right_mm) and row.right_mm>row.left_mm):
                raise ValueError("Invalid edge positions")
            positions[row.travel_mm] = row
    rows = [positions[distance] for distance in sorted(positions)]
    if len(rows) < max(12, int((end-start)/max_step_mm*0.7)):
        raise ValueError("Too few valid profiles")
    if rows[0].travel_mm-start>30 or end-rows[-1].travel_mm>30 or any(
        later.travel_mm-earlier.travel_mm>30 for earlier,later in zip(rows,rows[1:])
    ):
        raise ValueError("Incomplete optical coverage")

    mid = scan_start_mm + 0.5*length_mm
    center = [0.5*(row.left_mm+row.right_mm) for row in rows]
    widths = [row.right_mm-row.left_mm for row in rows]
    k = max(1,len(rows)//5)
    left_d = median(r.travel_mm for r in rows[:k])
    right_d = median(r.travel_mm for r in rows[-k:])
    slope = (median(center[-k:])-median(center[:k]))/(right_d-left_d)
    center_mid = median([x-slope*(row.travel_mm-mid) for x,row in zip(center,rows)])
    cross = median(widths)
    edge_residual = [
        abs(measured-(center_mid+slope*(row.travel_mm-mid)+sign*0.5*cross))
        for row in rows for measured,sign in ((row.left_mm,-1),(row.right_mm,1))
    ]
    edge_residual.sort()
    if edge_residual[round(0.9*(len(edge_residual)-1))] > edge_error_mm:
        raise ValueError("Unstable edges")
    # Fold templates are parallel to Y, so reject gross skew instead of correcting width alone.
    projection_error = abs(center_mid-machine_center_mm)+abs(slope)*length_mm/2
    if projection_error>max_center_error_mm:
        raise ValueError("Recenter or straighten towel")
    width = cross/hypot(1,slope)
    if not 460 <= width <= 1040:
        raise ValueError("Width outside setup range")
    return Measurement(width,center_mid,degrees(atan(slope)),center_mid-width/6,
                       center_mid+width/6,len(rows))
