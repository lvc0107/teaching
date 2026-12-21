# Python: concurrencia, paralelismo y GIL

Laboratorio práctico para entrevistas de backend. Cada ejemplo es independiente, tiene comentarios en inglés y puede ejecutarse desde la terminal. Las explicaciones están en español. No hace falta utilizar cuentas AWS ni APIs externas.

## Instalación en macOS

Descomprimir el ZIP en el proyecto local (contiene sus archivos en la raíz, no una carpeta adicional). Si ya existen archivos con el mismo nombre, revisar antes de sobrescribirlos.

```bash
cd /Users/luisvargas/code/threading
python3 --version
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python 01_sequential.py
```

Recomendado: CPython 3.11–3.14 con GIL habilitado. Los ejemplos 01–07, 11–15 y common.py usan solo la biblioteca estándar y no requieren instalar dependencias. Los ejemplos 08–10 requieren NumPy y threadpoolctl; el 18 requiere httpx; los 16–17 requieren servicios locales adicionales. Las versiones de dependencias son mínimos compatibles, no un lockfile.

No nombres un archivo propio `threading.py`, `asyncio.py`, `concurrent.py`, `redis.py` o `numpy.py`: puede ocultar el módulo que intentás importar. Que el directorio del proyecto se llame `threading` no supone un problema al ejecutar los scripts desde él.

## Mapa de ejemplos

| Script | Concepto |
|---|---|
| 01_sequential.py | I/O secuencial |
| 02_threading.py | Threads manuales, start/join |
| 03_thread_pool_executor.py | Pool y reutilización de threads |
| 04_asyncio.py | Coroutines, event loop y gather |
| 05_asyncio_to_thread.py | Integración de código bloqueante |
| 06_cpu_bound_threading.py | Efecto del GIL con CPU-bound |
| 07_process_pool_executor.py | Paralelismo con procesos |
| 08_numpy_gil_release.py | Threads Python ejecutando código nativo |
| 09_native_threading.py | Threads gestionados por BLAS |
| 10_thread_oversubscription.py | Exceso de threads y contención |
| 11_race_condition.py | Reproducir una venta duplicada |
| 12_thread_lock.py | Resolver la race con un lock local |
| 13_futures.py | Resultados, excepciones y as_completed |
| 14_performance_comparison.py | Medición comparable de I/O |
| 15_sql_atomic_update.py | Dos conexiones, actualización condicional |
| 16_redis_atomic_update.py | Script Lua atómico |
| 17_dynamodb_atomic_update.py | Conditional Update |
| 18_real_http.py | Diez llamadas HTTP reales a un servidor local |

`common.py` contiene los trabajos simulados, la función CPU-bound y la medición de tiempos compartida.

## Fundamentos

- **Concurrencia:** varias tareas progresan durante un mismo intervalo de tiempo; pueden alternarse sobre un core.
- **Paralelismo:** varias tareas ejecutan instrucciones al mismo tiempo, por ejemplo en diferentes cores.
- **Proceso:** espacio de direcciones y recursos propios; puede contener múltiples threads.
- **Thread:** unidad de ejecución planificada por el sistema operativo; comparte memoria con los demás threads del proceso.
- **Coroutine:** ejecución suspendible y reanudable, administrada por un event loop. No crea un thread por sí misma.
- **I/O-bound:** el mayor tiempo se consume esperando red, disco u otro dispositivo.
- **CPU-bound:** el mayor tiempo se consume realizando cálculos.
- **Overhead:** recursos adicionales necesarios para administrar el trabajo (memoria de stacks, creación de threads/procesos, cambios de contexto, sincronización, serialización, etc.).
- **Cuello de botella:** recurso que limita el rendimiento global. Ejemplos: latencia de una API, CPU saturada, pool de conexiones lleno, GIL disputado o bloqueo de una fila de inventario.

Un proceso no está asignado necesariamente a un único core; sus threads pueden ejecutarse en distintos cores. Un core lógico normalmente ejecuta un thread de software a la vez y el planificador alterna entre threads listos; el número de threads que pueden coexistir es mucho mayor y está limitado por recursos del sistema. Un core físico con SMT puede ofrecer varios procesadores lógicos.

### El GIL

