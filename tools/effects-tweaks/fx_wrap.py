"""Runs the effects skill with two project-specific tweaks (skill itself untouched):
pastel-word without the follow card + cursor, slow-push anchored lower (shorts stay in frame)."""
import os, sys
SK = next((p for p in (os.path.expanduser('~/Documents/claude-skills/claude-video-effects/scripts'),
                      os.path.expanduser('~/.claude/skills/effects/scripts')) if os.path.isdir(p)),
          os.path.expanduser('~/.claude/skills/effects/scripts'))
sys.path.insert(0, SK)
import fx
exec('''
def fx_pastel_word_nocard(c, e):
    W, H = c.W, c.H; k = ramp(c, e, 0.2, 0); m = c.m[..., None]; al = fade(c, e)
    if (W, H) not in _grad:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); t = np.clip((yy / H) * 0.8 + (xx / W) * 0.2, 0, 1)[..., None]
        _grad[(W, H)] = np.float32([0.70, 0.67, 0.97]) * (1 - t) + np.float32([0.93, 0.90, 1.0]) * t
    lum = (c.img @ np.float32([0.299, 0.587, 0.114]))[..., None]
    bg = _grad[(W, H)] * (0.86 + 0.22 * lum)
    you = np.clip(c.img * 0.93 + 0.05, 0, 1)
    c.img = c.img * (1 - k) + (you * m + bg * (1 - m)) * k
    word = cached(e, 'w', lambda: fit_text(e.o.get('text', 'REELS').upper(), W * 0.96, 'uib', 700, fill=(255, 255, 255)))
    dk = ease_out(c.lt / 0.45)
    place(c, shadowed(word, 24, 12, 60), W / 2, max(word.height * 0.45, c.fy - c.fw * 1.2) - (1 - dk) * H * 0.06, 1, 0, al * clamp(c.lt / 0.15), behind=True)

def fx_slow_push_low(c, e):
    p = ease_inout(c.lt / e.d)
    z = 1 + (float(e.o.get('zoom', 1.3)) - 1) * p
    cy = c.H * (0.5 + (float(e.o.get('cy', 0.6)) - 0.5) * p)
    camera(c, z, c.W / 2, cy)
    s = c.W * float(e.o.get('blur', 0.006)) * p
    if s > 0.6:
        bl = cv2.GaussianBlur(c.img, (0, 0), s); m = c.m[..., None]
        c.img = c.img * m + bl * (1 - m)
    vignette(c, 0.25 * p)

EFFECTS['pastel-word'] = (fx_pastel_word_nocard, 'pastel-word without follow card')
EFFECTS['slow-push'] = (fx_slow_push_low, 'slow-push anchored lower')
''', fx.__dict__)
fx.main()
