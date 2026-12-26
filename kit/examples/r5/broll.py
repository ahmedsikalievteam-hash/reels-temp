# extract the original stairs video (full-screen part of the reference), remove the reference author's IG watermark (LaMa),
# and cover the man's bare thighs/knees (aurat) with a soft mosaic, per the rules
import cv2, numpy as np, torch, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
lama = torch.jit.load('/home/claude/models/big-lama.pt', map_location='cpu'); lama.eval(); torch.set_num_threads(2)
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="/tmp/seg.tflite"), running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
cap = cv2.VideoCapture('ref.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES, 71)  # 2.37s
out = cv2.VideoWriter('broll_clean.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 30, (720, 1280))
WX0, WY0, WX1, WY1 = 440, 296, 720, 456
for i in range(122):
    ok, f = cap.read()
    if not ok: break
    rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    # watermark
    crop = rgb[WY0:WY1, WX0:WX1]
    g = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY)
    m = np.zeros(crop.shape[:2], np.uint8)
    m[384 - WY0:446 - WY0, 470 - WX0:716 - WX0] = 1   # «@AMELIAGONZAMONTE» + «CALIDAD · Beautiful Life»
    m[318 - WY0:370 - WX0 + WX0 - WY0 + WY0, 614 - WX0:668 - WX0] = 1  # IG icon
    it = torch.from_numpy(crop).permute(2, 0, 1)[None].float() / 255
    mt = torch.from_numpy(m.astype(np.float32))[None, None]
    with torch.no_grad(): o = lama(it, mt)
    o = (o[0].permute(1, 2, 0).numpy() * 255).clip(0, 255).astype(np.uint8)[:crop.shape[0], :crop.shape[1]]
    rgb[WY0:WY1, WX0:WX1] = np.where(m[..., None] > 0, o, crop)
    # aurat: lower body of the person (below ~55% of his mask height) -> mosaic
    r = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(i * 1000 / 30))
    pm = (1 - r.confidence_masks[0].numpy_view()[..., 0]) > 0.5
    skin = r.confidence_masks[2].numpy_view()[..., 0] > 0.4   # body-skin class only (legs), not clothes
    ys, xs = np.where(pm)
    if len(ys) > 500:
        y0, y1 = ys.min(), ys.max(); cut = int(y0 + 0.50 * (y1 - y0))
        clothes = r.confidence_masks[4].numpy_view()[..., 0] > 0.4
        cy = np.where(clothes.any(1))[0]
        line = int(np.percentile(np.where(clothes)[0], 92)) if clothes.sum() > 300 else cut   # ~ bottom of the shorts
        lowx = np.where(clothes[max(0, line - 40):line + 1].any(0))[0]
        legs = pm & ~clothes; legs[:line - 10] = False
        if len(lowx):  # only under the shorts, not arms off to the side
            band = np.zeros_like(legs); band[:, max(0, lowx.min() - 25):lowx.max() + 25] = True; legs &= band
        legs = cv2.dilate(legs.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
        mos = cv2.resize(cv2.resize(rgb, (720 // 18, 1280 // 18)), (720, 1280), interpolation=cv2.INTER_NEAREST)
        mos = cv2.GaussianBlur(mos, (0, 0), 3)
        rgb = np.where(legs[..., None], mos, rgb)
    out.write(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
out.release(); print('ok', i)
import os; os._exit(0)
