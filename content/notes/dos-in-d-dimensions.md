---
title: "The density of states in d dimensions, in one formula"
date: 2026-12-01
category: Physics
tags: [density of states, statistical mechanics, low-dimensional systems, Fermi gas]
related: [graphene-tight-binding]
status: draft
summary: "One general formula for the free-electron DOS in any dimension. The 3D, 2D and 1D textbook results, the quantum concentration and degeneracy pressure all follow from it."
---

Textbooks usually derive the free-electron density of states three times, for 3D, 2D and 1D. Doing it once for general $d$ is shorter, and it shows where the factors come from.

## Derivation

Take free electrons with $E = \hbar^2k^2/2m$ in a $d$-dimensional box of side $L$, with periodic boundary conditions. Each allowed $\mathbf k$ occupies a volume $(2\pi/L)^d$ of $k$-space. With spin degeneracy $g_s$, the number of states per unit volume with $|\mathbf k| < k$ is

$$n(k) = g_s\,\frac{V_d\, k^d}{(2\pi)^d}, \qquad V_d = \frac{\pi^{d/2}}{\Gamma(d/2+1)},$$

where $V_d$ is the volume of the unit $d$-ball. Differentiating with respect to energy, using $dk/dE = m/\hbar^2 k$, gives

$$\boxed{\,g_d(E) = \frac{g_s}{\Gamma(d/2)}\left(\frac{m}{2\pi\hbar^2}\right)^{d/2} E^{\,d/2-1}\,}$$

per unit "volume" ($L^d$).

Setting $g_s = 2$:

| $d$ | $\Gamma(d/2)$ | $g_d(E)$ | shape |
|---|---|---|---|
| 3 | $\sqrt\pi/2$ | $\dfrac{1}{2\pi^2}\left(\dfrac{2m}{\hbar^2}\right)^{3/2}\sqrt E$ | $\sqrt E$ |
| 2 | $1$ | $\dfrac{m}{\pi\hbar^2}$ | constant |
| 1 | $\sqrt\pi$ | $\dfrac{1}{\pi\hbar}\sqrt{\dfrac{2m}{E}}$ | $1/\sqrt E$ |

All three textbook results are cases of the boxed formula.

## Two consequences

**Non-degenerate carriers.** In the Boltzmann limit the carrier density is

$$n = \int_0^\infty g_d(E)\, e^{-(E-\mu)/k_BT}\,dE = g_s\, n_Q\, e^{\mu/k_BT},$$

where

$$n_Q = \left(\frac{m k_B T}{2\pi\hbar^2}\right)^{d/2}.$$

The Γ-function in $g_d$ cancels against the integral, so this result has the same form in every dimension. $n_Q = \lambda_T^{-d}$ is the **quantum concentration**: one particle per thermal de Broglie wavelength to the power $d$. The Boltzmann picture is valid while $n \ll n_Q$, and quantum statistics take over once $n$ becomes comparable to $n_Q$.

**Degenerate carriers.** At $T=0$, filling states up to $E_F$ gives $n \propto E_F^{d/2}$. The energy density is $u = \tfrac{d}{d+2}\, n E_F$. For a non-relativistic gas $P = \tfrac{2}{d}\,u$, so

$$P = \frac{2}{d+2}\, n E_F \;\propto\; n^{(d+2)/d}.$$

This is the electron degeneracy pressure. Its exponent depends on the dimension: $5/3$ in 3D, $2$ in 2D and $3$ in 1D.

## Confinement: from staircase to bulk

A real "2D" system is a slab of finite thickness $L$. In an infinite well the transverse motion is quantised, $E_n = \hbar^2\pi^2 n^2/2mL^2$, and each subband contributes a 2D density of states. Per unit *volume*,

$$g(E) = \frac{1}{L}\,\frac{m}{\pi\hbar^2}\sum_{n\ge1}\Theta(E-E_n).$$

The $1/L$ factor turns a per-area density into a per-volume one. As $L$ grows, the steps get closer together and the staircase approaches the 3D $\sqrt E$ curve. As $L$ shrinks, only the first step survives and the system is effectively 2D. The same construction with a wire gives 1D subbands with $1/\sqrt{E-E_{nm}}$ peaks.

These factors of $L^{3-d}$, and what they mean for carrier concentration and pressure, are the subject of my preprint with R. P. Gammag: [arXiv:2410.24180](https://arxiv.org/abs/2410.24180).

[[TODO: optional: add a staircase-vs-bulk figure from your own code]]
