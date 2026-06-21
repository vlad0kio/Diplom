# -*- coding: utf-8 -*-
import cv2
import numpy as np
from pathlib import Path

img_path = Path(__file__).resolve().parent / 'tele_ref.png'
out_path = Path(r'C:\Users\Владислав Уланович\Desktop\telecaster_34x47.svg')

TARGET_W, TARGET_H = 340, 470

img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
_, bw = cv2.threshold(img, 200, 255, cv2.THRESH_BINARY_INV)
contours, _ = cv2.findContours(bw, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
contour = max(contours, key=cv2.contourArea)

x, y, w, h = cv2.boundingRect(contour)
sx, sy = TARGET_W / w, TARGET_H / h

best_eps = 1.0
best = None
for eps in np.arange(0.4, 3.0, 0.1):
    approx = cv2.approxPolyDP(contour, eps, True).reshape(-1, 2).astype(float)
    if 80 <= len(approx) <= 220:
        best_eps = eps
        best = approx
        break
if best is None:
    best = cv2.approxPolyDP(contour, 1.2, True).reshape(-1, 2).astype(float)

best[:, 0] = (best[:, 0] - x) * sx
best[:, 1] = (best[:, 1] - y) * sy

# Smooth tiny steps into cubic segments every N points
def path_from_points(pts):
    parts = [f'M {pts[0,0]:.2f} {pts[0,1]:.2f}']
    for i in range(1, len(pts)):
        parts.append(f'L {pts[i,0]:.2f} {pts[i,1]:.2f}')
    parts.append('Z')
    return ' '.join(parts)

path_d = path_from_points(best)

svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TARGET_W} {TARGET_H}" width="{TARGET_W}mm" height="{TARGET_H}mm">
  <title>Telecaster 34x47 cm</title>
  <path id="tele-body" fill="none" stroke="#000000" stroke-width="1.8" d="{path_d}"/>
</svg>
'''
out_path.write_text(svg, encoding='utf-8')
print(f'Saved: {out_path}')
print(f'Points: {len(best)}, eps: {best_eps}, source bbox: {w}x{h}')
