import mediapipe as mp, cv2, numpy as np, json
from mediapipe.tasks.python import vision, BaseOptions
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="/tmp/seg.tflite"), running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
cap = cv2.VideoCapture('ref.mp4'); i = 0; masks = []; frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    r = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(i * 1000 / 30))
    m = ((1 - r.confidence_masks[0].numpy_view()[..., 0]) * 255).astype(np.uint8)
    masks.append(m); frames.append(f); i += 1
np.save('ref_masks.npy', np.stack(masks)); np.save('ref_frames.npy', np.stack(frames))
print(i)
