# Threading: Race Condition Demo

Run `python main.py` to compare two threaded counters:

- The thread-safe version uses a `Lock`, so both threads complete all 100,000
  increments (200,000 total).
- The concurrent version intentionally has a race condition: threads read and
  write the shared counter without a lock, so some increments are lost. Its
  result can vary between runs and is typically less than 200.
- A bank-withdrawal example shows a check-then-act race: two threads each try
  to withdraw 80 from a balance of 100. The locked version leaves 20, while
  the intentionally unsafe version can overdraw the account to -60.
- A seat-booking example shows how two customers can both reserve one seat
  when the availability check and reservation are not protected by a lock.

## Pregunta y respuesta: `threading`, el GIL y `asyncio`

**Pregunta:** Imagina que estás diseñando un servicio en Python que necesita
consultar 10 APIs externas diferentes al mismo tiempo para armar una respuesta
única al usuario. Si un compañero sugiere usar hilos con el módulo `threading`
porque la tarea es de entrada y salida de red, ¿qué le responderías respecto
al impacto del Global Interpreter Lock en ese escenario y por qué o cuándo
preferirías usar programación asíncrona con `asyncio` en su lugar?

**Respuesta:** En ese caso, el **GIL probablemente no sería un problema
importante**: limita la ejecución simultánea de código Python en varios hilos,
pero durante una espera de red el hilo suele ceder el control. Por eso, los
hilos pueden consultar las 10 APIs concurrentemente y ser una solución simple,
especialmente si las bibliotecas HTTP que usamos son síncronas. Usaría
`concurrent.futures.ThreadPoolExecutor` en vez de gestionar hilos manualmente.

Preferiría `asyncio` si el servicio debe manejar **muchas conexiones
concurrentes**, si ya usamos bibliotecas asíncronas o si queremos controlar de
forma explícita cancelaciones, límites de concurrencia y tiempos de espera. A
cambio, hay que usar clientes compatibles con `asyncio` y evitar bloquear el
event loop. Para solo 10 consultas, no asumiría que `asyncio` será más rápido:
elegiría según las bibliotecas y el diseño del servicio.

## Ejemplo secuencial CPU-bound

Ejecutá `python 06_sequential_cpu_bound.py` para calcular cuatro tareas de CPU
una detrás de otra, sin threads ni procesos. Este es el punto de comparación
secuencial para `06_cpu_bound_threading.py`, que muestra cómo se comportan las
mismas tareas con threads bajo el GIL.