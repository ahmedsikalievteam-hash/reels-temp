import cv2, numpy as np, sys
for s in [int(x) for x in sys.argv[1].split(',')]:
    b = cv2.imread(f'bg{s:02d}.png'); h = cv2.imread(f'hole{s:02d}.png', 0)
    h = cv2.dilate(h, np.ones((5, 5), np.uint8))
    # FSR works at reduced size for speed, then upscale only the filled area
    sm = cv2.resize(b, (360, 640), interpolation=cv2.INTER_AREA); hm = cv2.resize(h, (360, 640)) > 0
    out = np.zeros_like(sm)
    cv2.xphoto.inpaint(sm, (~hm).astype(np.uint8) * 255, out, cv2.xphoto.INPAINT_FSR_FAST)
    up = cv2.resize(out, (720, 1280), interpolation=cv2.INTER_CUBIC)
    f = np.where(h[..., None] > 0, up, b)
    cv2.imwrite(f'bgx{s:02d}.png', f); print(s, flush=True)
