---
title: Research
subtitle: "Organised by question, not by position. Each theme says plainly what I've **done**, what I'm **learning**, and what I'm **interested in** but haven't worked on yet."
---

## Low-dimensional systems and 2D materials

When a material is thin compared with an electron's wavelength, its electrons can no longer move freely in every direction. The density of states changes shape: it becomes a staircase in a quantum well, has $1/\sqrt{E}$ peaks in a wire, and turns into discrete levels in a dot. Many of the optical and transport properties of 2D semiconductors follow from that change, before any chemistry comes into it. Graphene, the transition-metal dichalcogenides and van der Waals heterostructures are the cleanest places to see this. Stacking two of these layers with a small twist adds a moiré superlattice, a second length scale that can be tuned by hand.

- **Done:** an analytical treatment of the density of states, carrier concentration and degeneracy pressure of a Fermi gas confined to $d < 3$ dimensions ([preprint](publications.html)).
- **Learning:** tight-binding band structures of graphene-like lattices; [[TODO: anything else, e.g. DFT on monolayer TMDs]].
- **Interested in:** excitons and optical response of 2D semiconductors, moiré systems, and how heterostructure stacking changes electronic structure.

## Computational materials physics

I think of computation as controlled approximation. It is worth running when I know what each approximation throws away. My toolkit runs from first principles (DFT) through tight binding to classical and machine-learned force fields for molecular dynamics. I'm most interested in the joins between these levels: when a cheap model can stand in for an expensive one, and how to tell when it can't.

- **Done:** molecular dynamics with a MACE machine-learning interatomic potential, set up with ASE, run in LAMMPS and analysed in OVITO, with Quantum ESPRESSO for the DFT side ([project](projects.html#h2-calcite)). Small educational codes for band structures, densities of states and phonons ([project](projects.html#electronic-structure-tools)).
- **Learning:** [[TODO: e.g. fitting/fine-tuning MLIPs, phonon calculations with Phonopy, HPC workflow tools]].
- **Interested in:** the reliability of machine-learning potentials away from their training data; electron–phonon physics.

## Quantum and nanoscale materials

At the nanoscale, confinement, statistics and interactions compete. My preprint asks a narrow version of this: when does confinement start to matter for a carrier gas? It proposes the quantum concentration $n_Q$ (the density at which a classical gas becomes degenerate) as the threshold, and connects the enhanced carrier concentration under confinement to electron degeneracy pressure. The bigger version of the question is quantum materials, where interactions and topology give properties you can't read off from single-particle bands.

- **Done:** the confined-DOS / quantum-concentration work above.
- **Interested in:** semiconductor nanostructures, quantum materials more broadly, and experiments that probe them directly.

## Materials under extreme conditions

Hydrogen at high pressure and temperature does not behave the way it does at ambient conditions, and neither do the mineral surfaces it touches. I simulate H₂ interacting with calcite (CaCO₃) under these conditions. Machine-learning interatomic potentials make this possible: they get close to DFT accuracy at a cost low enough for nanosecond molecular dynamics.

- **Done / ongoing:** H₂–calcite molecular dynamics with MACE ([project](projects.html#h2-calcite)). [[TODO: one sentence on what you found or are testing]]

## Toward experiment

Most of what I've done so far is theory and simulation. I want my PhD to include real experimental work. Partly that is because the questions above are ultimately about measurable things. Partly it is because I think I'll be a better theorist once I've been on the other side of the error bars.

- **Experimental experience so far:** [[TODO: be specific and modest, e.g. undergraduate teaching labs, a characterisation course, a lab visit]].
- **Techniques I'd like to learn:** [[TODO: e.g. Raman / photoluminescence spectroscopy, exfoliation and transfer of 2D materials, low-temperature transport]].
