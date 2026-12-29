"""Ordered stereo inserts on a part bus. All time-varying controls run across notes."""
import numpy as np

from .audio import RATE, fast_len
from .engine import fields, number

# Numeric control ranges and defaults. None denotes an alternative time base.
LFO = dict(rate_hz=(.05, 16, None), period=(.05, 64, None))
PARAMETERS = {
    "amp": dict(gain=(.1, 60, 23), level_db=(-36, 6, -14)),
    "overdrive": dict(drive=(0, 1, .62), tone=(0, 1, .52), level_db=(-24, 12, 0)),
    "phaser": dict(**LFO, depth=(0, 1, .85), center_hz=(160, 1600, 680),
                   feedback=(-.85, .85, .42), spread=(0, 1, .3)),
    "rotary": dict(depth=(0, 1, .8), width=(0, 1, .8)),
    "wah": dict(**LFO, low_hz=(100, 2000, 320), high_hz=(400, 6000, 2350),
                q=(.5, 12, 3.4), sensitivity=(.1, 30, 5)),
    "tremolo": dict(**LFO, depth=(0, 1, .7), spread=(0, 1, 0)),
    "chorus": dict(**LFO, depth=(0, 1, .65), spread=(0, 1, .55)),
    "delay": dict(time=(.01, 600, None), ms=(1, 4000, None), feedback=(0, .9, .32)),
    "reverb": dict(decay=(.2, 12, 2), predelay_ms=(0, 250, 18), tone=(0, 1, .55)),
}
OPTIONS = {
    "amp": dict(cabinet=("studio", "closed_4x12", "vintage_2x12")),
    "rotary": dict(speed=("slow", "fast")),
    "wah": dict(mode=("touch", "auto", "pedal"), direction=("up", "down")),
    "tremolo": dict(wave=("sine", "triangle", "square")),
    "delay": dict(mode=("stereo", "ping_pong")),
    "reverb": dict(style=("plate", "room", "hall")),
}
MIX = dict(phaser=.5, chorus=.4, delay=.25, reverb=.2)


def validate(chain):
    if not isinstance(chain, list) or len(chain) > 12:
        raise ValueError("chain must be a list of up to 12 inserts")
    for index, item in enumerate(chain):
        try:
            kind = item.get("type") if isinstance(item, dict) else None
            if not isinstance(kind, str) or kind not in PARAMETERS:
                raise ValueError(f"type must be one of {tuple(PARAMETERS)}")
            controls = PARAMETERS[kind]
            choices = OPTIONS.get(kind, {})
            allowed = [*controls, *choices, "type", "mix", "bypass"]
            if kind == "wah":
                allowed.append("position")
            fields(item, " ".join(allowed))
            if type(item.get("bypass", False)) is not bool:
                raise ValueError("bypass must be a boolean")
            number(item, "mix", 0, 1, 1)
            for key, (low, high, _) in controls.items():
                if key in item:
                    number(item, key, low, high)
            for key, values in choices.items():
                if item.get(key, values[0]) not in values:
                    raise ValueError(f"{key} must be one of {values}")
            if "period" in item and "rate_hz" in item:
                raise ValueError("choose period or rate_hz")
            if "time" in item and "ms" in item:
                raise ValueError("choose time or ms")
            if kind == "wah":
                validate_wah(item)
        except ValueError as exc:
            raise ValueError(f"chain[{index}]: {exc}") from exc


def validate_wah(item):
    mode = item.get("mode", "touch")
    if item.get("low_hz", 320) >= item.get("high_hz", 2350):
        raise ValueError("low_hz must be below high_hz")
    if mode != "auto" and ("rate_hz" in item or "period" in item):
        raise ValueError("wah rate_hz and period require auto mode")
    if mode != "touch" and "sensitivity" in item:
        raise ValueError("sensitivity requires touch mode")
    if mode != "pedal" and "position" in item:
        raise ValueError("position requires pedal mode")
    if mode == "pedal":
        points = item.get("position")
        if not isinstance(points, list):
            number(item, "position", 0, 1)
            return
        if not 1 <= len(points) <= 1024:
            raise ValueError("position must have 1–1024 points")
        last = -1
        for point in points:
            if not isinstance(point, list) or len(point) != 2:
                raise ValueError("expected [time, position] pairs")
            at, value = point
            if type(at) not in (int, float) or not (0 <= at <= 600 and last < at):
                raise ValueError("position times must increase within 0–600")
            number({"position": value}, "position", 0, 1)
            last = at


def phase(n, hz, loop):
    # Complete a whole number of sweeps per cycle, including the loop seam.
    turns = hz*n/RATE
    if loop:
        turns = max(1, round(turns))
    return np.arange(n)*(2*np.pi*turns/n)


