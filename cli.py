"""Interfaz de línea de comandos para la gestión de turnos."""

from branch import BranchQueue, EmptyQueueError, VALID_SERVICES


class BranchCLI:
    """Presenta el menú y traduce las acciones del usuario a operaciones."""

    def __init__(self, branch_queue: BranchQueue) -> None:
        self.branch_queue = branch_queue

    def run(self) -> None:
        """Ejecuta el menú hasta que el usuario seleccione salir."""
        while True:
            self._show_menu()
            option = input("Seleccione una opción: ").strip()
            if option == "1":
                self._issue_ticket()
            elif option == "2":
                self._call_next()
            elif option == "3":
                self._show_waiting()
            elif option == "4":
                self._show_stats()
            elif option == "5":
                print("Hasta luego.")
                return
            else:
                print("Opción inválida. Seleccione un número del 1 al 5.")

    @staticmethod
    def _show_menu() -> None:
        print("\n=== Gestión de turnos bancarios ===")
        print("1. Emitir un nuevo ticket")
        print("2. Llamar al siguiente cliente")
        print("3. Ver lista de espera")
        print("4. Ver estadísticas")
        print("5. Salir")

    def _issue_ticket(self) -> None:
        client_name = input("Nombre del cliente: ")
        service_type = input(
            f"Tipo de servicio ({', '.join(VALID_SERVICES)}): "
        ).strip()
        try:
            ticket = self.branch_queue.issue_ticket(client_name, service_type)
        except ValueError as error:
            print(f"Error: {error}")
        else:
            print(
                f"Ticket emitido: #{ticket.number} para {ticket.client_name} "
                f"({ticket.service_type})."
            )

    def _call_next(self) -> None:
        service_type = self._read_service()
        if service_type is None:
            return
        try:
            ticket = self.branch_queue.call_next(service_type)
        except (ValueError, EmptyQueueError) as error:
            print(f"Error: {error}")
        else:
            print(
                f"Llamando al ticket #{ticket.number}: {ticket.client_name} "
                f"({ticket.service_type})."
            )

    @staticmethod
    def _read_service() -> str | None:
        service_type = input(
            f"Tipo de servicio ({', '.join(VALID_SERVICES)}): "
        ).strip()
        if service_type not in VALID_SERVICES:
            valid_services = ", ".join(VALID_SERVICES)
            print(
                f"Error: tipo de servicio inválido. "
                f"Debe ser uno de: {valid_services}."
            )
            return None
        return service_type

    def _show_waiting(self) -> None:
        waiting = self.branch_queue.list_waiting()
        print("\n=== Clientes en espera ===")
        for service, tickets in waiting.items():
            print(f"{service}:")
            if tickets:
                for ticket in tickets:
                    print(f"  #{ticket.number} - {ticket.client_name}")
            else:
                print("  (sin clientes)")

    def _show_stats(self) -> None:
        print("\n=== Estadísticas ===")
        for service, count in self.branch_queue.stats().items():
            print(f"{service}: {count}")
