#!/usr/bin/env python3
"""
Create Figure 4 draft: KS structural-carrier transformation.

Purpose:
    Show the controlled information-deletion pathway in the KS audit:
    u(x,t) -> g_j(t) -> e_j(t) -> V(t).

Outputs:
    figures/fig4_ks_transformation.png
    figures/fig4_ks_transformation.pdf

This script is self-contained and deterministic.
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / 'figures'
OUT.mkdir(parents=True, exist_ok=True)

# -----------------------------
# KS simulation utilities
# -----------------------------
SEED = 321
rng = np.random.default_rng(SEED + 10000)  # test-like initial condition

nx = 256
nt = 420
tmax = 80.0
L = 64.0
dt_internal = 0.05
high_k_fraction = 0.30
future_horizon = 16
window = 14
event_quantile = 0.82


def smooth(y, w=5):
    return np.convolve(y, np.ones(w) / w, mode='same')


def fd(a, dx, axis=-1):
    return (np.roll(a, -1, axis=axis) - np.roll(a, 1, axis=axis)) / (2 * dx)


def lap(a, dx, axis=-1):
    return (np.roll(a, -1, axis=axis) - 2 * a + np.roll(a, 1, axis=axis)) / (dx * dx)


def make_ic():
    x = np.linspace(0, L, nx, endpoint=False)
    amp = rng.uniform(0.25, 0.65)
    mmax = 9
    decay = rng.uniform(0.9, 1.7)
    u0 = np.zeros_like(x)
    for m in range(1, mmax + 1):
        ph = rng.uniform(0, 2 * np.pi)
        a = amp * rng.normal() / m**decay
        b = amp * rng.normal() / m**decay
        u0 += a * np.sin(2 * np.pi * m * x / L + ph) + b * np.cos(2 * np.pi * m * x / L + ph)
    c = rng.uniform(0, L)
    w = rng.uniform(0.9, 2.5)
    d = np.angle(np.exp(1j * 2 * np.pi * (x - c) / L)) * L / (2 * np.pi)
    bump = np.exp(-(d * d) / (2 * w * w))
    bump -= bump.mean()
    u0 += rng.uniform(-0.35, 0.35) * bump
    u0 -= u0.mean()
    return u0.astype(float)


def ks_etdrk4(u0):
    N = nx
    dt = dt_internal
    nsteps = int(round(tmax / dt))
    sample_every = max(1, nsteps // (nt - 1))
    actual_nt = nsteps // sample_every + 1
    k = 2 * np.pi * np.fft.fftfreq(N, d=L / N)
    lin = k**2 - k**4
    E = np.exp(dt * lin)
    E2 = np.exp(dt * lin / 2)
    M = 32
    r = np.exp(1j * np.pi * (np.arange(1, M + 1) - 0.5) / M)
    LR = dt * lin[:, None] + r[None, :]
    Q = dt * np.real(np.mean((np.exp(LR / 2) - 1) / LR, axis=1))
    f1 = dt * np.real(np.mean((-4 - LR + np.exp(LR) * (4 - 3 * LR + LR**2)) / LR**3, axis=1))
    f2 = dt * np.real(np.mean((2 + LR + np.exp(LR) * (-2 + LR)) / LR**3, axis=1))
    f3 = dt * np.real(np.mean((-4 - 3 * LR - LR**2 + np.exp(LR) * (4 - LR)) / LR**3, axis=1))

    def Nlin(vhat):
        u = np.real(np.fft.ifft(vhat))
        return -0.5j * k * np.fft.fft(u * u)

    v = np.fft.fft(u0)
    U = np.zeros((actual_nt, N), dtype=np.float32)
    U[0] = np.real(np.fft.ifft(v)).astype(np.float32)
    oi = 1
    for n in range(1, nsteps + 1):
        Nv = Nlin(v)
        a = E2 * v + Q * Nv
        Na = Nlin(a)
        b = E2 * v + Q * Na
        Nb = Nlin(b)
        c = E2 * a + Q * (2 * Nb - Nv)
        Nc = Nlin(c)
        v = E * v + f1 * Nv + 2 * f2 * (Na + Nb) + f3 * Nc
        if n % sample_every == 0 and oi < actual_nt:
            U[oi] = np.real(np.fft.ifft(v)).astype(np.float32)
            oi += 1
    if U.shape[0] != nt:
        old = np.linspace(0, tmax, U.shape[0])
        new = np.linspace(0, tmax, nt)
        U2 = np.zeros((nt, N), dtype=np.float32)
        for j in range(N):
            U2[:, j] = np.interp(new, old, U[:, j])
        U = U2
    return U


def diagnostics(U):
    dx = L / nx
    k = 2 * np.pi * np.fft.fftfreq(nx, d=L / nx)
    ka = np.abs(k)
    cut = high_k_fraction * np.max(ka)
    ux = fd(U, dx, 1)
    uxx = lap(U, dx, 1)
    Uh = np.fft.fft(U, axis=1)
    p = np.abs(Uh) ** 2 / (nx * nx)
    high = np.sum(p[:, ka >= cut], axis=1)
    total = np.sum(p[:, ka > 0], axis=1) + 1e-12
    hf = high / total
    return {
        'gradient': smooth(np.max(np.abs(ux), axis=1)),
        'curvature': smooth(np.max(np.abs(uxx), axis=1)),
        'high-k': smooth(hf),
    }


def minmax(y):
    y = np.asarray(y, dtype=float)
    return (y - np.nanmin(y)) / (np.nanmax(y) - np.nanmin(y) + 1e-12)

# -----------------------------
# Generate data and reductions
# -----------------------------
U = ks_etdrk4(make_ic())
t = np.linspace(0, tmax, nt)
x = np.linspace(0, L, nx, endpoint=False)
diag = diagnostics(U)
channels = list(diag.keys())
G = np.vstack([minmax(diag[c]) for c in channels]).T

# Eventization: channel-wise upper-quantile threshold of normalized traces.
thr = np.quantile(G, event_quantile, axis=0)
E = (G > thr[None, :]).astype(float)

# Aggregate events and leaky event memory. This is an explanatory LIF primitive.
alpha = 0.86
V = np.zeros(nt, dtype=float)
for i in range(1, nt):
    V[i] = alpha * V[i - 1] + E[i].sum()
Vn = minmax(V)

# Choose a clear display interval for traces while keeping the field full.
# The interval is chosen deterministically to include several events.
event_density = np.convolve(E.sum(axis=1), np.ones(30) / 30, mode='same')
center = int(np.argmax(event_density))
lo = max(0, center - 90)
hi = min(nt, center + 110)
if hi - lo < 160:
    lo, hi = 110, 310

# -----------------------------
# Plot
# -----------------------------
plt.rcParams.update({
    'font.size': 10,
    'axes.titlesize': 11,
    'axes.labelsize': 10,
    'legend.fontsize': 8,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
})

fig = plt.figure(figsize=(12.6, 8.2), constrained_layout=False)
gs = fig.add_gridspec(2, 2, height_ratios=[1.1, 1.0], hspace=0.40, wspace=0.26)

# A: full field
axA = fig.add_subplot(gs[0, 0])
im = axA.imshow(U, aspect='auto', origin='lower', extent=[0, L, 0, tmax])
axA.set_title('A  Full KS field')
axA.set_xlabel('space x')
axA.set_ylabel('time t')
cb = fig.colorbar(im, ax=axA, fraction=0.045, pad=0.02)
cb.set_label('u(x,t)')

# B: structural diagnostics
axB = fig.add_subplot(gs[0, 1])
for j, c in enumerate(channels):
    axB.plot(t[lo:hi], G[lo:hi, j], label=c)
    axB.axhline(thr[j], linestyle='--', linewidth=0.9)
axB.set_title('B  Structural diagnostics g_j(t)')
axB.set_xlabel('time t')
axB.set_ylabel('normalized amplitude')
axB.set_ylim(-0.05, 1.08)
axB.legend(loc='upper right', ncol=1, frameon=True)
axB.text(0.02, 0.04, 'thresholds define events', transform=axB.transAxes,
         bbox=dict(boxstyle='round,pad=0.25', facecolor='white', edgecolor='0.7'))

# C: binary event stream
axC = fig.add_subplot(gs[1, 0])
# Raster plot: vertical marks where E=1 for each diagnostic.
for j, c in enumerate(channels):
    times = t[lo:hi][E[lo:hi, j] > 0]
    axC.vlines(times, j + 0.65, j + 1.35, linewidth=1.3)
axC.set_title('C  Binary event stream e_j(t)')
axC.set_xlabel('time t')
axC.set_yticks([1, 2, 3])
axC.set_yticklabels(channels)
axC.set_ylim(0.4, 3.6)
axC.grid(axis='x', alpha=0.25)
axC.text(0.02, 0.05, 'amplitude removed; timing retained', transform=axC.transAxes,
         bbox=dict(boxstyle='round,pad=0.25', facecolor='white', edgecolor='0.7'))

# D: LIF memory
axD = fig.add_subplot(gs[1, 1])
axD.plot(t[lo:hi], Vn[lo:hi], linewidth=1.8, label='leaky memory V(t)')
axD.fill_between(t[lo:hi], 0, Vn[lo:hi], alpha=0.18)
axD.set_title('D  Leaky event-memory state')
axD.set_xlabel('time t')
axD.set_ylabel('normalized V(t)')
axD.set_ylim(-0.05, 1.08)
axD.text(0.02, 0.82, r'$V_{t+1}=\alpha V_t+\sum_j e_j(t)$' + '\n' + r'$\alpha=0.86$',
         transform=axD.transAxes,
         bbox=dict(boxstyle='round,pad=0.30', facecolor='white', edgecolor='0.7'))
axD.text(0.02, 0.05, 'event chronology compressed to one fading state', transform=axD.transAxes,
         bbox=dict(boxstyle='round,pad=0.25', facecolor='white', edgecolor='0.7'))
axD.grid(alpha=0.25)

# Main title and arrow-like equation
fig.suptitle('Figure 4. KS information deletion: field -> diagnostics -> binary events -> leaky memory',
             y=0.985, fontsize=14, fontweight='bold')
fig.text(0.5, 0.935, r'$u(x,t) \;\rightarrow\; g_j(t) \;\rightarrow\; e_j(t)\in\{0,1\} \;\rightarrow\; V(t)$',
         ha='center', va='center', fontsize=13)

# Footer note
fig.text(0.5, 0.015,
         'Purpose: show what is deleted before the AUC ladder measures what survives. The figure is explanatory; the predictive audit uses the same eventization logic with held-out targets.',
         ha='center', va='bottom', fontsize=9)

png = OUT / 'fig4_ks_transformation.png'
pdf = OUT / 'fig4_ks_transformation.pdf'
fig.savefig(png, dpi=220, bbox_inches='tight')
fig.savefig(pdf, bbox_inches='tight')
print(png)
print(pdf)
