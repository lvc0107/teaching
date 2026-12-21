# Instrucciones del proyecto

- La interfaz y el contenido visible deben permanecer en español.
- Este proyecto es exclusivamente una simulación educativa frontend. No añadir backend, integraciones reales con AWS, credenciales ni procesamiento de dinero real.
- Mantener coherentes los estados de API Gateway, Cognito, Lambda de pagos, proveedor externo, DynamoDB/outbox, Streams, Lambda relay, EventBridge, SNS, colas SQS, workers y CloudWatch con el flujo de pagos.
- Mantener separada la validación bloqueante previa a la aceptación del pago del trabajo asíncrono posterior; una falla de un worker no debe revertir un pago aceptado.
- Priorizar accesibilidad, diseño adaptable y claridad sobre qué componentes afectan el flujo síncrono o asíncrono.
