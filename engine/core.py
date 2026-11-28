"""Kahani engine core: paper-cutout 2D puppet renderer (skia + numpy + ffmpeg).

Look being matched (study of 000Hindi-Stories refs):
  flat-colour cut-paper shapes, thin wobbly WHITE cut edge around every cutout,
  soft drop shadow (layered paper), split-pin joints on puppet limbs,
  blurred deep background, strong watercolour-paper emboss over the whole frame,
  warm vignette, 2-3 word Hinglish caption on a torn white paper label (1 word red).
"""
import os, re, math, subprocess, xml.etree.ElementTree as ET
import numpy as np, cv2, skia

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
FONTS = os.path.join(ROOT, "..", "assets", "fonts")
SVGNS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVGNS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in(t): t = clamp(t); return t ** 3
def back_out(t, s=1.7):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1

def keys(t, kf, fn=ease):
    """kf: [(time, value), ...] value float or tuple -> eased piecewise interpolation"""
    if t <= kf[0][0]: return kf[0][1]
    for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
        if t <= t1:
            u = fn((t - t0) / max(1e-6, t1 - t0))
            if isinstance(v0, tuple): return tuple(lerp(a, b, u) for a, b in zip(v0, v1))
            return lerp(v0, v1, u)
    return kf[-1][1]

def wob(t, f=0.5, a=1.0, ph=0.0):
    return a * (math.sin(t * f * 6.2832 + ph) * 0.7 + math.sin(t * f * 2.71 * 6.2832 + ph * 1.3) * 0.3)

# ---------------------------------------------------------------- svg -> RGBA
def _render_svg_bytes(svg_bytes, scale):
    dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(svg_bytes))
    root = ET.fromstring(svg_bytes)
    vb = [float(v) for v in root.get("viewBox").split()]
    w, h = int(math.ceil(vb[2] * scale)), int(math.ceil(vb[3] * scale))
    dom.setContainerSize(skia.Size(w, h))
    surf = skia.Surface(w, h)
    c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    dom.render(c)
    a = surf.makeImageSnapshot().toarray()  # BGRA premultiplied
    return a, vb

def unpremul(a):
    a = a.astype(np.float32)
    al = a[..., 3:4] / 255.0
    rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-4), 0)
    return np.concatenate([np.clip(rgb, 0, 255), a[..., 3:4]], -1)

