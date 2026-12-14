import json
import math
from typing import List, Tuple, Dict, Any

SQRT3 = math.sqrt(3.0)
INV_SQRT3=1.0/SQRT3

class Hexagonal:
    def __init__(self, side,stage_error):
        self.a=float(side)
        self.e = float(stage_error)
        if self.e < 0 or self.e >= self.a / 4.0:
            raise ValueError(f"Invalid stage_error {self.e} for side {self.a}")
        self.a_safe = self.a - 2.0 * self.e * INV_SQRT3
        self.dx = 1.5 * self.a_safe
        self.dy = SQRT3 * self.a_safe
        self.half_dy = 0.5 * self.dy

    def grid_to_cen(self,col,row):
        cx=col*self.dx
        cy=row*self.dy+(self.half_dy if (col & 1) else 0.0)
        return cx, cy
    def hex_inter_rect(self,cx,cy,rx1,ry1,rx2,ry2):
        a_s = self.a_safe
        half_h = self.half_dy
        eps = 1e-9 * a_s
        if (cx+a_s<=rx1+eps or cx-a_s>=rx2-eps or cy+half_h<=ry1+eps or cy-half_h>=ry2-eps):
            return False
        x1, x2 = rx1 - cx, rx2 - cx
        y1, y2 = ry1 - cy, ry2 - cy
        k = SQRT3 * 0.5

        if k * x2 + 0.5 * y2 <= -half_h + eps or k * x1 + 0.5 * y1 >= half_h - eps:
            return False
        if k * x2 - 0.5 * y1 <= -half_h + eps or k * x1 - 0.5 * y2 >= half_h - eps:
            return False
        return True

    def solve_care_areas(self, care_areas):
        selected_hexes = set()
        a_s = self.a_safe

        for rect in care_areas:
            x, y, w, h = float(rect[0]), float(rect[1]), float(rect[2]), float(rect[3])
            if w <= 0 or h <= 0:
                continue

            rx1, ry1 = x, y
            rx2, ry2 = x + w, y + h
            col_min = math.floor((rx1 - a_s) / self.dx)
            col_max = math.ceil((rx2 + a_s) / self.dx)

            for col in range(col_min, col_max + 1):
                y_offset = self.half_dy if (col & 1) else 0.0
                row_min = math.floor((ry1 - self.half_dy - y_offset) / self.dy)
                row_max = math.ceil((ry2 + self.half_dy - y_offset) / self.dy)

                for row in range(row_min, row_max + 1):
                    if (col, row) in selected_hexes:
                        continue
                    cx, cy = self.grid_to_cen(col, row)
                    if self.hex_inter_rect(cx, cy, rx1, ry1, rx2, ry2):
                        selected_hexes.add((col, row))

        result = []
        for col, row in sorted(selected_hexes):
            cx, cy = self.grid_to_cen(col, row)
            result.append([round(cx, 6), round(cy, 6)])

        return result


def solve_all(testcases):
    outputs = []
    for case in testcases:
        solver = Hexagonal(side=case["side"],stage_error=case.get("stage_error", 0.0))
        shots = solver.solve_care_areas(case["care_areas"])
        outputs.append(shots)
    return outputs


if __name__ == "__main__":
    with open("Milestone2_input.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    solution = solve_all(data)

    with open("output1.json", "w", encoding="utf-8") as f:
        json.dump(solution, f, indent=2)