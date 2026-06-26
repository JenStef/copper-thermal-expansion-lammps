#!/bin/bash

#SBATCH -A mtgn473_spring2026_vstevano
#SBATCH -p student
#SBATCH --nodes=1 # number of nodes
#SBATCH --ntasks-per-node=4 # number of tasks per node
####SBATCH --ntasks=12 # redundant; total number of tasks: ntasks = nodes * ntasks-per-node
#SBATCH --time=04:00:00 # time in HH:MM:SS
#SBATCH -o output.%j # standard print output labeled with SLURM job id %j
#SBATCH -e error.%j  # standard print error  labeled with SLURM job id %j

# module loads here

module purge
module load compilers/intel/2024.2
module load mpi/impi/2024.2
module load libs/mkl/2024.2
module load apps/lammps/intel-impi-plumed/23Jun2022-intel2024

cd $SLURM_SUBMIT_DIR

echo "Job has started!"
srun -n 4 lmp -in input.lmp 
echo "Job has ended!"