En CPython tradicional, el Global Interpreter Lock limita a un thread por intérprete la ejecución de bytecode Python en un instante dado. No es un mutex de negocio ni protege una secuencia arbitraria de operaciones. El GIL se libera durante muchas operaciones bloqueantes de I/O y algunas extensiones nativas lo liberan explícitamente.

Durante una espera de red, otro thread puede ejecutar Python. Durante un cálculo en Python puro, varios threads competirán por el GIL. El GIL no impide que código nativo que lo libera se ejecute en diferentes cores, ni que distintos procesos ejecuten Python en paralelo.

Las builds free-threaded de CPython son una excepción: pueden ejecutar bytecode de Python en paralelo sin el GIL cuando este está deshabilitado. Verificá el runtime real y la compatibilidad de extensiones. La falta de GIL no elimina las race conditions. Los resultados de rendimiento dependen de la máquina, la versión de Python y la configuración.

## Ejemplos 01–05: I/O-bound

### 01. Secuencial

```bash
python 01_sequential.py
```

Simula diez consultas de 250 ms cada una. En serie deberían tardar aproximadamente 2,5 segundos. La siguiente consulta recién empieza cuando termina la anterior. Se utiliza `time.sleep` para simular la espera de red sin depender de internet.

### 02. Threading

```bash
python 02_threading.py
```

Crea diez threads del sistema operativo y los inicia con `start()`. `join()` espera a que terminen. Como `sleep` libera el GIL, las esperas pueden superponerse y el tiempo ideal se acerca a 0,25 s. El orden de finalización puede variar. Escribimos cada resultado en una posición independiente.

El costo es administrar explícitamente los threads. Un `join` no propaga automáticamente al thread principal las excepciones de trabajadores (para eso resulta conveniente un Future).

### 03. ThreadPoolExecutor

```bash
python 03_thread_pool_executor.py
```

`concurrent.futures` pertenece a la biblioteca estándar desde Python 3.2. `ThreadPoolExecutor` utiliza threads reales de Python y administra su reutilización. `max_workers=4` limita a cuatro workers; no crea un thread por cada tarea.

Diez tareas de 0,25 s se completarán idealmente en tres tandas: 0,75 s. `map()` entrega resultados en el orden de entrada; `submit()` entrega Futures individuales. El bloque `with` espera a los workers al cerrarse. Limitar workers no limita por sí solo la cola de tareas pendientes: para producción, también considerar backpressure.

### 04. Asyncio

```bash
python 04_asyncio.py
```

`asyncio.run` crea y administra un event loop. `gather` ejecuta las diez coroutines de manera concurrente y retorna sus resultados en orden de entrada. Cada coroutine cede el control en `await asyncio.sleep(...)`, permitiendo que otras progresen durante la espera. Tiempo ideal: ~0,25 s.

Esta concurrencia es cooperativa, no paralelismo de bytecode. Un event loop ejecuta una tarea a la vez hasta que esta devuelve el control; no debe bloquearse con llamadas síncronas o cálculos prolongados.

Puede haber varios event loops, normalmente uno por thread que los ejecute; por ejemplo, cada thread puede ejecutar su propio `asyncio.run()`. No es posible ejecutar otro loop con `asyncio.run()` en un thread donde ya corre uno. No suele convenir repartir loops innecesariamente, y muchos recursos asyncio no son thread-safe.

### 05. asyncio.to_thread

```bash
python 05_asyncio_to_thread.py
```

Combina asyncio con un pool de threads. `asyncio.to_thread` delega una función bloqueante al executor por defecto del loop, sin bloquear el event loop.

Esto es útil para integrar boto3, requests o un SDK síncrono en un backend async (por ejemplo FastAPI). No convierte un cálculo Python CPU-bound en ejecución paralela en CPython con GIL. Cancelar la coroutine que espera tampoco fuerza a detener un thread que ya está trabajando.

## Ejemplos 06–07: CPU-bound

### 06. Threading y GIL

```bash
python 06_cpu_bound_threading.py
```

Ejecuta exactamente cuatro veces el mismo cálculo Python puro, primero secuencialmente y luego en un pool de cuatro threads. Ambos resultados se verifican con assert.

En CPython con GIL, no esperamos una aceleración proporcional a los cuatro cores: los threads disputan el GIL; el costo de planificación puede incluso aumentar el tiempo total. En una build free-threaded, el resultado puede ser diferente.

### 07. ProcessPoolExecutor

