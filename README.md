# Thermal Expansion of Copper Using Molecular Dynamics

## Overview

This project investigates the thermal expansion behavior of copper using Molecular Dynamics (MD) simulations performed with LAMMPS. The objective was to determine the coefficient of thermal expansion by simulating copper at multiple temperatures, extracting equilibrium volumes, and comparing the computational results with literature values. 

This project demonstrates a complete computational materials workflow including molecular dynamics simulations, high-performance computing, scientific data analysis, validation against literature, and visualization using Python.

---

## Objectives

- Perform Molecular Dynamics simulations of copper at multiple temperatures.
- Equilibrate the system under constant pressure and temperature conditions.
- Extract equilibrium volume as a function of temperature.
- Determine the coefficient of thermal expansion from the volume-temperature relationship.
- Compare computational results with literature values.
- Analyze equilibration behavior through temperature, pressure, and volume evolution.

---

## Software and Tools

- LAMMPS
- Python
- NumPy
- SciPy
- Pandas
- Matplotlib
- Linux
- Slurm Workload Manager

---

## Computational Workflow

### 1.  Molecular Dynamics Simulations

Molecular Dynamics simulations were performed using LAMMPS with an Embedded Atom Method (EAM) potential for copper.

Separate simulations were conducted at 300 K, 650 K, and 1300 K under constant pressure and temperature conditions.

### 2. System Equilibration

Each simulation was allowed to equilibrate before extracting thermodynamic properties.

Temperature, pressure, and volume were monitored throughout the simulations to verify stable equilibrium behavior.

### 3. Thermal Expansion Analysis

Equilibrium volumes were extracted from each simulation and compiled into a temperature-volume dataset.

The coefficient of thermal expansion was determined from the resulting volume-temperature relationship.

### 4. Validation

The computationally predicted thermal expansion behavior was compared with the published experimental and computational literature values.

### 5. Visualization

Python scripts were used to process simulation output and generate publication-style figures illustrating equilibration behavior and thermal expansion trends.

---

## Repository Structure

```
copper-thermal-expansion-lammps/
├── README.md
├── .gitignore
├── environment.yml
│
├── data/
│   ├── cu_300K.csv
│   ├── cu_650K.csv
│   ├── cu_1300K.csv
│   └── equilibrated_volume_summary.csv
│
├── figures/
│   ├── 300K
│   ├── 650K
│   ├── 1300K
│   └── thermal-expansion-extraction
│
├── hpc/
│   └── submit_MD.sh
│
├── lammps-inputs/
│   ├── input_300K.lmp
│   ├── input_650K.lmp
│   └── input_1300K.lmp
│
├── potentials/
│   └── Cu_u3.eam
│
├── scripts/
│   ├── lammps_to_csv.py
│   └── thermal_expansion.py
│
└── report/
  └── Cu_ThermalExpansion_Report.pdf
```

---

## Key Results

|             Property             |                Value                |
|----------------------------------|-------------------------------------|
| Coefficient of Thermal Expansion |                  21.38 x 10^-6 K^-1 |
| Simulation Temperatures          |                300 K, 650 K, 1300 K |
| Average Equilibrium Volume       |  47.94 nm^3, 48.84 nm^3, 50.98 nm^3 |

---

## Figure

### Energy vs. Volume Relationship

The figure below shows the equilibrium volume of copper as a function of temperature used to determine the coefficient of thermal expansion.

![Volume vs Temperature](figures/thermal-expansion-extraction/volume_vs_temperature_copper.png)

---

## Skills Demonstrated

- Molecular Dynamics (MD)
- LAMMPS
- Embedded Atom Method (EAM) Potentials
- Thermal Expansion Analysis
- Computational Materials Science
- Scientific Programming with Python
- Data Analysis and Scientific Visualization
- Linux and HPC Workflows
- Slurm Job Scheduling
- Validation Against Literature

---

## Computational Environment

Calculations were performed on a Linux-based high-performance computing cluster using the Slurm workload manager.

---

## Future Work

Potential extensions include:

- Simulations over a broader temperature range
- Comparison of multiple interatomic potentials
- Automated LAMMPS output parsing
- Investigation of additional thermophysical properties
- Extension to other FCC metals and alloys

---

## References

- LAMMPS Documentation
- Literature values for the thermal expansion coefficient of copper
- Embedded Atom Method (EAM) potential documentation
