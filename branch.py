"""Modelos y lógica de las colas de una sucursal bancaria."""

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import Deque


VALID_SERVICES = ("deposito", "retiro", "gestion_cuenta")


@dataclass
class Ticket:
    """Representa un turno emitido para un servicio."""

    number: int
    client_name: str
    service_type: str
    issued_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        if not self.client_name.strip():
            raise ValueError("El nombre del cliente no puede estar vacío.")
        if self.service_type not in VALID_SERVICES:
            valid_services = ", ".join(VALID_SERVICES)
            raise ValueError(
                f"Tipo de servicio inválido: {self.service_type!r}. "
                f"Debe ser uno de: {valid_services}."
            )


class EmptyQueueError(Exception):
    """Se lanza cuando se solicita un ticket de una cola vacía."""


class BranchQueue:
    """Gestiona una cola FIFO independiente para cada servicio."""

    def __init__(self) -> None:
        self._queues: dict[str, Deque[Ticket]] = {
            service: deque() for service in VALID_SERVICES
        }
        self._next_number = 1

    @staticmethod
    def _validate_service(service_type: str) -> None:
        if service_type not in VALID_SERVICES:
            valid_services = ", ".join(VALID_SERVICES)
            raise ValueError(
                f"Tipo de servicio inválido: {service_type!r}. "
                f"Debe ser uno de: {valid_services}."
            )

    def issue_ticket(self, client_name: str, service_type: str) -> Ticket:
        """Crea y encola el siguiente ticket global."""
        ticket = Ticket(self._next_number, client_name, service_type)
        self._queues[service_type].append(ticket)
        self._next_number += 1
        return ticket

    def call_next(self, service_type: str) -> Ticket:
        """Retira y devuelve el siguiente ticket del servicio indicado."""
        self._validate_service(service_type)
        queue = self._queues[service_type]
        if not queue:
            raise EmptyQueueError(
                f"No hay clientes esperando para el servicio {service_type!r}."
            )
        return queue.popleft()

    def peek_next(self, service_type: str) -> Ticket:
        """Devuelve sin retirar el siguiente ticket del servicio indicado."""
        self._validate_service(service_type)
        queue = self._queues[service_type]
        if not queue:
            raise EmptyQueueError(
                f"No hay clientes esperando para el servicio {service_type!r}."
            )
        return queue[0]

    def list_waiting(self) -> dict[str, list[Ticket]]:
        """Devuelve una copia ordenada de todos los tickets en espera."""
        return {
            service: list(queue) for service, queue in self._queues.items()
        }

    def stats(self) -> dict[str, int]:
        """Devuelve el tamaño de cada cola y el total."""
        counts = {
            service: len(queue) for service, queue in self._queues.items()
        }
        counts["total"] = sum(counts.values())
        return counts