```bash
python 07_process_pool_executor.py
```

Cada proceso tiene su propia instancia del intérprete, su memoria y su GIL (si está habilitado). Hasta cuatro procesos pueden ejecutar los cálculos en paralelo si la CPU ofrece recursos suficientes.

La creación de procesos y la comunicación tienen overhead: se serializan argumentos y resultados, y los procesos pueden usar más memoria. En macOS, iniciar procesos mediante spawn implica importar el módulo en cada hijo. Por eso hay que usar funciones importables de nivel superior y proteger el punto de entrada con `if __name__ == "__main__":`.

El benchmark incluye el costo inicial y final del pool. Para tareas pequeñas o un entorno con CPU limitada, multiprocessing puede ser más lento. Para aumentar el tamaño de la prueba, cambiar CPU_ITERATIONS en common.py.

## Ejemplos 08–10: Código nativo y threads

### 08. NumPy con threads creados desde Python

```bash
python 08_numpy_gil_release.py
```

Se crean cuatro arrays de floats independientes y se compara `np.sin` + suma en serie frente a un ThreadPoolExecutor. NumPy ejecuta estas operaciones numéricas en código nativo compilado y puede liberar el GIL.

No se ejecuta bytecode Python durante ese trabajo, pero **el código nativo sigue en el mismo proceso Python, en el mismo thread que realizó la llamada**, salvo que la librería delegue el trabajo a otros threads. Al volver a Python, debe recuperar el GIL en un intérprete que lo utiliza.

En este ejemplo es Python quien administra los cuatro threads; el sistema operativo los planifica. No todas las funciones nativas liberan el GIL (por ejemplo, operaciones que manipulan objetos Python pueden necesitarlo). NumPy tampoco garantiza acelerar siempre: el ancho de banda de memoria puede ser el cuello de botella.

### 09. Threads creados por una librería nativa

```bash
python 09_native_threading.py
```

Se realiza una multiplicación de matrices mediante `a @ b`. No usamos threading en Python. NumPy puede delegar la operación a BLAS (OpenBLAS, MKL, Accelerate u otro backend, según la instalación).

La biblioteca nativa puede gestionar un pool de threads sin intervención de Python. `threadpoolctl.threadpool_info()` informa los pools detectados y los límites configurados; no mide el número de threads realmente activos durante una operación. Se comparan límites de uno y cuatro threads. Si tu backend no es reconocido por threadpoolctl, el límite podría no aplicarse.

### 10. Thread oversubscription

```bash
python 10_thread_oversubscription.py
```

Se combina un pool de cuatro threads Python con dos configuraciones BLAS: límite de uno y de cuatro threads. Cada worker ejecuta una multiplicación independiente. Si cada llamada dispone de su propio equipo de threads nativos, cuatro workers por cuatro threads pueden demandar hasta dieciséis unidades de ejecución de cálculo. Algunas bibliotecas comparten pools: no se puede asumir el producto exacto como número de threads creados.

Si el hardware tiene menos cores disponibles, los threads pueden competir por CPU, caché y memoria y generar más cambios de contexto. Se llama oversubscription. Puede reducir throughput y aumentar latencia, aunque el benchmark no garantiza que una configuración sea más rápida que la otra.

`threadpool_limits` se aplica fuera del pool Python porque los límites de muchas bibliotecas son globales al proceso.

## Ejemplos 11–12: Race conditions y lock

### 11. Race condition reproducible

```bash
python 11_race_condition.py
```

Dos usuarios compran la última unidad. Ambos leen stock=1; una barrera hace que los dos hayan leído antes de permitir que actualicen. Ambos registran una venta utilizando ese valor obsoleto.

Resultado: dos ventas y stock final 0. El sistema vendió de más incluso sin inventario negativo. El problema es leer, comprobar y actualizar como pasos separados sin sincronización. El GIL no lo resuelve.

### 12. Lock de Python

```bash
python 12_thread_lock.py
```

`threading.Lock` protege la sección crítica completa. Solo un thread puede leer, comprobar y descontar el inventario dentro del lock. El segundo verá stock=0.

Esto soluciona la carrera dentro de un único proceso, pero no entre múltiples workers, pods o instancias: cada proceso tendría su propio lock y su propio estado en memoria. Para inventario persistente, necesitamos un mecanismo compartido y transaccional en la base de datos.

