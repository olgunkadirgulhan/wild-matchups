"""Animal Quiz in 3D: a chimp host asks, a hedgehog guesses; the match card of the old look is above them."""
import random, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core

CHIMP, HEDGEHOG = 43, 42
START = ['Ooh, I know this one!', 'Easy. I think.', 'Wait, wait. Let me look.', 'I would not fight either of them.']
MID = ['Are you serious?', 'I did not see that coming.', 'Remind me to stay home.', 'Nature is wild!', 'I need bigger spikes.', 'Whoa. That is a lot.']
THINK = ['Three, two, one. Got it!', 'Hmm. Final answer!', 'I am thinking. It hurts.']


def cut(im, base, bg, y0, y1, pad=26):
    """The old look's frame without its empty background: only the part that holds content, as a rounded card."""
    a, b = (x.convert('RGB').crop((0, y0, 1080, y1)) for x in (im, base)); m = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > 14 else 0).getbbox()
    if not m: return None
    x0, x1 = max(0, min(m[0], 1080 - m[2]) - pad), 1080 - max(0, min(m[0], 1080 - m[2]) - pad); a = a.crop((x0, max(0, m[1] - pad), x1, min(a.height, m[3] + pad)))
    k = min(980 / a.width, 760 / a.height); a = a.resize((int(a.width * k), int(a.height * k)), Image.LANCZOS).convert('RGBA')
    q = Image.new('L', a.size, 0); ImageDraw.Draw(q).rounded_rectangle((0, 0, a.width - 1, a.height - 1), 42, fill=255); a.putalpha(q)
    c = Image.new('RGBA', (980, a.height)); c.alpha_composite(a, ((980 - a.width) // 2, 0)); return c      # full width: the engine scales pictures by width


def render(W, v, mp4, n=0):
    if not core.on(n): return None
    try:
        rnd = random.Random(v['title']); ep = core.Ep(Path(mp4).with_suffix(''), 'en', 'dans'); base = W.background(1080, 1920); B = v['beats']
        pl = rnd.choice(['orman', 'park', 'sonbahar', 'stadyum']); mids = rnd.sample(MID, 2); react = {0: rnd.choice(START)}
        for j, i in enumerate(sorted({len(B) // 2, len(B) - 2})): react.setdefault(i, mids[j % 2])
        last = None
        for i, b in enumerate(B):
            sc = v['scenes'][i]; keep = {k: sc.pop(k) for k in ('timer', 'cta') if k in sc}
            try: im = cut(W.frame(base, v, i, 99.0, 1.0), base, 0, 215, 1500)
            finally: sc.update(keep)
            last = ep.pic(im) if im else last; pic = [last] if last else None; ep.say(pl, CHIMP, HEDGEHOG, b, pic, i)
            if keep.get('timer'): ep.say(pl, HEDGEHOG, CHIMP, rnd.choice(THINK), pic, i)
            elif i in react and i < len(B) - 1: ep.say(pl, HEDGEHOG, CHIMP, react[i], pic, i)
        return core.make(ep, mp4)
    except Exception as e:
        print(f'::warning::3D episode failed, old look: {type(e).__name__} {str(e)[:200]}', flush=True); return None
