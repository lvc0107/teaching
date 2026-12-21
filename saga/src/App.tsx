import { useMemo, useState } from 'react'
import './App.css'

type ServiceStatus = 'healthy' | 'degraded' | 'down'
type ServiceId = 'gateway' | 'cognito' | 'lambda' | 'provider' | 'dynamo' | 'streams' | 'relay' | 'eventbridge' | 'sns' | 'sqsNotify' | 'lambdaNotify' | 'notificationChannel' | 'sqsAnalytics' | 'lambdaAnalytics' | 'cloudwatch'
type FlowStep = 'idle' | 'user' | ServiceId | 'response' | 'complete'
type FlowResult = 'idle' | 'running' | 'success' | 'partial' | 'failed'

type Service = {
  id: ServiceId
  name: string
  kind: string
  description: string
  icon: string
}

type Payment = {
  id: string
  recipient: string
  amount: number
  time: string
  status: 'Aceptado' | 'Rechazado'
}

const services: Service[] = [
  { id: 'gateway', name: 'API Gateway', kind: 'Entrada', description: 'Cuotas, validación de solicitud y enrutamiento', icon: '⇄' },
  { id: 'cognito', name: 'Cognito', kind: 'Identidad', description: 'Verifica la identidad y el token del usuario', icon: '♙' },
  { id: 'lambda', name: 'Lambda de pagos', kind: 'Orquestación', description: 'Reglas básicas, idempotencia y coordinación', icon: 'λ' },
  { id: 'provider', name: 'Proveedor externo', kind: 'Validación bloqueante', description: 'Riesgo y autorización antes de confirmar', icon: '◎' },
  { id: 'dynamo', name: 'DynamoDB', kind: 'Persistencia', description: 'Transacción atómica: ledger + outbox', icon: '▤' },
  { id: 'streams', name: 'DynamoDB Streams', kind: 'Cambios confirmados', description: 'Detecta la nueva entrada del outbox', icon: '≋' },
  { id: 'relay', name: 'Lambda relay', kind: 'Publicador independiente', description: 'Convierte el outbox en un evento de dominio', icon: 'λ' },
  { id: 'eventbridge', name: 'EventBridge', kind: 'Regla de enrutamiento', description: 'La regla PaymentCompleted publica al tema SNS', icon: '⌘' },
  { id: 'sns', name: 'SNS · PaymentCompleted', kind: 'Tema de eventos', description: 'Suscrito por las colas de notificaciones y análisis', icon: '◉' },
  { id: 'sqsNotify', name: 'SQS Notificaciones', kind: 'Cola duradera', description: 'Aísla y reintenta tareas de notificación', icon: '☷' },
  { id: 'lambdaNotify', name: 'Lambda notificaciones', kind: 'Worker independiente', description: 'Prepara avisos para emisor y destinatario', icon: 'λ' },
  { id: 'notificationChannel', name: 'Canal de entrega', kind: 'Push / In-app', description: 'Entrega el evento a las sesiones de Alice y Bob', icon: '↗' },
  { id: 'sqsAnalytics', name: 'SQS Análisis', kind: 'Cola duradera', description: 'Cola separada para análisis y actividad', icon: '☷' },
  { id: 'lambdaAnalytics', name: 'Worker de análisis', kind: 'Consumidor independiente', description: 'Actualiza actividad y métricas de producto', icon: '⌁' },
  { id: 'cloudwatch', name: 'CloudWatch', kind: 'Observabilidad', description: 'Métricas, logs y alarmas', icon: '◔' },
]

const initialStatuses: Record<ServiceId, ServiceStatus> = {
  gateway: 'healthy', cognito: 'healthy', lambda: 'healthy', provider: 'healthy', dynamo: 'healthy',
  streams: 'healthy', relay: 'healthy', eventbridge: 'healthy', sns: 'healthy', sqsNotify: 'healthy',
  lambdaNotify: 'healthy', notificationChannel: 'healthy', sqsAnalytics: 'healthy', lambdaAnalytics: 'healthy', cloudwatch: 'healthy',
}

const statusNames: Record<ServiceStatus, string> = {
  healthy: 'Operativo', degraded: 'Degradado', down: 'Caído',
}

const synchronousServices: ServiceId[] = ['gateway', 'cognito', 'lambda', 'provider', 'dynamo']

const formatMoney = (value: number) => new Intl.NumberFormat('es-US', {
  style: 'currency', currency: 'USD', minimumFractionDigits: 2,
}).format(value)