## Ejemplo 13: Futures

```bash
python 13_futures.py
```

Un Future representa el resultado de una tarea enviada a un executor. `future.result()` espera si es necesario y propaga su excepción; `done()` indica finalización; `cancel()` intenta cancelar una tarea que aún no está ejecutándose; `exception()` permite obtener la excepción.

`as_completed` entrega Futures conforme finalizan, no en orden de envío. El script ejecuta tres tareas de duración distinta y maneja una excepción deliberada.

## Ejemplo 14: Comparación reproducible

```bash
python 14_performance_comparison.py
```

Compara el mismo número de tareas I/O y el mismo tiempo de espera para ejecución secuencial, pool de threads y asyncio. Repite cada prueba tres veces y muestra los tiempos individuales y la mediana.

| Alternativa | Tiempo ideal para 10 x 250 ms |
|---|---:|
| Secuencial | 2,50 s |
| 10 threads | 0,25 s |
| 10 coroutines | 0,25 s |

Son valores teóricos, no resultados garantizados. La mediana local es una estimación más estable que una sola ejecución, pero no es un benchmark de producción.

### Cuándo elegir cada alternativa

| Escenario | Elección habitual |
|---|---|
| Diez APIs y SDK HTTP síncrono | ThreadPoolExecutor |
| Muchas conexiones HTTP/WebSockets con I/O no bloqueante | asyncio |
| Aplicación síncrona legacy | ThreadPoolExecutor |
| SDK síncrono dentro de FastAPI async | asyncio.to_thread |
| Cálculo Python puro con GIL | ProcessPoolExecutor |
| Operaciones nativas que liberan GIL | Threads o paralelismo nativo, según mediciones |
| Control manual del ciclo de vida o sincronización | threading |

Asyncio suele usar menos memoria por tarea y evita un thread dedicado a cada espera; no necesariamente reduce el tiempo de una única llamada. Un pool de threads es una buena solución con concurrencia moderada o SDKs bloqueantes. Para 1.000 solicitudes que disparan diez llamadas, el sistema podría intentar 10.000 operaciones; en producción debemos limitar concurrencia con semáforos, pools de conexión, timeouts y backpressure. Elegí según mediciones, no según una regla absoluta.

## Ejemplos 15–17: Concurrencia distribuida y bases de datos

### 15. SQL: actualización atómica condicional

```bash
python 15_sql_atomic_update.py
```

Usa SQLite para ser completamente autocontenido, con una base temporal que se elimina al terminar. Dos threads abren conexiones de base de datos independientes; sincronizamos el inicio de ambas compras.

```sql
UPDATE products
SET stock = stock - 1
WHERE id = 123 AND stock > 0;
```

La escritura condicional y el registro de la orden ocurren en la misma transacción. Si se modificó una fila se crea la orden; si se modificaron cero, no hay stock. Un CHECK adicional impide inventario negativo.

En PostgreSQL con READ COMMITTED, cuando dos UPDATE disputan la misma fila, uno espera a que termine el otro. Si el primero confirma, el segundo reevalúa el WHERE sobre la versión actualizada, y no descuenta una unidad inexistente. Si el primero revierte, el segundo puede tener éxito. Con otros niveles de aislamiento puede existir un error de serialización que exige reintentar la transacción completa.

Otra opción en PostgreSQL es bloquear explícitamente una fila:

```sql
BEGIN;
SELECT stock FROM products WHERE id = 123 FOR UPDATE;
-- La aplicación verifica stock > 0 antes de seguir.
-- Si hay stock:
UPDATE products SET stock = stock - 1 WHERE id = 123;
-- Insertar la orden dentro de la misma transacción.
COMMIT;
-- Si no hay stock, terminar con ROLLBACK sin efectuar la venta.
```

La actualización condicional suele ser mejor para una regla sencilla porque evita un viaje adicional a la base y el bloqueo explícito; también puede formar parte de una transacción de varias sentencias. El bloqueo explícito ayuda cuando hay lógica más compleja dependiente de la lectura. Ambos mecanismos pueden generar contención sobre un producto popular. Mantener transacciones cortas; no esperar a un proveedor de pagos bajo un lock de fila.

SQLite serializa escritores a nivel de base de datos (no usa SELECT FOR UPDATE ni tiene exactamente la misma granularidad de locks que PostgreSQL). El ejemplo prueba la propiedad de negocio, no el rendimiento de PostgreSQL.