def delayed(x, lag, loop):
    """Linear fractional delay in frames, with silence before a one-shot."""
    pos = np.arange(len(x))-lag
    i = np.floor(pos).astype(int)
    frac = pos-i
    if loop:
        return x[i % len(x)]*(1-frac) + x[(i+1) % len(x)]*frac
    padded = np.r_[0., x, 0.]
    return padded[np.maximum(0, i+1)]*(1-frac) + padded[np.maximum(0, i+2)]*frac


def smooth(x, taps, loop):
    window = np.hanning(taps)
    border = taps//2
    return np.convolve(np.pad(x, border, mode="wrap" if loop else "constant"),
                       window/window.sum(), "valid")


def amp_channel(x, drive=23, loop=True, cabinet="studio"):
    """Pick Band studio preamp and cabinet on one complete guitar channel."""
    def mono_eq(source, curve):
        n = len(source) if loop else 4097
        db = np.interp(np.fft.rfftfreq(n, 1/RATE), *zip(*curve))
        response = 10**(db/20)
        if loop:
            return np.fft.irfft(np.fft.rfft(source)*response, n=n)
        # A finite, windowed response keeps distant attacks out of silence.
        kernel = np.fft.fftshift(np.fft.irfft(response, n=n))*np.hanning(n)
        size = 1 << (len(source)+n-2).bit_length()
        spectrum = np.fft.rfft(source, n=size)*np.fft.rfft(kernel, n=size)
        return np.fft.irfft(spectrum, n=size)[n//2:n//2+len(source)]

    x = mono_eq(x, [(0,-70), (100,-24), (210,-9), (350,-1), (700,0), (1090,2),
                    (1800,5), (3000,8), (6800,10), (10500,4), (15000,-20)])
    # Oversample in bounded blocks. One neighbour on either side supplies
    # all seven taps at each retained sample, including the loop seam.
    padded = np.pad(x, 1, mode="wrap" if loop else "constant")
    kernel = np.hanning(7)
    kernel /= kernel.sum()
    for start in range(0, len(x), RATE):
        block = padded[start:start+RATE+2]
        y = np.empty(3*(len(block)-1)+1)
        y[::3] = block
        y[1::3] = (2*block[:-1]+block[1:])/3
        y[2::3] = (block[:-1]+2*block[1:])/3
        v = np.tanh(drive*y+.19)-np.tanh(.19)
        v = np.tanh(1.85*v+.33*v*v)
        x[start:start+RATE] = np.convolve(v, kernel, "valid")[::3]
    if cabinet == "vintage_2x12":
        # Broad low mids and a dip around the nasal upper midrange.
        return mono_eq(x, [(0,-80), (63,-27), (104,-3), (170,2), (280,1), (405,-4),
                           (510,-3), (740,-6), (910,-9), (1210,-3), (1540,1), (2020,-5),
                           (2510,1), (2960,-4), (3710,0), (4640,-9), (6200,-26),
                           (8300,-45), (24000,-80)])
    if cabinet == "closed_4x12":
        # Voiced by ear. Low resonance, recessed low mids, two presence
        # peaks and a steep high cut after the distortion stage.
        return mono_eq(x, [(0,-80), (55,-29), (90,-3), (120,5), (175,3), (270,1),
                           (410,-3), (600,-6), (910,-4), (1170,-1), (1560,-3),
                           (1910,1), (2380,-3), (3100,1.5), (3550,-2.5), (4200,-1),
                           (5200,-10), (6500,-24), (9000,-49), (24000,-80)])
    return mono_eq(x, [(0,-80), (120,-25), (200,-6), (350,0), (590,0), (760,-1),
                       (920,-2.5), (1300,.6), (1750,-1.8), (2170,1.8), (2640,-2.2),
                       (3200,2), (4030,-1.3), (4650,-4), (7800,-25), (10000,-40), (24000,-80)])


def amp(bus, p, loop):
    out = np.empty_like(bus)
    for side, x in enumerate(bus.T):
        out[:, side] = amp_channel(x, p["gain"], loop, p["cabinet"])
    return out * 10**(p["level_db"]/20)


def overdrive(bus, p, loop):
    """Tilt into an asymmetric two-stage soft clipper, then roll off the speaker."""
    out = np.empty_like(bus)
    for side, x in enumerate(bus.T):
        edge = x + 1.4*(x-smooth(x, 55, loop))
        edge -= .63*smooth(x, 241, loop)
        # 2x oversampling. Use the next cycle's first sample at the seam.
        up = np.empty(2*len(x))
        up[::2] = edge
        up[1::2] = (edge+np.r_[edge[1:], edge[0] if loop else 0])/2
        v = np.tanh((1.6+38*p["drive"]**2)*up+.15)-np.tanh(.15)
        v = np.tanh(1.7*v+.28*v*v)
        v = smooth(v, 9, loop)[::2]
        speaker = smooth(v, 25-2*round(p["tone"]*8), loop)
        # Remove rectification bias and keep the pick attack.
        out[:, side] = speaker - smooth(speaker, 601, loop)
    return out * (.158*10**(p["level_db"]/20))


def phaser(x, sweep, feedback, loop):
    """Four swept first-order all-pass sections, with feedback around all four."""
    g = np.tan(np.pi*sweep/RATE)
    coeff = (g-1)/(g+1)
    y = np.empty_like(x)
    a = b = c = d = prev = 0.
    # Warm up the states on the actual end of a loop. Use Python floats in
    # bounded blocks for the serial recurrence, without an extra DSP dependency.
    for first in range(-RATE//5 if loop else 0, len(x), RATE//5):
        idx = np.arange(first, min(first+RATE//5, len(x))) % len(x)
        block = []
        for value, k in zip(x[idx].tolist(), coeff[idx].tolist()):
            v = value + feedback*prev
            u = k*v + a
            a = v - k*u
            v = k*u + b
            b = u - k*v
            u = k*v + c
            c = v - k*u
            prev = k*u + d
            d = u - k*prev
            block.append(prev)
        if first >= 0:
            y[idx] = block
    return y * np.sqrt(1-feedback**2)


def modulation(bus, p, unit, loop):
    kind = p["type"]
    rate = p["rate_hz"] or {"tremolo": 4.5, "phaser": .48, "chorus": .75}[kind]
    if p["period"]:
        rate = 1/(p["period"]*unit)
    angle = phase(len(bus), rate, loop)
    out = np.empty_like(bus)
    for side, x in enumerate(bus.T):
        lfo = np.sin(angle+side*np.pi*p["spread"])
        if kind == "tremolo":
            if p["wave"] == "triangle":
                lfo = 2/np.pi*np.arcsin(lfo)
            elif p["wave"] == "square":
                lfo = np.tanh(10*lfo)
            out[:, side] = x*(1-p["depth"]*(1-lfo)/2)
        elif kind == "chorus":
            out[:, side] = delayed(x, RATE*(.016+.005*p["depth"]*lfo), loop)
        else:
            hz = p["center_hz"]*np.exp2(2.2*p["depth"]*lfo)
            out[:, side] = phaser(x, hz, p["feedback"], loop)
    return out


def rotary(bus, p, loop):
    """A low rotor and counter-rotating horn, with Doppler and level modulation."""
    horn, drum = (6.7, 5.2) if p["speed"] == "fast" else (.83, .63)
    out = np.zeros_like(bus)
    for side, x in enumerate(bus.T):
        low = smooth(x, 85, loop)
        mic = (side-.5)*np.pi*p["width"]
        for band, rate, radius, level in ((low, drum, .00047, .38), (x-low, -horn, .00030, .62)):
            angle = np.sign(rate)*phase(len(x), abs(rate), loop)+mic
            lag = RATE*radius*p["depth"]*(1+np.cos(angle))
            out[:, side] += delayed(band, lag, loop)*(1+level*p["depth"]*np.sin(angle))
    return out


def touch(bus, sensitivity, loop):
    # Track both channels together so an off-centre chord opens a single pedal.
    peak = np.max(np.abs(bus), axis=1)
    envelope = np.empty(len(bus))
    value = 0.
    attack, release = 1-np.exp(-1/(.003*RATE)), 1-np.exp(-1/(.069*RATE))
    attack, release = float(attack), float(release)
    for first in range(-RATE if loop else 0, len(bus), RATE):
        idx = np.arange(first, min(first+RATE, len(bus))) % len(bus)
        block = []
        for sample in peak[idx].tolist():
            value += (sample-value)*(attack if sample > value else release)
            block.append(value)
        if first >= 0:
            envelope[idx] = block
    return 1-np.exp(-envelope*sensitivity)


def wah(bus, p, unit, loop):
    n = len(bus)
    if p["mode"] == "touch":
        control = touch(bus, p["sensitivity"], loop)
    elif p["mode"] == "auto":
        rate = 1/(p["period"]*unit) if p["period"] else (p["rate_hz"] or 1.6)
        control = .5-.5*np.cos(phase(n, rate, loop))
    elif isinstance(p["position"], list):
        times, values = zip(*p["position"])
        control = np.interp(np.arange(n), np.array(times)*unit*RATE, values)
    else:
        control = np.full(n, p["position"])
    if p["direction"] == "down":
        control = 1-control
    hz = p["low_hz"]*(p["high_hz"]/p["low_hz"])**control
    # Trapezoidal state-variable filter stays stable during rapid pedal moves.
    g = np.tan(np.pi*hz/RATE)
    k = 1/p["q"]
    h = 1/(1+g*(g+k))
    out = np.empty_like(bus)
    for side, x in enumerate(bus.T):
        s1 = s2 = 0.
        for first in range(-RATE//2 if loop else 0, n, RATE//2):
            idx = np.arange(first, min(first+RATE//2, n)) % n
            block = []
            for v, a, b in zip(x[idx].tolist(), g[idx].tolist(), h[idx].tolist()):
                high = (v-(a+k)*s1-s2)*b
                band = a*high+s1
                low = a*band+s2
                s1, s2 = band+a*high, low+a*band
                block.append(.18*v + .22*low + .87*band)
            if first >= 0:
                out[idx, side] = block
    return out


def delay(bus, p, unit, loop):
    seconds = p["ms"]*.001 if p["ms"] else (p["time"] or .75)*unit
    step = max(1, round(RATE*seconds))
    ping = p["mode"] == "ping_pong"
    src = bus.mean(axis=1) if ping else bus
    wet = np.zeros_like(bus)
    level = 1.
    offset = step
    side = 0
    while level >= .0001 and (loop or offset < len(bus)):
        dest = wet[:, side] if ping else wet
        if loop:
            dest += level*np.roll(src, offset, axis=0)
        else:
            dest[offset:] += level*src[:-offset]
        side = 1-side
        offset += step
        level *= p["feedback"]
    return wet


def reverb(bus, p, loop):
    """Decorrelated stereo early reflections and a frequency-dependent diffuse tail."""
    decay = p["decay"]
    direct = round(RATE*p["predelay_ms"]*.001)
    diffuse, taps = {
        "plate": (.002, (.008, .012, .017)),
        "room": (.012, (.004, .009, .014, .019)),
        "hall": (.032, (.012, .022, .039, .053)),
    }[p["style"]]
    size = direct+round((diffuse+decay)*RATE)
    # A loop is convolved past its end at a length that transforms quickly, then wrapped.
    over = min(size, len(bus))-1 if loop else 0
    n = fast_len(len(bus)+over) if loop else 1 << (len(bus)+size-2).bit_length()
    source = np.fft.rfft(bus.mean(axis=1), n=n)
    wet = np.empty_like(bus)
    rng = np.random.default_rng(4186)
    for side in range(2):
        noise = rng.standard_normal(size)
        t = (np.arange(size)-direct)/RATE
        age = np.maximum(t-diffuse, 0)/decay
        dark = smooth(noise, 33, False)
        ir = (dark+(noise-dark)*np.exp(-5*age)) * np.exp(-np.log(1000)*age)
        ir = smooth(ir, 19-2*round(8*p["tone"]), False)
        ir *= np.clip((t-diffuse)*350, 0, 1)
        ir /= np.linalg.norm(ir)
        early = .16 if p["style"] == "plate" else .42
        ir[direct] += early
        for i, at in enumerate(taps):
            ir[direct+round(at*RATE*(1+.14*side))] += (-1)**(side+i)*early/(1+i*.52)
        if loop and size > len(bus):
            ir = np.bincount(np.arange(size) % len(bus), weights=ir)
        tail = np.fft.irfft(source*np.fft.rfft(ir, n=n), n=n)
        tail[:over] += tail[len(bus):len(bus)+over]
        wet[:, side] = tail[:len(bus)]
    return wet


def process(bus, chain, unit, loop):
    """Apply validated inserts in score order. Keep an exact hard bypass."""
    for item in chain:
        kind = item["type"]
        mix = item.get("mix", MIX.get(kind, 1))
        if item.get("bypass") or not mix:
            continue
        p = {k: default for k, (_, _, default) in PARAMETERS[kind].items()}
        p.update({k: choices[0] for k, choices in OPTIONS.get(kind, {}).items()})
        p.update(item)
        if kind == "wah":
            wet = wah(bus, p, unit, loop)
        elif kind == "delay":
            wet = delay(bus, p, unit, loop)
        elif kind in ("phaser", "tremolo", "chorus"):
            wet = modulation(bus, p, unit, loop)
        else:
            wet = {"amp": amp, "rotary": rotary, "overdrive": overdrive, "reverb": reverb}[kind](bus, p, loop)
        bus *= 1-mix
        bus += wet*mix