function ServiceNode({
  service,
  status,
  onClick,
  activity,
}: {
  service: Service
  status: ServiceStatus
  onClick: () => void
  activity?: 'active' | 'visited' | 'failed'
}) {
  return (
    <button className={`service-node ${status}${activity ? ` flow-${activity}` : ''}`} onClick={onClick} type="button" aria-label={`${service.name}: ${statusNames[status]}${activity === 'active' ? ', procesando pago' : activity === 'visited' ? ', paso completado' : ''}. Configurar estado`}>
      <span className={`service-icon icon-${service.id}`}>{service.icon}</span>
      <span className="service-copy">
        <span className="service-kind">{service.kind}</span>
        <strong>{service.name}</strong>
        <span className="service-description">{service.description}</span>
      </span>
      <span className="node-status"><i />{statusNames[status]}</span>
      {activity && <span className="flow-indicator">{activity === 'active' ? 'Procesando' : activity === 'failed' ? 'Error' : 'Listo'}</span>}
      <span className="node-config" aria-hidden="true">···</span>
    </button>
  )
}

function App() {
  const [statuses, setStatuses] = useState(initialStatuses)
  const [selectedService, setSelectedService] = useState<ServiceId | null>(null)
  const [recipient, setRecipient] = useState('Bob')
  const [amount, setAmount] = useState('25.00')
  const [note, setNote] = useState('Pizza 🍕')
  const [processing, setProcessing] = useState(false)
  const [flowStep, setFlowStep] = useState<FlowStep>('idle')
  const [flowResult, setFlowResult] = useState<FlowResult>('idle')
  const [flowVisited, setFlowVisited] = useState<ServiceId[]>([])
  const [flowFailedServices, setFlowFailedServices] = useState<ServiceId[]>([])
  const [flowMessage, setFlowMessage] = useState('Completa el pago de prueba para ver cada componente activarse.')
  const [toast, setToast] = useState('')
  const [payments, setPayments] = useState<Payment[]>([
    { id: 'PAY-8F2A', recipient: 'Bob', amount: 25, time: 'hace 2 min', status: 'Aceptado' },
    { id: 'PAY-7D19', recipient: 'Carla', amount: 12.5, time: 'hace 18 min', status: 'Aceptado' },
    { id: 'PAY-6C04', recipient: 'Diego', amount: 48, time: 'hace 1 h', status: 'Aceptado' },
  ])
  const [paymentCount, setPaymentCount] = useState(128)
  const [eventCount, setEventCount] = useState(1284)

  const operationalCount = useMemo(() => Object.values(statuses).filter((status) => status === 'healthy').length, [statuses])
  const selected = services.find((service) => service.id === selectedService)

  const activityFor = (serviceId: ServiceId): 'active' | 'visited' | 'failed' | undefined => {
    if (flowFailedServices.includes(serviceId)) return 'failed'
    if (serviceId === 'cloudwatch' && statuses.cloudwatch === 'down' && flowStep === 'complete' && flowResult !== 'idle') return 'failed'
    if (flowStep === serviceId && flowResult === 'failed') return 'failed'
    if (flowStep === serviceId && flowResult === 'running') return 'active'
    if (flowVisited.includes(serviceId)) return 'visited'
    return undefined
  }

  const wait = (milliseconds: number) => new Promise<void>((resolve) => window.setTimeout(resolve, milliseconds))

  const changeStatus = (serviceId: ServiceId, status: ServiceStatus) => {
    if (processing || flowResult === 'running') {
      setToast('Espera a que termine el recorrido antes de cambiar estados.')
      window.setTimeout(() => setToast(''), 3000)
      return
    }
    setStatuses((current) => ({ ...current, [serviceId]: status }))
    setToast(`${services.find((service) => service.id === serviceId)?.name}: ${statusNames[status].toLowerCase()}`)
    window.setTimeout(() => setToast(''), 3000)
  }

  const cycleStatus = (serviceId: ServiceId) => {
    const current = statuses[serviceId]
    const next: ServiceStatus = current === 'healthy' ? 'down' : current === 'down' ? 'degraded' : 'healthy'
    changeStatus(serviceId, next)
  }

  const simulatePayment = async () => {
    const numericAmount = Number(amount)
    if (!recipient.trim() || !Number.isFinite(numericAmount) || numericAmount <= 0) {
      setToast('Ingresa un destinatario y un monto válido.')
      window.setTimeout(() => setToast(''), 3000)
      return
    }

    setProcessing(true)
    setFlowResult('running')
    setFlowVisited([])
    setFlowFailedServices([])
    setFlowStep('user')
    setFlowMessage('Alice inicia el pago. La solicitud entra al sistema…')
    setSelectedService(null)

    const recipientName = recipient.trim()
    const transactionId = `PAY-${Math.random().toString(16).slice(2, 6).toUpperCase()}`
    const visit = async (step: ServiceId, action: string) => {
      setFlowStep(step)
      setFlowMessage(action)
      await wait(statuses[step] === 'degraded' ? 850 : 450)
      if (statuses[step] === 'down') {
        setFlowFailedServices((current) => current.includes(step) ? current : [...current, step])
        setFlowMessage(synchronousServices.includes(step)
          ? `El pago no se acepta: ${services.find((service) => service.id === step)?.name} no está disponible.`
          : `El pago sigue aceptado; ${services.find((service) => service.id === step)?.name} está caído y su tarea queda pendiente.`)
        return false
      }
      setFlowVisited((current) => [...current, step])
      return true
    }

    await wait(300)
    const synchronousSteps: Array<[ServiceId, string]> = [
      ['gateway', 'API Gateway aplica cuotas, valida la solicitud y la enruta.'],
      ['cognito', 'Cognito valida la identidad y los permisos de Alice.'],
      ['lambda', 'Lambda aplica reglas básicas, clave idempotente y coordina las dependencias.'],
      ['provider', 'El proveedor externo realiza la verificación de riesgo y autorización requerida.'],
      ['dynamo', 'DynamoDB guarda el ledger y el outbox en una sola transacción atómica.'],
    ]

    for (const [step, action] of synchronousSteps) {
      if (!await visit(step, action)) {
        const failedPayment: Payment = { id: transactionId, recipient: recipientName, amount: numericAmount, time: 'ahora', status: 'Rechazado' }
        setPayments((current) => [failedPayment, ...current].slice(0, 5))
        setFlowResult('failed')
        setFlowStep(step)
        setToast(`Pago rechazado: ${services.find((service) => service.id === step)?.name} está caído.`)
        setProcessing(false)
        window.setTimeout(() => setToast(''), 4200)
        return
      }
    }

    setPaymentCount((current) => current + 1)
    const completedPayment: Payment = { id: transactionId, recipient: recipientName, amount: numericAmount, time: 'ahora', status: 'Aceptado' }
    setPayments((current) => [completedPayment, ...current].slice(0, 5))
    setFlowStep('response')
    setFlowMessage('DynamoDB confirma ledger + outbox. API Gateway devuelve la aceptación del pago a Alice.')
    setProcessing(false)
    await wait(350)

    const eventSteps: Array<[ServiceId, string]> = [
      ['streams', 'DynamoDB Streams detecta el registro nuevo del outbox.'],
      ['relay', 'La Lambda relay lee el outbox y publica el evento; no procesa el pago.'],
      ['eventbridge', 'EventBridge enruta PaymentCompleted según sus reglas.'],
      ['sns', 'SNS entrega el evento a las suscripciones correspondientes.'],
    ]

    let asyncCompleted = true
    let eventBusReady = true
    let notificationSucceeded = false
    let asyncFailure: { serviceId: ServiceId; sharedPath: boolean } | null = null
    for (const [step, action] of eventSteps) {
      if (!await visit(step, action)) {
        asyncCompleted = false
        eventBusReady = false
        asyncFailure = { serviceId: step, sharedPath: true }
        break
      }
      if (step === 'eventbridge') setEventCount((current) => current + 1)
    }

    if (eventBusReady) {
      const workerBranches: Array<Array<[ServiceId, string]>> = [
        [
          ['sqsNotify', 'La cola SQS de notificaciones acepta el mensaje de forma duradera.'],
          ['lambdaNotify', 'El worker de notificaciones prepara los avisos; va aparte del pago.'],
        ],
        [
          ['sqsAnalytics', 'La cola SQS de análisis recibe su propia copia del evento.'],
          ['lambdaAnalytics', 'El worker actualiza actividad y métricas de producto independientemente.'],
        ],
      ]

      for (const branch of workerBranches) {
        for (const [step, action] of branch) {
          if (!await visit(step, action)) {
            asyncCompleted = false
            asyncFailure ??= { serviceId: step, sharedPath: false }
            break
          }
          if (step === 'lambdaNotify') notificationSucceeded = true
        }
      }

      if (notificationSucceeded) {
        if (!await visit('notificationChannel', 'El canal entrega el aviso por Push / in-app a Alice y Bob.')) {
          asyncCompleted = false
          asyncFailure ??= { serviceId: 'notificationChannel', sharedPath: false }
        }
      }
    }

    setFlowStep('cloudwatch')
    setFlowMessage(statuses.cloudwatch === 'down'
      ? 'El pago siguió su curso. CloudWatch no está disponible para registrar métricas.'
      : asyncCompleted
      ? 'CloudWatch registra el recorrido. ¡Camino exitoso completado!'
        : asyncFailure?.sharedPath
          ? (['streams', 'relay', 'eventbridge'] as ServiceId[]).includes(asyncFailure.serviceId)
            ? `CloudWatch registra la incidencia en ${services.find((service) => service.id === asyncFailure.serviceId)?.name}. El outbox conserva el evento para reintento; el pago no se revierte.`
            : 'CloudWatch registra una incidencia de entrega en SNS. El pago no se revierte y las colas no se activan en este intento.'
          : `CloudWatch registra la incidencia de ${services.find((service) => service.id === asyncFailure?.serviceId)?.name}. La otra rama asíncrona continúa independiente.`)
    await wait(statuses.cloudwatch === 'degraded' ? 800 : 400)
    if (statuses.cloudwatch !== 'down') setFlowVisited((current) => [...current, 'cloudwatch'])
    setFlowResult(asyncCompleted ? 'success' : 'partial')
    setFlowStep('complete')

    const syncDegraded = synchronousServices.some((id) => statuses[id] === 'degraded')
    const asyncDegraded = (['streams', 'relay', 'eventbridge', 'sns', 'sqsNotify', 'lambdaNotify', 'notificationChannel', 'sqsAnalytics', 'lambdaAnalytics'] as ServiceId[]).some((id) => statuses[id] === 'degraded')
    setToast(!asyncCompleted
      ? asyncFailure?.sharedPath
        ? (['streams', 'relay', 'eventbridge'] as ServiceId[]).includes(asyncFailure.serviceId)
          ? `Pago aceptado. Falló ${services.find((service) => service.id === asyncFailure.serviceId)?.name}; el outbox conserva el evento para reintento.`
          : 'Pago aceptado. SNS no pudo entregar el evento en este intento; el pago no se revierte.'
        : `Pago aceptado. Falló ${services.find((service) => service.id === asyncFailure?.serviceId)?.name}; la otra rama sigue independiente.`
      : asyncDegraded
        ? `¡Pago de ${formatMoney(numericAmount)} aceptado! Los eventos presentan latencia.`
        : syncDegraded
          ? `¡Pago de ${formatMoney(numericAmount)} aceptado con latencia!`
          : `¡Pago de ${formatMoney(numericAmount)} enviado a ${recipientName}!`)
    setProcessing(false)
    window.setTimeout(() => setToast(''), 4200)
  }

  const resetSimulation = () => {
    setStatuses(initialStatuses)
    setSelectedService(null)
    setFlowStep('idle')
    setFlowResult('idle')
    setFlowVisited([])
    setFlowFailedServices([])
    setFlowMessage('Completa el pago de prueba para ver cada componente activarse.')
    setProcessing(false)
    setToast('Todos los componentes se restablecieron.')
    window.setTimeout(() => setToast(''), 3000)
  }

  const serviceById = (id: ServiceId) => services.find((service) => service.id === id)!

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#inicio" aria-label="FlowPay inicio">
          <span className="brand-mark"><span>f</span></span>
          <span>flowpay<span className="brand-dot">.</span><small>PAGOS PERSONA A PERSONA</small></span>
        </a>
        <div className="workspace-switcher">
          <span className="workspace-avatar">D</span>
          <span><strong>Espacio de demostración</strong><small>Entorno educativo</small></span>
          <span className="chevron">⌄</span>
        </div>
        <p className="nav-label">PLATAFORMA</p>
        <nav className="main-nav" aria-label="Navegación principal">
          <a className="nav-item active" href="#inicio"><span>▦</span>Vista general</a>
          <a className="nav-item" href="#arquitectura"><span>⌘</span>Arquitectura</a>
          <a className="nav-item" href="#transacciones"><span>⇄</span>Transacciones</a>
          <a className="nav-item" href="#eventos"><span>⌁</span>Eventos <span className="nav-count">3</span></a>
        </nav>
        <p className="nav-label services-label">SERVICIOS CLOUD</p>
        <nav className="service-nav" aria-label="Servicios cloud">
          {services.map((service) => (
            <button key={service.id} className="nav-item" type="button" onClick={() => setSelectedService(service.id)}>
              <span className="mini-service-icon">{service.icon}</span>{service.name}
              <i className={`nav-health ${statuses[service.id]}`} />
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="learn-card"><span className="learn-spark">✦</span><strong>Aprende haciendo</strong><p>Simula fallas y observa cómo afectan el flujo de pagos.</p><a href="#arquitectura">Explorar arquitectura <span>→</span></a></div>
          <div className="profile-row"><span className="profile-avatar">AL</span><span><strong>Alice Lee</strong><small>Administrador</small></span><button aria-label="Opciones de perfil">···</button></div>
        </div>
      </aside>

      <main className="main-content" id="inicio">
        <header className="topbar">
          <div className="breadcrumbs"><span>Espacio</span><b>/</b><strong>Vista general</strong></div>
          <div className="topbar-actions"><span className="environment-pill"><i /> SIMULACIÓN ACTIVA</span><button className="icon-button" aria-label="Notificaciones">♧<i /></button><span className="top-avatar">AL</span></div>
        </header>

        <div className="page-wrap">
          <section className="welcome-row">
            <div><p className="eyebrow">DOMINGO, 20 DE DICIEMBRE DE 2026 <span>·</span> ENTORNO DE PRUEBA</p><h1>¡Hola, Alice! <span className="wave">✳</span></h1><p className="welcome-subtitle">Este es el pulso de tu sistema de pagos hoy.</p></div>
            <button className="button button-secondary reset-button" onClick={resetSimulation} disabled={processing || flowResult === 'running'}><span>↻</span> Reiniciar simulación</button>
          </section>

          <section className="metrics-grid" aria-label="Métricas de la simulación">
            <article className="metric-card"><div className="metric-top"><span>Componentes operativos</span><span className="metric-icon green">⌁</span></div><div className="metric-number">{operationalCount}<span> / 15</span></div><div className="metric-foot"><span className="metric-indicator"><i />{operationalCount === 15 ? 'Todo funciona correctamente' : 'Revisa los componentes'}</span></div><div className="metric-progress"><span style={{ width: `${(operationalCount / 15) * 100}%` }} /></div></article>
            <article className="metric-card"><div className="metric-top"><span>Pagos aceptados</span><span className="metric-icon purple">⇄</span></div><div className="metric-number">{paymentCount.toLocaleString('es-US')}<span className="metric-change">↗ 12.8%</span></div><div className="metric-foot">En esta sesión de prueba</div><div className="sparkline" aria-hidden="true"><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /></div></article>
            <article className="metric-card"><div className="metric-top"><span>Eventos publicados</span><span className="metric-icon blue">⌘</span></div><div className="metric-number">{eventCount.toLocaleString('es-US')}</div><div className="metric-foot"><span className="live-dot" /> EventBridge <span className="foot-divider">·</span> últimos 30 días</div><div className="sparkline blue-bars" aria-hidden="true"><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /></div></article>
          </section>

          <section className="architecture-section" id="arquitectura">
            <div className="section-heading"><div><div className="title-line"><span className="section-icon">⌘</span><h2>Arquitectura del sistema</h2><span className="demo-chip">PRUEBA</span></div><p>Flujo de un pago entre Alice y Bob. Haz clic en un servicio para cambiar su estado.</p></div><button className="text-button" onClick={() => setSelectedService('cloudwatch')}>Ver métricas <span>↗</span></button></div>
            <div className="architecture-card">
              <div className={`flow-status ${flowResult}`} aria-live="polite"><span className={`flow-status-icon ${flowResult}`}>{flowResult === 'running' ? '◌' : flowResult === 'success' ? '✓' : flowResult === 'partial' || flowResult === 'failed' ? '!' : '↗'}</span><span className="flow-status-copy"><strong>{flowResult === 'running' ? flowStep === 'user' || synchronousServices.includes(flowStep as ServiceId) ? 'Pago en curso' : 'Pago aceptado · tareas asíncronas' : flowResult === 'success' ? 'Camino exitoso completado' : flowResult === 'partial' ? 'Pago aceptado · incidencia asíncrona' : flowResult === 'failed' ? 'Pago detenido' : 'Recorrido del pago'}</strong><small>{flowMessage}</small></span>{flowResult === 'running' && <span className="flow-spinner" aria-hidden="true" />}</div>
              <div className={`journey-track ${flowResult}`} aria-label="Etapas del recorrido del pago">
                {[
                  ['user', 'Alice'], ['gateway', 'API Gateway'], ['cognito', 'Cognito'], ['lambda', 'Lambda'],
                  ['provider', 'Proveedor externo'], ['dynamo', 'DynamoDB'], ['response', 'Respuesta'],
                  ['streams', 'Streams'], ['relay', 'Lambda relay'], ['eventbridge', 'EventBridge'], ['sns', 'SNS'],
                  ['sqsNotify', 'SQS avisos'], ['lambdaNotify', 'Worker avisos'], ['notificationChannel', 'Entrega'], ['sqsAnalytics', 'SQS análisis'],
                  ['lambdaAnalytics', 'Worker análisis'], ['cloudwatch', 'CloudWatch'],
                ].map(([step, label], index) => {
                  const isCurrent = flowStep === step && flowResult === 'running'
                  const isFailed = flowFailedServices.includes(step as ServiceId)
                    || (flowStep === step && flowResult === 'failed')
                    || (step === 'cloudwatch' && statuses.cloudwatch === 'down' && flowStep === 'complete' && flowResult !== 'idle')
                  const isComplete = step === 'user'
                    ? (flowResult === 'running' ? flowStep !== 'user' : flowVisited.length > 0 || flowResult === 'success' || flowResult === 'partial' || flowResult === 'failed')
                    : step === 'response'
                      ? flowVisited.includes('dynamo')
                      : flowVisited.includes(step as ServiceId)
                  return <span className={`journey-step ${isCurrent ? 'current' : ''} ${isFailed ? 'failed' : ''} ${isComplete ? 'done' : ''}`} key={step}><i>{isComplete ? '✓' : isFailed ? '!' : index + 1}</i><span>{label}</span></span>
                })}
              </div>
              <div className="flow-caption"><span className="flow-dot" /> FLUJO SÍNCRONO · RESPUESTA AL USUARIO <span className="flow-caption-line" /> <span className="flow-time">incluye autorización externa</span></div>
              <div className="sync-flow">
                <div className={`user-entry ${flowStep === 'user' && flowResult === 'running' ? 'flow-active' : flowResult !== 'idle' && flowResult !== 'failed' && (flowStep !== 'user' || flowVisited.length > 0) ? 'flow-visited' : ''}`}><span className="entry-avatar">AL</span><span><strong>Alice</strong><small>Envía {formatMoney(Number(amount) || 0)}</small></span><i>INICIO</i></div>
                <span className={`connector ${flowVisited.includes('gateway') ? 'flow-passed' : ''} ${flowStep === 'gateway' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span>
                <ServiceNode service={serviceById('gateway')} status={statuses.gateway} activity={activityFor('gateway')} onClick={() => setSelectedService('gateway')} />
                <span className={`connector ${flowVisited.includes('cognito') ? 'flow-passed' : ''} ${flowStep === 'cognito' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span>
                <ServiceNode service={serviceById('cognito')} status={statuses.cognito} activity={activityFor('cognito')} onClick={() => setSelectedService('cognito')} />
                <span className={`connector ${flowVisited.includes('lambda') ? 'flow-passed' : ''} ${flowStep === 'lambda' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span>
                <ServiceNode service={serviceById('lambda')} status={statuses.lambda} activity={activityFor('lambda')} onClick={() => setSelectedService('lambda')} />
                <span className={`connector ${flowVisited.includes('provider') ? 'flow-passed' : ''} ${flowStep === 'provider' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span>
                <ServiceNode service={serviceById('provider')} status={statuses.provider} activity={activityFor('provider')} onClick={() => setSelectedService('provider')} />
                <span className={`connector ${flowVisited.includes('dynamo') ? 'flow-passed' : ''} ${flowStep === 'dynamo' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span>
                <ServiceNode service={serviceById('dynamo')} status={statuses.dynamo} activity={activityFor('dynamo')} onClick={() => setSelectedService('dynamo')} />
                <span className={`connector ${flowVisited.includes('dynamo') ? 'flow-passed' : ''} ${flowStep === 'response' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span>
                <div className={`response-node ${flowStep === 'response' && flowResult === 'running' ? 'flow-active' : flowVisited.includes('dynamo') ? 'flow-visited' : ''}`}><span>✓</span><strong>201 CREATED</strong><small>Pago aceptado</small></div>
              </div>
              <div className="async-divider"><span /><span className="async-label">PUBLICACIÓN DURADERA DEL EVENTO · DESPUÉS DE CONFIRMAR EL PAGO</span><span /></div>
              <div className="async-spine" id="eventos">
                <ServiceNode service={serviceById('streams')} status={statuses.streams} activity={activityFor('streams')} onClick={() => setSelectedService('streams')} />
                <span className={`connector async-connector ${flowVisited.includes('streams') ? 'flow-passed' : ''} ${flowStep === 'relay' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span>
                <ServiceNode service={serviceById('relay')} status={statuses.relay} activity={activityFor('relay')} onClick={() => setSelectedService('relay')} />
                <span className={`connector async-connector labeled-connector ${flowVisited.includes('relay') ? 'flow-passed' : ''} ${flowStep === 'eventbridge' && flowResult === 'running' ? 'flow-current' : ''}`} data-label="PutEvents"><i /></span>
                <ServiceNode service={serviceById('eventbridge')} status={statuses.eventbridge} activity={activityFor('eventbridge')} onClick={() => setSelectedService('eventbridge')} />
                <span className={`connector async-connector labeled-connector ${flowVisited.includes('eventbridge') ? 'flow-passed' : ''} ${flowStep === 'sns' && flowResult === 'running' ? 'flow-current' : ''}`} data-label="regla: PaymentCompleted"><i /></span>
                <ServiceNode service={serviceById('sns')} status={statuses.sns} activity={activityFor('sns')} onClick={() => setSelectedService('sns')} />
              </div>
              <div className="subscription-area">
                <div className="branch-label"><span>SUSCRIPCIONES DEL TEMA SNS · PaymentCompleted</span><small>Una falla en una rama no revierte el pago aceptado.</small></div>
                <svg className="subscription-lines" viewBox="0 0 1000 52" preserveAspectRatio="none" role="img" aria-label="SNS entrega el evento a dos colas SQS independientes">
                  <defs><marker id="subscription-arrow" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z" fill="#8e7cdb" /></marker></defs>
                  <path d="M910 2 V17 H250 V46 M910 17 H750 V46" fill="none" stroke="#9b8cdf" strokeWidth="2" strokeDasharray="5 4" markerEnd="url(#subscription-arrow)" />
                  <circle cx="910" cy="17" r="3" fill="#8e7cdb" />
                </svg>
                <div className="worker-branches">
                  <div className="worker-branch"><span className="branch-name">AVISOS</span><ServiceNode service={serviceById('sqsNotify')} status={statuses.sqsNotify} activity={activityFor('sqsNotify')} onClick={() => setSelectedService('sqsNotify')} /><span className={`connector async-connector ${flowVisited.includes('sqsNotify') ? 'flow-passed' : ''} ${flowStep === 'lambdaNotify' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span><ServiceNode service={serviceById('lambdaNotify')} status={statuses.lambdaNotify} activity={activityFor('lambdaNotify')} onClick={() => setSelectedService('lambdaNotify')} /><span className={`connector async-connector ${flowVisited.includes('lambdaNotify') ? 'flow-passed' : ''} ${flowStep === 'notificationChannel' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span><ServiceNode service={serviceById('notificationChannel')} status={statuses.notificationChannel} activity={activityFor('notificationChannel')} onClick={() => setSelectedService('notificationChannel')} /></div>
                  <div className="worker-branch"><span className="branch-name">ACTIVIDAD / ANÁLISIS</span><ServiceNode service={serviceById('sqsAnalytics')} status={statuses.sqsAnalytics} activity={activityFor('sqsAnalytics')} onClick={() => setSelectedService('sqsAnalytics')} /><span className={`connector async-connector ${flowVisited.includes('sqsAnalytics') ? 'flow-passed' : ''} ${flowStep === 'lambdaAnalytics' && flowResult === 'running' ? 'flow-current' : ''}`}><i /></span><ServiceNode service={serviceById('lambdaAnalytics')} status={statuses.lambdaAnalytics} activity={activityFor('lambdaAnalytics')} onClick={() => setSelectedService('lambdaAnalytics')} /></div>
                </div>
              </div>
              <div className={`notification-delivery ${flowVisited.includes('notificationChannel') ? 'delivered' : ''}`}>
                <span className="delivery-label">ENTREGA PUSH / IN-APP</span>
                <div className="delivery-user"><span className="delivery-avatar alice">A</span><span><strong>Alice</strong><small>Pago enviado</small></span><i>✓</i></div>
                <span className="delivery-arrow">↗</span>
                <div className="delivery-user"><span className="delivery-avatar bob">B</span><span><strong>Bob</strong><small>Pago recibido</small></span><i>✓</i></div>
              </div>
              <div className="observability-row">
                <span className="observability-label">OBSERVABILIDAD</span>
                <span className="observe-connector" />
                <ServiceNode service={serviceById('cloudwatch')} status={statuses.cloudwatch} activity={activityFor('cloudwatch')} onClick={() => setSelectedService('cloudwatch')} />
                <span className="observability-note">Métricas · logs · alarmas</span>
              </div>
              <div className="architecture-footer"><span><i className="legend-dot operational" /> Operativo</span><span><i className="legend-dot degraded" /> Degradado</span><span><i className="legend-dot down" /> Caído</span><span className="architecture-hint">Selecciona un componente para cambiar su estado</span></div>
            </div>
          </section>

          <div className="lower-grid">
            <section className="panel payment-panel">
              <div className="panel-heading"><div><span className="panel-icon purple">⇄</span><div><h2>Probar un pago</h2><p>Simula una transferencia en el sistema</p></div></div><span className="mock-badge">SIN DINERO REAL</span></div>
              <div className="payment-form">
                <label>¿A quién le envías?<div className="input-wrap"><span className="input-avatar">{recipient.trim().slice(0, 1).toUpperCase() || '?'}</span><input value={recipient} onChange={(event) => setRecipient(event.target.value)} aria-label="Nombre del destinatario" placeholder="Nombre del destinatario" disabled={flowResult === 'running'} /><span className="input-at">@</span></div></label>
                <div className="form-two-col"><label>Monto<div className="amount-wrap"><span>$</span><input inputMode="decimal" value={amount} onChange={(event) => setAmount(event.target.value)} aria-label="Monto en dólares" disabled={flowResult === 'running'} /></div></label><label>Nota (opcional)<div className="note-wrap"><input value={note} onChange={(event) => setNote(event.target.value)} aria-label="Nota del pago" placeholder="¿Para qué es?" disabled={flowResult === 'running'} /><span>♡</span></div></label></div>
                <div className="payment-summary"><span>Desde <strong>•••• 4242</strong></span><span>Saldo de prueba <strong>$1,250.00</strong></span></div>
                <button className="button button-primary send-button" onClick={simulatePayment} disabled={processing || flowResult === 'running'}><span>{processing || flowResult === 'running' ? '◌' : '↗'}</span>{processing ? 'Validando y registrando pago…' : flowResult === 'running' ? 'Pago aceptado · workers activos…' : `Enviar ${formatMoney(Number(amount) || 0)}`}</button>
                <p className="disclaimer"><span>ⓘ</span> Simulación educativa. No se mueve dinero real.</p>
              </div>
            </section>

            <section className="panel transactions-panel" id="transacciones">
              <div className="panel-heading"><div><span className="panel-icon blue">↗</span><div><h2>Actividad reciente</h2><p>Transacciones recientes</p></div></div><button className="more-button" aria-label="Más opciones">···</button></div>
              <div className="transactions-list">
                {payments.slice(0, 4).map((payment, index) => <article className="transaction-row" key={payment.id}><span className={`transaction-avatar avatar-${index % 4}`}>{payment.recipient.slice(0, 1).toUpperCase()}</span><div className="transaction-main"><strong>Alice <span>→</span> {payment.recipient}</strong><small>{payment.id} <i>·</i> {payment.time}</small></div><div className="transaction-amount"><strong className={payment.status === 'Rechazado' ? 'failed-amount' : ''}>{payment.status === 'Rechazado' ? '× ' : ''}{formatMoney(payment.amount)}</strong><small className={payment.status === 'Rechazado' ? 'failed-status' : ''}><i />{payment.status}</small></div></article>)}
              </div>
              <button className="view-all-button" onClick={() => setToast('Esta vista solo muestra las transacciones de demostración.')}>Ver todas las transacciones <span>→</span></button>
            </section>
          </div>

          <footer className="page-footer"><span><span className="footer-mark">f</span> FlowPay Simulator <i>·</i> Construido para aprender, no para transaccionar.</span><button onClick={() => setSelectedService('cloudwatch')}>Estado del sistema <i className="footer-status" /> Operativo</button></footer>
        </div>
      </main>

      {selected && <div className="drawer-backdrop" onClick={() => setSelectedService(null)} role="presentation"><aside className="service-drawer" onClick={(event) => event.stopPropagation()} role="dialog" aria-modal="true" aria-label={`Configurar ${selected.name}`}><button className="drawer-close" onClick={() => setSelectedService(null)} aria-label="Cerrar">×</button><span className={`service-icon drawer-icon icon-${selected.id}`}>{selected.icon}</span><p className="drawer-eyebrow">{selected.kind}</p><h2>{selected.name}</h2><p className="drawer-description">{selected.description}</p><div className="drawer-status"><span>Estado actual</span><strong className={`status-text ${statuses[selected.id]}`}><i />{statusNames[statuses[selected.id]]}</strong></div><p className="drawer-label">CAMBIAR ESTADO</p><div className="status-options">{(['healthy', 'degraded', 'down'] as ServiceStatus[]).map((status) => <button key={status} className={`status-option ${statuses[selected.id] === status ? 'chosen' : ''}`} onClick={() => changeStatus(selected.id, status)}><i className={`legend-dot ${status}`} /><span><strong>{statusNames[status]}</strong><small>{status === 'healthy' ? 'Responde normalmente' : status === 'degraded' ? 'Responde con latencia' : 'No responde a solicitudes'}</small></span>{statuses[selected.id] === status && <b>✓</b>}</button>)}</div><div className="drawer-tip"><span>✦</span><p>{(['gateway', 'cognito', 'lambda', 'provider', 'dynamo'] as ServiceId[]).includes(selected.id) ? selected.id === 'provider' ? 'Esta dependencia externa es bloqueante: si no autoriza la operación, el pago no se confirma.' : 'Este componente participa en la respuesta síncrona. Si está caído, no se acepta el pago.' : 'Este componente procesa eventos después de aceptar el pago. Si falla, las tareas pueden esperar reintentos sin revertir el pago.'}</p></div><button className="button button-secondary drawer-cycle" onClick={() => cycleStatus(selected.id)}>Cambiar estado rápidamente <span>↻</span></button></aside></div>}

      {toast && <div className="toast-message" role="status"><span>✦</span>{toast}<button onClick={() => setToast('')} aria-label="Cerrar aviso">×</button></div>}
    </div>
  )
}

export default App
