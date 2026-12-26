import mediapipe as mp, cv2, numpy as np
from mediapipe.tasks.python import vision, BaseOptions
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="/tmp/seg.tflite"), running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
cap = cv2.VideoCapture('raw.mp4'); n=int(cap.get(7))
out = np.lib.format.open_memmap('raw_masks.npy', mode='w+', dtype=np.uint8, shape=(n, 960, 540))
i = 0
while True:
    ok, f = cap.read()
    if not ok or i>=n: break
    rgb = cv2.cvtColor(cv2.resize(f,(540,960)), cv2.COLOR_BGR2RGB)
    r = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(i * 1000 / 30))
    out[i] = ((1 - r.confidence_masks[0].numpy_view()[..., 0]) * 255).astype(np.uint8); i += 1
out.flush(); print(i, n)
import os; os._exit(0)
