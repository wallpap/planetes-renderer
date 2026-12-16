"""Two-dimensional wave spectrum. A volume slice is one instant of open water."""
import numpy as np


def swell_volume(n=256, frames=144, period=9.6, width=6.4):
    """Bake a seamless loop of small waves travelling shoreward (+Z).

    Fourier modes travel at their finite-depth gravity wave speeds, quantized
    to a whole number of cycles per loop. Differentiation in Fourier space
    yields continuous normals. Positive curvature identifies compressing crests.
    """
    rng = np.random.default_rng(1017)
    freq = 2*np.pi*np.fft.fftfreq(n, d=width/n)
    kx, kz = np.meshgrid(freq, freq)
    k = np.hypot(kx, kz)
    k[0, 0] = 1.
    wind = (.23*kx + .973*kz)/k
    direction = .053 + .17*wind**2 + np.maximum(0., wind)**6
    spectrum = direction*np.exp(-(4.2/k)**2-(k/81.)**2)/k**4
    spectrum[0, 0] = 0.
    seed = (rng.normal(size=k.shape) + 1j*rng.normal(size=k.shape))*np.sqrt(spectrum)
    seed *= .027/np.fft.ifft2(seed).real.std()
    cycles = np.rint(period*np.sqrt(5.36*k*np.tanh(.42*k))/(2*np.pi))
    phase = np.exp(-2j*np.pi*cycles/frames)
    transfer = np.stack([np.ones_like(k), 1j*kx, 1j*kz, k**1.52])
    data = np.empty((frames, n, n, 4), dtype='f2')
    for i in range(frames):
        fields = np.fft.ifft2(transfer*seed).real
        data[i] = fields.transpose(1, 2, 0)
        seed *= phase
    return data


def tidal_memory():
    """X along the beach, time down each of two 36-second strips.

    Bake both swash fronts, their last high-water marks, a draining film
    and the actual front velocities. Sampling by time keeps arbitrary seeks
    and shutter subframes identical to a continuous render.
    """
    x = np.linspace(-12., 12., 1536, endpoint=False)[None, :]
    elapsed = np.arange(1080)[:, None]/30.
    strips = []
    for start in (47., 312.):
        t = start+elapsed
        cycle = .5+.5*np.cos(t*1.15-2.61+.34*np.sin(1.4*x))
        if start == 47.:
            u = np.clip((t-62.02)/3.93, 0., 1.)
            v = np.clip((t-65.95)/5.45, 0., 1.)
            rush = u*u*(3.-2.*u)*(1.-v*v*(3.-2.*v))
            line = (-1.51+.85*cycle)*(1.-rush)+1.16*rush
        else:
            line = -1.39+1.18*cycle
        line += .21*np.sin(2.41*x+.74*t)+.099*np.cos(5.7*x-.31*t)+.24*np.sin(x*.63+1.12)
        line += .064*np.sin(9.3*x+1.82*t+np.sin(4.23*x-.94*t))
        line += .029*np.cos(27.7*x-3.14*t+1.66*np.sin(11.*x+.74*t))
        high = np.maximum.accumulate(line, axis=0)
        # This is the maximum of line(s) - drainage*(t-s) over all s <= t.
        drainage = elapsed*.155
        film = np.maximum.accumulate(line+drainage, axis=0)-drainage
        speed = np.gradient(line, 1/30., axis=0)
        strips.append(np.stack((line, high, film, speed), axis=2).astype('f2'))
    return np.concatenate(strips)
