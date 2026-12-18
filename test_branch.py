"""Pruebas unitarias para la gestión de colas bancarias."""

import unittest

from branch import BranchQueue, EmptyQueueError, Ticket


class BranchQueueTest(unittest.TestCase):
    def setUp(self) -> None:
        self.branch_queue = BranchQueue()

    def test_ticket_numbers_are_global_and_sequential(self) -> None:
        first = self.branch_queue.issue_ticket("Ana", "deposito")
        second = self.branch_queue.issue_ticket("Bruno", "retiro")
        third = self.branch_queue.issue_ticket("Carla", "deposito")

        self.assertEqual([first.number, second.number, third.number], [1, 2, 3])

    def test_each_service_preserves_fifo_order(self) -> None:
        first = self.branch_queue.issue_ticket("Ana", "deposito")
        self.branch_queue.issue_ticket("Bruno", "retiro")
        second = self.branch_queue.issue_ticket("Carla", "deposito")

        self.assertIs(self.branch_queue.call_next("deposito"), first)
        self.assertIs(self.branch_queue.call_next("deposito"), second)

    def test_invalid_service_and_empty_name_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Tipo de servicio inválido"):
            self.branch_queue.issue_ticket("Ana", "prestamo")
        with self.assertRaisesRegex(ValueError, "nombre.*vacío"):
            self.branch_queue.issue_ticket("   ", "deposito")
        with self.assertRaisesRegex(ValueError, "Tipo de servicio inválido"):
            Ticket(1, "Ana", "prestamo")

    def test_empty_queue_is_handled_by_call_and_peek(self) -> None:
        with self.assertRaises(EmptyQueueError):
            self.branch_queue.call_next("retiro")
        with self.assertRaises(EmptyQueueError):
            self.branch_queue.peek_next("retiro")

    def test_list_waiting_is_exact_and_does_not_mutate_queues(self) -> None:
        ticket = self.branch_queue.issue_ticket("Ana", "deposito")
        waiting = self.branch_queue.list_waiting()
        waiting["deposito"].clear()

        self.assertEqual(self.branch_queue.list_waiting()["deposito"], [ticket])
        self.assertEqual(waiting["retiro"], [])

    def test_stats_include_each_service_and_total(self) -> None:
        self.branch_queue.issue_ticket("Ana", "deposito")
        self.branch_queue.issue_ticket("Bruno", "retiro")
        self.branch_queue.issue_ticket("Carla", "retiro")

        self.assertEqual(
            self.branch_queue.stats(),
            {"deposito": 1, "retiro": 2, "gestion_cuenta": 0, "total": 3},
        )


if __name__ == "__main__":
    unittest.main()
