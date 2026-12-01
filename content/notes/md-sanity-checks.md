---
title: "Checks to run before trusting an MD run with a machine-learning potential"
date: 2026-12-01
category: Computational Materials
tags: [molecular dynamics, machine-learning potentials, MACE, LAMMPS, DFT]
status: draft
summary: "A short checklist for molecular dynamics with MLIPs (MACE in LAMMPS in my case): integration, equilibration, and whether the potential is still inside its training data."
---

A machine-learning potential can give smooth, plausible trajectories that are still wrong. These are the checks I try to run before believing any numbers. [[TODO: adjust to what you actually do; add your own failure stories]]

## 1. Is the integration sound?

- **Run a short NVE segment.** With no thermostat, total energy should fluctuate but not drift. A drift means the timestep is too large or the potential is not smooth enough.
- **Choose the timestep for the lightest atom.** The H₂ stretch has a period of about 8 fs ($\tilde\nu \approx 4160$ cm⁻¹). Timesteps around 0.25–0.5 fs are typical with hydrogen. A 1–2 fs step that works for heavier atoms is too coarse here.

## 2. Is the system equilibrated?

- Plot temperature, pressure, density and potential energy against time, and discard the initial transient explicitly.
- At high pressure, check that the cell has settled (in NPT), and that the structure hasn't quietly changed phase.
- The thermostat changes the dynamics. Langevin damping alters diffusion coefficients. For transport properties, use a weak Nosé–Hoover coupling or sample from NVE.

## 3. Is the potential still inside its training data?

This is the check most specific to MLIPs.

- **Re-run DFT on snapshots taken from the production trajectory**, not just the training set. Compare energies per atom and force components. If force errors grow as the simulation proceeds, the system has moved into configurations the potential hasn't seen.
- **Use uncertainty when it's available.** Disagreement within a committee of models is a cheap warning sign for extrapolation.
- **Look for unphysical close contacts.** If two atoms get much closer than any pair in the training data, the potential is extrapolating. Plot the minimum interatomic distance over time.
- **Test the physics that matters, not just the RMSE.** For adsorption, compare binding energies at a few sites with DFT. For diffusion, compare barriers from NEB.

## 4. Are the results converged?

- Check finite-size effects: does the quantity change when the cell is doubled?
- Use block averaging or independent replicas for error bars. Neighbouring MD frames are correlated.

## Further reading

- LAMMPS manual, [Howto sections](https://docs.lammps.org/Howto.html)
- MACE documentation and examples: [github.com/ACEsuit/mace](https://github.com/ACEsuit/mace)
