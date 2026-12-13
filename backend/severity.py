import cv2, numpy as np # type: ignore

def estimate(img):
    bgr = cv2.cvtColor(np.array(img.convert("RGB")), cv2.COLOR_RGB2BGR)
    h0, w0 = bgr.shape[:2]; sc = 320.0 / max(h0, w0)
    bgr = cv2.resize(bgr, (max(1, int(w0 * sc)), max(1, int(h0 * sc))), interpolation=cv2.INTER_AREA)
    h, s, v = cv2.split(cv2.cvtColor(cv2.GaussianBlur(bgr, (5, 5), 0), cv2.COLOR_BGR2HSV))
    coloured = ((s > 35) & (v > 35)).astype(np.uint8) * 255
    coloured = cv2.morphologyEx(coloured, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cnts, _ = cv2.findContours(coloured, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts: return None
    leaf = np.zeros_like(coloured)
    cv2.drawContours(leaf, [max(cnts, key=cv2.contourArea)], -1, 255, thickness=-1)
    leaf = leaf > 0; area = int(leaf.sum())
    if area < 0.05 * leaf.size: return None
    healthy = (h >= 33) & (h <= 90) & (s >= 40) & (v >= 50)
    lesion = cv2.morphologyEx((leaf & ~healthy).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    pct = round(100.0 * int(lesion.sum()) / area, 1)
    band = "minimal" if pct < 5 else "low" if pct < 20 else "moderate" if pct < 50 else "high"
    return {"percent": pct, "band": band, "method": "Leaf outline + colour heuristic (not ML)"}