### 16. Redis: atomicidad con Lua

Requiere un Redis local desechable:

```bash
docker run --rm -d --name threading-redis-demo -p 127.0.0.1:6379:6379 redis:7-alpine
python 16_redis_atomic_update.py
docker stop threading-redis-demo
```

Si el puerto ya está ocupado, no usar un servidor de producción: asignar otro puerto al contenedor y configurar REDIS_URL para la prueba.

Redis ejecuta el script Lua sin intercalar comandos de otros clientes. El script obtiene el stock, comprueba que sea mayor que cero y decrementa. El ejemplo abre dos clientes, usa una clave aleatoria con TTL y la borra al terminar.

Alternativa: WATCH + MULTI/EXEC (optimistic locking, requiere reintentar al detectar conflicto). Un DECR aislado no basta: puede producir stock negativo. GET seguido de DECR tampoco es una operación atómica conjunta.

El script evita la doble venta en una misma clave, pero durante su ejecución bloquea la ejecución de otros comandos en esa instancia. Un script largo puede volverse un cuello de botella general. Atomicidad de ejecución no significa rollback automático ante todos los errores ni durabilidad equivalente a una transacción PostgreSQL. Redis Cluster, replicación y failover añaden consideraciones de diseño.

### 17. DynamoDB: Conditional Update

Iniciar DynamoDB Local (sin cuentas ni credenciales AWS reales):

```bash
docker run --rm -d --name threading-dynamodb-demo -p 127.0.0.1:8000:8000 amazon/dynamodb-local -jar DynamoDBLocal.jar -inMemory -sharedDb
python 17_dynamodb_atomic_update.py
docker stop threading-dynamodb-demo
```

Si el contenedor acaba de arrancar, esperar a que esté listo. El script apunta explícitamente a localhost y utiliza credenciales ficticias. Crea una tabla aleatoria y la elimina al terminar.

La API update_item combina:

```python
UpdateExpression="SET stock = stock - :one"
ConditionExpression="stock >= :one"
```

DynamoDB verifica la condición y efectúa la modificación de forma atómica en ese ítem. El segundo comprador recibe ConditionalCheckFailedException (no es un error transitorio que se deba reintentar sin analizar). Para modificar varios ítems de forma transaccional, existe TransactWriteItems; una clave muy disputada puede convertirse en un cuello de botella.

**Nota sobre pagos:** ninguno de los ejemplos garantiza por sí solo que un proveedor externo no cobre dos veces. Para reintentos de una misma compra se requiere una idempotency key única, persistir el resultado y devolverlo ante un reintento; si el pago es externo, coordinar su clave de idempotencia y el estado de la orden (por ejemplo mediante estados y outbox). Una transacción SQL no puede revertir automáticamente un cobro realizado fuera de la base.

## Ejemplo 18: HTTP real, sin internet

```bash
python 18_real_http.py
```

Levanta temporalmente un servidor HTTP local en un puerto libre. Cada endpoint responde después de 250 ms. Compara diez consultas secuenciales, ThreadPoolExecutor con httpx.Client y asyncio con httpx.AsyncClient. Los tres recuperan exactamente los mismos JSON. No consume servicios externos; el servidor también tiene sus propios threads para atender solicitudes. Los tiempos pueden verse afectados por el backlog TCP y el costo de crear las conexiones y los clientes.

## Verificación

Los scripts incluyen assert para los resultados cuando corresponde. Ejecutá cada ejemplo desde la raíz del proyecto. Para verificar sintaxis de todos:

```bash
python -m compileall -q .
```

Los benchmarks son educativos y no simulan todos los costos de un servicio productivo.

### Pruebas realizadas al preparar este laboratorio

Con CPython 3.12.16, NumPy 2.3.5, OpenBLAS y nueve CPUs lógicas se ejecutaron correctamente los ejemplos 01–15 y 18. En el benchmark simulado (14), las medianas fueron 2,502 s secuencial, 0,253 s con threads y 0,251 s con asyncio. En SQL se obtuvo una sola orden, stock cero. Se compiló la sintaxis de los 18 scripts. Los ejemplos 16 y 17 no se ejecutaron contra Redis o DynamoDB Local porque estos servicios y sus clientes no estaban instalados en el entorno de prueba.
