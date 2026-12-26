import cv2, numpy as np
def detect(f):
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gx = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)); gy = np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))
    # vertical edges: long runs of strong gx in the same column
    best = None
    ys0, ys1 = 520, 1270
    col = (gx[ys0:ys1] > 40).astype(np.float32)
    # column score = longest vertical run
    runs = np.zeros(720)
    for x in range(120, 640):
        c = col[:, x]; m = 0; cur = 0
        for v in c:
            cur = cur + 1 if v else 0; m = max(m, cur)
        runs[x] = m
    cand = [x for x in range(120, 640) if runs[x] > 160]
    if len(cand) < 2: return None
    xl, xr = min(cand), max(cand)
    if xr - xl < 120: return None
    row = (gy[:, xl + 5:xr - 5] > 40).mean(1)
    hs = [y for y in range(500, 1279) if row[y] > 0.6]
    yt = min(hs) if hs else 0
    yb = max(hs) if hs else 1279
    return xl, yt, xr, yb
if __name__ == "__main__":
    cap = cv2.VideoCapture('ref.mp4')
    for t in [0.5, 11.5, 24, 27, 30, 38.5, 40.5, 42.5, 45.5, 47.5]:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read(); print(t, detect(f))
