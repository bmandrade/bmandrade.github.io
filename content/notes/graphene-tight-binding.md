---
title: "Graphene band structure from tight binding, in thirty lines"
date: 2026-12-01
category: Tutorials
tags: [tight binding, graphene, 2D materials, electronic structure, Python]
related: [dos-in-d-dimensions]
status: draft
summary: "Nearest-neighbour tight binding for the honeycomb lattice: Dirac cones at K, van Hove peaks at ±t, and a numerical density of states."
---

Graphene is the best first tight-binding model. It's simple enough to do by hand and rich enough to show Dirac cones and van Hove singularities, and you can check every number against the literature.

## The model

The honeycomb lattice has two atoms per unit cell, A and B. Each A atom has three B neighbours at

$$\boldsymbol\delta_1 = \tfrac{a}{2}(1, \sqrt3),\quad \boldsymbol\delta_2 = \tfrac{a}{2}(1, -\sqrt3),\quad \boldsymbol\delta_3 = a(-1, 0),$$

where $a \approx 1.42$ Å is the C–C distance. With one $p_z$ orbital per site and hopping $-t$ between nearest neighbours (no on-site term, no overlap), the Bloch Hamiltonian is a $2\times2$ matrix:

$$H(\mathbf k) = \begin{pmatrix} 0 & -t f(\mathbf k) \\ -t f^*(\mathbf k) & 0 \end{pmatrix}, \qquad f(\mathbf k) = \sum_{j=1}^{3} e^{i\mathbf k\cdot\boldsymbol\delta_j}.$$

Its eigenvalues are

$$E_\pm(\mathbf k) = \pm\, t\,|f(\mathbf k)|.$$

Three values are worth checking by hand:

- At $\Gamma$, all three phases are 1, so $|f| = 3$ and $E = \pm 3t$.
- At $M = \left(\tfrac{2\pi}{3a}, 0\right)$, the phases are $e^{i\pi/3}, e^{i\pi/3}, e^{-2\pi i/3}$, which sum to magnitude 1, so $E = \pm t$. This is a saddle point of the band, and it produces a logarithmic van Hove singularity in the DOS.
- At $K = \left(\tfrac{2\pi}{3a}, \tfrac{2\pi}{3\sqrt3 a}\right)$, the three phases are the cube roots of unity (up to an overall phase), so $f(K) = 0$ and the two bands touch. Expanding around $K$ gives $E \approx \pm \hbar v_F |\mathbf q|$ with $\hbar v_F = \tfrac{3}{2} t a$.

## The code

```python
import numpy as np
import matplotlib.pyplot as plt

t, a = 2.7, 1.42                      # eV, Å
delta = a * np.array([[0.5,  np.sqrt(3)/2],
                      [0.5, -np.sqrt(3)/2],
                      [-1.0, 0.0]])

def bands(k):                         # k: (N, 2)  ->  (N, 2) energies
    f = np.exp(1j * k @ delta.T).sum(axis=1)
    return np.stack([-t*np.abs(f), t*np.abs(f)], axis=1)

G = np.array([0, 0])
K = np.array([2*np.pi/(3*a), 2*np.pi/(3*np.sqrt(3)*a)])
M = np.array([2*np.pi/(3*a), 0])

path = [G, K, M, G]
k = np.vstack([np.linspace(p, q, 200) for p, q in zip(path[:-1], path[1:])])
x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]
plt.plot(x, bands(k), "k")

# density of states: sample the Brillouin zone uniformly
b1 = 2*np.pi/(3*a) * np.array([1,  np.sqrt(3)])
b2 = 2*np.pi/(3*a) * np.array([1, -np.sqrt(3)])
u = np.random.rand(500_000, 2)
E = bands(u[:, :1]*b1 + u[:, 1:]*b2).ravel()
plt.figure(); plt.hist(E, bins=300, density=True, histtype="step")
plt.show()
```

![Graphene bands and DOS](../img/graphene-bands.png)

The output agrees with the hand calculation: $\pm 8.1$ eV at $\Gamma$, $\pm 2.7$ eV at $M$, and zero at $K$. Near $E=0$ the DOS rises linearly, $g(E) \propto |E|$, which is what a 2D Dirac cone gives. Compare the constant DOS of a 2D parabolic band in [the note on DOS in $d$ dimensions](dos-in-d-dimensions.html).

## Things to try next

- Add a staggered on-site energy $\pm\Delta$ on A and B. This opens a gap of $2\Delta$ at $K$, giving a minimal model of hBN.
- Add next-nearest-neighbour hopping $t'$. The spectrum loses its particle–hole symmetry.
- Fit $t$ to a DFT band structure of graphene near $K$, and look at where nearest-neighbour tight binding stops working.

Reference: Castro Neto et al., [Rev. Mod. Phys. 81, 109 (2009)](https://doi.org/10.1103/RevModPhys.81.109), Section II.
