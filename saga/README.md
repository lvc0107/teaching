# FlowPay — arquitectura de pagos

Aplicación web educativa que representa, de forma interactiva, la arquitectura cloud de una plataforma de pagos entre personas. Es una maqueta frontend: no hay backend, integración con AWS, ni movimiento de dinero real.

## Arquitectura representada

**Camino síncrono — debe responder para aceptar el pago:**

Alice → API Gateway (cuotas y enrutamiento) → Cognito (identidad) → Lambda de pagos (reglas básicas, idempotencia y coordinación) → proveedor externo (riesgo/autorización) → DynamoDB (ledger + outbox en una transacción atómica) → respuesta a Alice.

La Lambda de pagos no ejecuta todas las tareas: coordina las validaciones inmediatas y la escritura, pero Cognito, el proveedor externo, DynamoDB y los workers tienen responsabilidades separadas. El proveedor externo se trata como dependencia bloqueante en este ejemplo. Si no responde o rechaza, el pago no se registra como aceptado. La respuesta se produce después de la autorización y de guardar ledger y outbox; liquidación y tareas posteriores no forman parte de esa respuesta.

**Publicación durable y procesamiento asíncrono:**

DynamoDB Streams → Lambda relay independiente → `PutEvents` → EventBridge (regla `PaymentCompleted`) → tema SNS `PaymentCompleted` →

- Suscripción 1: SQS Notificaciones → Lambda de notificaciones → canal Push/In-app → avisos a Alice y Bob.
- Suscripción 2: SQS Análisis → worker de actividad y analítica.

Las dos ramas tienen colas y consumidores propios: un worker caído no bloquea la otra rama ni revierte un pago ya aceptado. SQS conserva mensajes para reintentos y, en un diseño completo, una DLQ recibe mensajes que agotaron sus reintentos. CloudWatch observa el recorrido. El patrón outbox ayuda a que el evento no se pierda entre guardar el pago y publicarlo.

El límite de 15 minutos de Lambda es un máximo de ejecución, no el tiempo de respuesta esperado al usuario. Las Lambdas del camino síncrono hacen trabajo corto; los workers procesan sus mensajes de manera independiente.

## Qué puedes probar

- Enviar un pago y ver cada paso del camino síncrono iluminarse en orden, incluida identidad, Lambda de coordinación y la dependencia externa bloqueante.
- Ver el registro del ledger/outbox y la respuesta a Alice antes de que arranque el trabajo asíncrono.
- Seguir Streams, Lambda relay, EventBridge y SNS; después ver por separado las ramas de notificaciones y análisis.
- Cambiar los componentes a **Operativo**, **Degradado** o **Caído**. Una falla síncrona detiene el pago; una falla en una rama asíncrona deja el pago aceptado y reporta una incidencia.
- Consultar las métricas de sesión, el historial y CloudWatch; restablecer los estados de la arquitectura.

Los componentes, métricas y transacciones se mantienen en memoria del navegador y se restablecen al recargar la página.

## Ejecutar localmente

Requisitos: Node.js y npm.

1. Instala las dependencias con `npm install`.
2. Inicia el servidor de desarrollo con `npm run dev`.
3. Abre en el navegador la dirección local indicada por Vite.

Para validar el build de producción, ejecuta `npm run build`. Para previsualizarlo localmente, usa `npm run preview`.

## Tecnologías

Vite, React y TypeScript. No se requiere configuración de credenciales AWS.
