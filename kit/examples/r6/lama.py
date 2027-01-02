import torch, cv2, numpy as np
m = torch.jit.load('/home/claude/models/big-lama.pt', map_location='cpu'); m.eval()
torch.set_num_threads(2)
import sys
for s in [int(x) for x in sys.argv[1].split(',')]:
    img = cv2.cvtColor(cv2.imread(f'bg{s:02d}.png'), cv2.COLOR_BGR2RGB)
    hole = cv2.imread(f'hole{s:02d}.png', 0)
    hole = cv2.dilate(hole, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    H, W = img.shape[:2]
    it = torch.from_numpy(img).permute(2, 0, 1)[None].float() / 255
    mt = torch.from_numpy((hole > 0).astype(np.float32))[None, None]
    with torch.no_grad():
        out = m(it, mt)
    o = (out[0].permute(1, 2, 0).numpy() * 255).clip(0, 255).astype(np.uint8)[:H, :W]
    o = np.where(hole[..., None] > 0, o, img)
    cv2.imwrite(f'bgl{s:02d}.png', cv2.cvtColor(o, cv2.COLOR_RGB2BGR)); print(s, flush=True)
