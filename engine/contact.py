"""Render the middle frame of every beat of a story and tile them: python contact.py stories/kauwa.py OUT.jpg"""
import sys, os, importlib.util, cv2, numpy as np
spec = importlib.util.spec_from_file_location("story", sys.argv[1]); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
B = S.beats(); D = S.TL["dur"]
mids = [int(((a + (B[i + 1][0] if i + 1 < len(B) else D)) / 2) * S.FPS) for i, (a, _) in enumerate(B)] + [int((S.CTA_T + 2.9) * S.FPS)]
S.render(None, mids)
ims = []
for f in mids:
    im = cv2.resize(cv2.imread(os.path.join(S.VDIR, f"frame_{f:04d}.png")), (216, 384))
    cv2.putText(im, f"{f / S.FPS:.1f}", (5, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2); ims.append(im)
    os.remove(os.path.join(S.VDIR, f"frame_{f:04d}.png"))
cols = 10
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
print(len(mids), "beats")
