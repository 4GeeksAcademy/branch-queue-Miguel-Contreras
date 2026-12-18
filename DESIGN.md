# Notas de diseño

## Colas separadas frente a una cola única

`BranchQueue` mantiene una `collections.deque` independiente para cada tipo de
servicio. Así, `call_next(service_type)` accede directamente a la cola
correspondiente y usa `popleft()`, una operación de tiempo constante, `O(1)`.
El orden FIFO se conserva sin trabajo adicional.

Con una única cola compartida, los clientes de servicios distintos quedarían
intercalados. Para encontrar el primer cliente de un servicio concreto habría
que recorrer la cola hasta encontrarlo, con coste `O(n)`. Además, extraer un
elemento que no está en la cabeza exigiría reorganizar o desplazar elementos
para conservar el orden, lo que añade coste y complejidad. Las colas separadas
hacen explícita la partición natural del dominio y evitan esas operaciones.

## Concurrencia en `call_next`

Sin sincronización, dos agentes que ejecuten `call_next` simultáneamente
podrían observar el mismo ticket en la cabeza antes de que uno de ellos lo
retire. Esto constituye una condición de carrera y puede provocar que el
mismo cliente sea llamado dos veces.

En una versión concurrente, `call_next` debe proteger la operación con un
`threading.Lock` global o con un lock independiente por cola de servicio. La
validación y, sobre todo, la extracción (`popleft`) deben ocurrir de forma
atómica respecto de los demás agentes. La mutación de estado que debe ocurrir
primero es retirar el ticket de la estructura compartida; solo después se debe
notificar al agente o iniciar la atención del cliente. De ese modo, una
segunda llamada nunca puede observar y retirar el mismo ticket.
