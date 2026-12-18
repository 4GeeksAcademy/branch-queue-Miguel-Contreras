"""Punto de entrada de la aplicación de turnos."""

from branch import BranchQueue
from cli import BranchCLI


if __name__ == "__main__":
    BranchCLI(BranchQueue()).run()