def _noise_field(h, w, sc, seed):
    rng = np.random.default_rng(seed)
    n = rng.standard_normal((max(2, h // sc + 2), max(2, w // sc + 2))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)

CACHE_DIR = os.path.join(ROOT, "cache")
def bake_cutout(bgra, **kw):
    """disk-cached wrapper around _bake_cutout"""
    import hashlib
    os.makedirs(CACHE_DIR, exist_ok=True)
    h = hashlib.sha1(bgra.tobytes()); h.update(repr(sorted(kw.items())).encode()); h.update(str(bgra.shape).encode())
    f = os.path.join(CACHE_DIR, h.hexdigest() + ".npz")
    if os.path.exists(f):
        z = np.load(f); return z["pm"], int(z["pad"])
    pm, pad = _bake_cutout(bgra, **kw)
    np.savez(f, pm=pm, pad=pad)
    return pm, pad

def _bake_cutout(bgra, edge=5, wobble=1.6, shadow=(7, 10, 14, 0.32), seed=0, edge_color=(250, 248, 242),
                pad=None, inner_shade=0.10):
    """premult BGRA (from svg) -> straight BGRA float with white wobbly cut edge + baked soft drop shadow.
    Returns (img_uint8_premult_BGRA, pad)"""
    sdx, sdy, sblur, sop = shadow if shadow else (0, 0, 0, 0)
    if pad is None: pad = int(edge + max(abs(sdx), abs(sdy)) + sblur * 2 + 4)
    src = unpremul(bgra)
    src = cv2.copyMakeBorder(src, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    h, w = src.shape[:2]
    a = src[..., 3] / 255.0
    # wobbly dilation: displace the alpha field with smooth noise, then dilate
    if edge > 0:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * edge + 1, 2 * edge + 1))
        dil = cv2.dilate(a, k)
        if wobble > 0:
            dx = _noise_field(h, w, 22, seed) * wobble + _noise_field(h, w, 7, seed + 1) * wobble * 0.35
            dy = _noise_field(h, w, 22, seed + 2) * wobble + _noise_field(h, w, 7, seed + 3) * wobble * 0.35
            gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
            dil = cv2.remap(dil, gx + dx, gy + dy, cv2.INTER_LINEAR)
        dil = np.maximum(dil, a)
        dil = cv2.GaussianBlur(dil, (0, 0), 0.6)
    else:
        dil = a
    # inner shade: cut-paper thickness darkening right at the inside of the edge
    rgb = src[..., :3].copy()
    if inner_shade > 0:
        er = cv2.GaussianBlur(a, (0, 0), 2.2)
        rim = np.clip((a - er) * 3.0, 0, 1)[..., None]
        rgb = rgb * (1 - inner_shade * rim)
    ec = np.array(edge_color, np.float32)[::-1]  # rgb->bgr
    # composite: edge colour under content
    out_rgb = rgb * a[..., None] + ec * (dil - a)[..., None]
    out_a = dil
    # shadow under everything
    if sop > 0:
        M = np.float32([[1, 0, sdx], [0, 1, sdy]])
        sh = cv2.warpAffine(dil, M, (w, h))
        sh = cv2.GaussianBlur(sh, (0, 0), sblur) * sop
        sh_col = np.array([20, 24, 30], np.float32)
        tot = out_a + sh * (1 - out_a)
        out_rgb = out_rgb + sh_col * (sh * (1 - out_a))[..., None]
        out_a = tot
    pm = np.dstack([np.clip(out_rgb, 0, 255), np.clip(out_a * 255, 0, 255)]).astype(np.uint8)
    return pm, pad

_GPU = {}
def gpu():
    """one hidden GLFW window -> skia GrDirectContext (OpenGL). Falls back to CPU raster (slow, ~1 s/frame) when no
    GL context can be made (headless server) or KAHANI_CPU=1."""
    if "ctx" not in _GPU:
        _GPU["ctx"] = None
        if os.environ.get("KAHANI_CPU") != "1":
            try:
                import glfw
                if glfw.init():
                    glfw.window_hint(glfw.VISIBLE, glfw.FALSE)
                    win = glfw.create_window(64, 64, "kahani", None, None)
                    if win:
                        glfw.make_context_current(win)
                        _GPU["win"] = win
                        _GPU["ctx"] = skia.GrDirectContext.MakeGL()
            except Exception as e:
                print("[kahani] GPU unavailable, using CPU raster:", e)
        if _GPU["ctx"] is None:
            print("[kahani] rendering on CPU (set up OpenGL + glfw for ~40x faster renders)")
    return _GPU["ctx"]

def to_image(pm_bgra):
    im = skia.Image.fromarray(np.ascontiguousarray(pm_bgra), colorType=skia.ColorType.kBGRA_8888_ColorType,
                              alphaType=skia.AlphaType.kPremul_AlphaType)
    ctx = gpu()
    return im.makeTextureImage(ctx, skia.GrMipmapped.kYes) if ctx is not None else im.withDefaultMipmaps()

def crop_alpha(pm):
    ys, xs = np.nonzero(pm[..., 3] > 1)
    if len(xs) == 0: return pm, 0, 0
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return pm[y0:y1, x0:x1].copy(), x0, y0

# ---------------------------------------------------------------- sprites / rigs
_cache = {}

class Sprite:
    """image + top-left offset in source (svg user unit * scale) space"""
    def __init__(self, img, ox, oy, scale):
        self.img, self.ox, self.oy, self.scale = img, ox, oy, scale

def _svg_doc(root, keep_ids):
    """copy of svg root with only <defs> + listed top-level groups"""
    new = ET.Element(root.tag, root.attrib)
    for ch in root:
        tag = ch.tag.split("}")[-1]
        if tag in ("defs", "style") or ch.get("id") in keep_ids:
            new.append(ch)
    return ET.tostring(new)

def load_rig(name, scale=2.0, edge=5, shadow=(6, 9, 12, 0.30), seed=0, flat=False, edge_color=(250, 248, 242)):
    """Load assets/<name>.svg. Every top-level <g id=..> is a part (document order = draw order).
    Attributes: data-parent="torso"  data-pivot="x,y" (svg units, rest pose space).
    Groups whose id contains '@' are swap states: 'eyes@open', 'eyes@shut' (only one drawn, chosen by pose).
    flat=True -> whole svg as one sprite named 'all'."""
    key = (name, scale, edge, shadow, flat, edge_color)
    if key in _cache: return _cache[key]
    path = os.path.join(ASSETS, name + ".svg")
    root = ET.parse(path).getroot()
    parts = {}
    groups = [g for g in root if g.tag.split("}")[-1] == "g" and g.get("id")]
    if flat or not groups:
        groups_ids = [("all", [g.get("id") for g in root if g.get("id")] + [None])]
        raw, vb = _render_svg_bytes(ET.tostring(root), scale)
        pm, pad = bake_cutout(raw, edge=edge, shadow=shadow, seed=seed, edge_color=edge_color)
        pm, cx, cy = crop_alpha(pm)
        parts["all"] = dict(sprite=Sprite(to_image(pm), (cx - pad) / scale + vb[0], (cy - pad) / scale + vb[1], scale),
                            parent=None, pivot=(0, 0), z=0)
    else:
        vb = None
        for z, g in enumerate(groups):
            gid = g.get("id")
            raw, vb = _render_svg_bytes(_svg_doc(root, {gid}), scale)
            no_edge = g.get("data-noedge") == "1"
            pm, pad = bake_cutout(raw, edge=0 if no_edge else edge, shadow=None if g.get("data-noshadow") == "1" else shadow,
                                  seed=seed + z * 7, edge_color=edge_color)
            pm, cx, cy = crop_alpha(pm)
            piv = tuple(float(v) for v in g.get("data-pivot", "0,0").split(","))
            parts[gid] = dict(sprite=Sprite(to_image(pm), (cx - pad) / scale + vb[0], (cy - pad) / scale + vb[1], scale),
                              parent=g.get("data-parent"), pivot=piv, z=z)
    rig = Rig(name, parts)
    _cache[key] = rig
    return rig

PAINT_IMG = skia.Paint(AntiAlias=True)
SAMPLING = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

class Rig:
    def __init__(self, name, parts):
        self.name, self.parts = name, parts
        self.order = sorted(parts, key=lambda k: parts[k]["z"])

    def local(self, pid, pose):
        p = self.parts[pid]
        ang = pose.get(pid, 0.0)
        m = skia.Matrix()
        px, py = p["pivot"]
        off = pose.get(pid + ".xy", (0, 0))
        sc = pose.get(pid + ".s", 1.0)
        m.preTranslate(px + off[0], py + off[1]); m.preRotate(ang)
        if sc != 1.0:
            if isinstance(sc, tuple): m.preScale(sc[0], sc[1])
            else: m.preScale(sc, sc)
        m.preTranslate(-px, -py)
        return m

    def world(self, pid, pose, memo):
        if pid in memo: return memo[pid]
        p = self.parts[pid]
        m = self.local(pid, pose)
        if p["parent"]:
            m = skia.Matrix.Concat(self.world(p["parent"], pose, memo), m)
        memo[pid] = m
        return m

    def draw(self, c, x, y, s=1.0, rot=0.0, pose=None, alpha=1.0, flip=False, origin=(0, 0)):
        """draw rig so that svg point `origin` lands at canvas (x, y)."""
        pose = pose or {}
        memo = {}
        c.save()
        c.translate(x, y); c.rotate(rot); c.scale(-s if flip else s, s); c.translate(-origin[0], -origin[1])
        paint = skia.Paint(AntiAlias=True)
        if alpha < 1: paint.setAlphaf(alpha)
        for pid in self.order:
            if "@" in pid:
                base, st = pid.split("@", 1)
                want = pose.get(base + "@", None)
                default = self.parts[pid].get("default", None)
                if want is None:
                    if base not in ("eyes", "mouth", "brows"): continue
                    # first state listed is default
                    first = next(k for k in self.order if k.startswith(base + "@"))
                    if pid != first: continue
                elif st != want: continue
            if pose.get(pid + ".hide"): continue
            sp = self.parts[pid]["sprite"]
            c.save()
            c.concat(self.world(pid, pose, memo))
            c.translate(sp.ox, sp.oy); c.scale(1 / sp.scale, 1 / sp.scale)
            c.drawImage(sp.img, 0, 0, SAMPLING, paint)
            c.restore()
        c.restore()

def rig_attach(c, rig, pid, x, y, s=1.0, pose=None, origin=(0, 0), flip=False, rot=0.0):
    """set the canvas to part `pid`'s space (svg units, same as the rig's svg) so code can draw props in a puppet's hand.
    use: with-style -> rig_attach(...); draw(...); c.restore()"""
    pose = pose or {}
    c.save()
    c.translate(x, y); c.rotate(rot); c.scale(-s if flip else s, s); c.translate(-origin[0], -origin[1])
    c.concat(rig.world(pid, pose, {}))

# ---------------------------------------------------------------- layer helpers (backgrounds)
def load_layer(name, scale=1.0, edge=4, shadow=(0, 6, 14, 0.22), blur=0.0, seed=0):
    """single flat svg -> baked image, optional depth blur. returns Sprite in svg units"""
    key = ("layer", name, scale, edge, shadow, blur)
    if key in _cache: return _cache[key]
    path = os.path.join(ASSETS, name + ".svg")
    raw, vb = _render_svg_bytes(open(path, "rb").read(), scale)
    pm, pad = bake_cutout(raw, edge=edge, shadow=shadow, seed=seed)
    if blur > 0:
        f = pm.astype(np.float32)
        f = cv2.GaussianBlur(f, (0, 0), blur * scale)
        pm = np.clip(f, 0, 255).astype(np.uint8)
    sp = Sprite(to_image(pm), vb[0] - pad / scale, vb[1] - pad / scale, scale)
    _cache[key] = sp
    return sp

def draw_sprite(c, sp, x=0, y=0, s=1.0, alpha=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.translate(sp.ox, sp.oy); c.scale(1 / sp.scale, 1 / sp.scale)
    p = skia.Paint(AntiAlias=True)
    if alpha < 1: p.setAlphaf(alpha)
    c.drawImage(sp.img, 0, 0, SAMPLING, p)
    c.restore()

def svg_sprite(svg_text, scale=2.0, edge=5, shadow=(6, 9, 12, 0.3), seed=0):
    """inline svg string -> Sprite (cached)"""
    key = ("inline", svg_text, scale, edge, shadow)
    if key in _cache: return _cache[key]
    raw, vb = _render_svg_bytes(svg_text.encode(), scale)
    pm, pad = bake_cutout(raw, edge=edge, shadow=shadow, seed=seed)
    sp = Sprite(to_image(pm), vb[0] - pad / scale, vb[1] - pad / scale, scale)
    _cache[key] = sp
    return sp

# ---------------------------------------------------------------- paper post-process
class Paper:
    """watercolour-paper emboss + vignette + warm grade, applied to every frame in numpy."""
    def __init__(self, seed=5, strength=1.0, warm=1.0):
        rng = np.random.default_rng(seed)
        h, w = H, W
        n = np.zeros((h, w), np.float32)
        for sc, amp in ((3, 0.35), (7, 0.45), (18, 0.6), (60, 0.5), (220, 0.35)):
            g = rng.standard_normal((h // sc + 2, w // sc + 2)).astype(np.float32)
            n += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp
        # fibres
        fib = np.zeros((h, w), np.float32)
        for _ in range(2600):
            x, y = rng.integers(0, w), rng.integers(0, h)
            ang = rng.uniform(0, np.pi); L = rng.uniform(6, 26)
            x2, y2 = int(x + np.cos(ang) * L), int(y + np.sin(ang) * L)
            cv2.line(fib, (int(x), int(y)), (x2, y2), float(rng.uniform(0.3, 1.0)), 1, cv2.LINE_AA)
        n += cv2.GaussianBlur(fib, (0, 0), 0.8) * 0.5
        # emboss lighting from top-left
        gx = cv2.Sobel(n, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(n, cv2.CV_32F, 0, 1, ksize=3)
        light = -(gx * 0.6 + gy * 0.8)
        light = light / (np.std(light) + 1e-6)
        self.mul = (1.0 + 0.045 * strength * light + 0.02 * strength * n / (np.std(n) + 1e-6)).astype(np.float32)
        # large blotchy watercolour tone variation
        blot = cv2.resize(rng.standard_normal((8, 5)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        self.mul *= (1 + 0.035 * strength * blot)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h * 0.47) / (h * 0.6)) ** 2)
        self.vig = np.clip(1 - 0.38 * np.clip(r - 0.45, 0, 1) ** 1.6, 0, 1).astype(np.float32)
        self.warm = warm
        # GPU versions: overlay texture (grey 128 = neutral) + vignette multiply + grain overlays
        ov = np.clip(128 + (self.mul - 1.0) * 128 * 2.0, 0, 255).astype(np.uint8)
        self.ov_img = to_image(np.dstack([ov, ov, ov, np.full_like(ov, 255)]))
        v = np.clip(self.vig * 255, 0, 255).astype(np.uint8)
        self.vig_img = to_image(np.dstack([v, v, v, np.full_like(v, 255)]))
        self.grain = []
        for k in range(6):
            g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
            g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
            gg = np.clip(128 + g * 9, 0, 255).astype(np.uint8)
            self.grain.append(to_image(np.dstack([gg, gg, gg, np.full_like(gg, 255)])))

    def apply_gpu(self, c, frame_idx=0):
        """draw the paper finish on top of the finished frame canvas"""
        S = skia.SamplingOptions()
        c.drawImage(self.ov_img, 0, 0, S, skia.Paint(BlendMode=skia.BlendMode.kOverlay))
        c.drawImage(self.vig_img, 0, 0, S, skia.Paint(BlendMode=skia.BlendMode.kMultiply))
        if self.warm:
            c.drawPaint(skia.Paint(Color=skia.Color(255, 246, 232), BlendMode=skia.BlendMode.kMultiply))
            c.drawPaint(skia.Paint(Color=skia.Color(16, 13, 10), BlendMode=skia.BlendMode.kScreen))
        c.drawImage(self.grain[(frame_idx // 2) % len(self.grain)], 0, 0, S,
                    skia.Paint(BlendMode=skia.BlendMode.kOverlay, Alphaf=0.6))

    def apply(self, bgr_u8, frame_idx=0):
        raise RuntimeError("use apply_gpu(canvas) before snapshot_bgr")

# ---------------------------------------------------------------- captions
_typeface = {}
def typeface(name="Anton-Regular.ttf"):
    if name not in _typeface:
        _typeface[name] = skia.Typeface.MakeFromFile(os.path.join(FONTS, name))
    return _typeface[name]

RED = skia.Color(206, 32, 30)
INK = skia.Color(24, 20, 18)
LABEL = skia.Color(248, 245, 238)

def torn_rect(x, y, w, h, seed):
    rng = np.random.default_rng(seed)
    pts = []
    def edge(x0, y0, x1, y1, n, amp):
        for i in range(n):
            u = i / n
            pts.append((x0 + (x1 - x0) * u + rng.uniform(-amp, amp) * (y1 != y0),
                        y0 + (y1 - y0) * u + rng.uniform(-amp, amp) * (x1 != x0)))
    edge(x, y, x + w, y, 26, 1.6); edge(x + w, y, x + w, y + h, 6, 2.2)
    edge(x + w, y + h, x, y + h, 26, 1.8); edge(x, y + h, x, y, 6, 2.2)
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

def draw_caption(c, words, red_idx, t_in, t, y=1500, size=74, seed=0, cx=W / 2):
    """words: list[str] upper-case roman; red_idx: set of indices drawn red. Pops in at t_in."""
    if t < t_in: return
    k = clamp((t - t_in) / 0.12)
    s = lerp(0.82, 1.0, back_out(k, 2.2))
    font = skia.Font(typeface(), size)
    space = size * 0.24
    widths = [font.measureText(w) for w in words]
    tw = sum(widths) + space * (len(words) - 1)
    padx, pady = size * 0.32, size * 0.2
    bw, bh = tw + 2 * padx, size * 1.08 + 2 * pady
    rng = np.random.default_rng(seed)
    rot = rng.uniform(-1.2, 1.2)
    c.save(); c.translate(cx, y); c.rotate(rot); c.scale(s, s)
    path = torn_rect(-bw / 2, -bh / 2, bw, bh, seed)
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 70),
                    MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6))
    c.save(); c.translate(3, 6); c.drawPath(path, sh); c.restore()
    c.drawPath(path, skia.Paint(AntiAlias=True, Color=LABEL))
    x = -tw / 2
    base = size * 0.36
    for i, (wd, ww) in enumerate(zip(words, widths)):
        p = skia.Paint(AntiAlias=True, Color=RED if i in red_idx else INK)
        c.drawString(wd, x, base, font, p)
        x += ww + space
    c.restore()

# ---------------------------------------------------------------- output
class Writer:
    def __init__(self, path, fps=FPS, crf=17):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                                   "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
                                   "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    def write(self, bgr): self.p.stdin.write(np.ascontiguousarray(bgr).tobytes())
    def close(self): self.p.stdin.close(); self.p.wait()

def new_surface(w=W, h=H):
    ctx = gpu()
    if ctx is None: return skia.Surface(w, h)
    return skia.Surface.MakeRenderTarget(ctx, skia.Budgeted.kNo, skia.ImageInfo.MakeN32Premul(w, h))

_READ = {}
def snapshot_bgr(surf):
    w, h = surf.width(), surf.height()
    if (w, h) not in _READ: _READ[(w, h)] = np.zeros((h, w, 4), np.uint8)
    out = _READ[(w, h)]
    surf.readPixels(skia.ImageInfo.Make(w, h, skia.ColorType.kBGRA_8888_ColorType, skia.AlphaType.kPremul_AlphaType), out, w * 4)
    return out[..., :3]

def label_text_font(c, txt, x, y, size, col=(30, 30, 34), rot=0.0, font="Anton-Regular.ttf", alpha=255):
    """centred single-line text (props, signs, counters)"""
    f = skia.Font(typeface(font), size)
    w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawString(txt, -w / 2, size * 0.35, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col, alpha)))
    c.restore()

def paper_label(c, txt, x, y, size, col=(30, 30, 34), bg=(248, 245, 238), rot=0.0, seed=0, scale=1.0, alpha=1.0):
    """text on a torn paper label (stickers, counters, signs)"""
    f = skia.Font(typeface(), size)
    w = f.measureText(txt); bw, bh = w + size * 0.7, size * 1.45
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(scale, scale)
    path = torn_rect(-bw / 2, -bh / 2, bw, bh, seed)
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(70 * alpha)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6))
    c.save(); c.translate(3, 6); c.drawPath(path, sh); c.restore()
    c.drawPath(path, skia.Paint(AntiAlias=True, Color=skia.Color(*bg, int(255 * alpha))))
    c.drawString(txt, -w / 2, size * 0.36, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col, int(255 * alpha))))
    c.restore()
