# Diccionario de Datos – Programa CONTIGO

Este diccionario resume las tablas principales relevantes para análisis
y para el Agente IA (RAG + SQL).

## Esquema `core` (núcleo de afiliación)

### core.Persona
- PersonaId (PK, int)
- TipoDocumentoId (FK -> ref.TipoDocumento)
- NumeroDocumento, ApellidoPaterno, ApellidoMaterno, Nombres
- FechaNacimiento, Sexo
- Telefono, CorreoElectronico
- UbigeoId (FK -> ref.Ubigeo)
- Direccion
- EsFallecido, FechaDefuncion
- FechaRegistro, UsuarioRegistro

### core.Hogar
- HogarId (PK, int)
- CodigoHogarSISFOH
- UbigeoId (FK -> ref.Ubigeo)
- Direccion
- FechaRegistro, UsuarioRegistro

### core.HogarMiembro
- HogarMiembroId (PK, int)
- HogarId (FK -> core.Hogar)
- PersonaId (FK -> core.Persona)
- RolEnHogar
- FechaInicio, FechaFin

### core.SolicitudAfiliacion
- SolicitudId (PK, int)
- PersonaId (FK -> core.Persona)
- FechaSolicitud
- CanalSolicitud
- NumeroExpediente
- EstadoSolicitud
- Observaciones

### core.EvaluacionAfiliacion
- EvaluacionId (PK, int)
- SolicitudId (FK -> core.SolicitudAfiliacion)
- CumpleRequisitos
- CausalNoCumplimiento
- FechaEvaluacion
- UsuarioEvaluador

### core.Beneficiario  _(tabla principal de análisis)_
- BeneficiarioId (PK, int)
- PersonaId (FK -> core.Persona)
- HogarId (FK -> core.Hogar)
- SolicitudId (FK -> core.SolicitudAfiliacion)
- CodigoUsuarioPrograma
- EstadoBeneficiarioId (FK -> ref.EstadoBeneficiario)
- FechaAltaPrograma
- FechaBajaPrograma
- MotivoBaja
- UsuarioRegistro, FechaRegistro

### core.CSE
- CSEId (PK, int)
- HogarId (FK -> core.Hogar)
- NivelCSE (NO_POBRE, POBRE, POBRE_EXTREMO)
- FuenteCSE
- FechaVigenciaDesde, FechaVigenciaHasta
- Resolucion

### core.CuentaBancaria
- CuentaId (PK, int)
- PersonaTitularId (FK -> core.Persona)
- EntidadFinanciera
- NumeroCuenta
- CCI
- EsCuentaActiva

### core.AutorizacionCobro
- AutorizacionId (PK, int)
- BeneficiarioId (FK -> core.Beneficiario)
- PersonaAutorizadaId (FK -> core.Persona)
- TipoParentescoId (FK -> ref.TipoParentesco)
- CuentaId (FK -> core.CuentaBancaria)
- EstadoAutorizacionId (FK -> ref.EstadoAutorizacion)
- FechaInicio, FechaFin
- DocumentoAutorizacion

## Esquema `padron` (padrones y pagos)

### padron.Padron
- PadronId (PK, int)
- Periodo (AAAAMM)
- Descripcion
- FechaCorte
- FechaGeneracion
- EstadoPadron
- UsuarioGeneracion

### padron.PadronDetalle
- PadronDetalleId (PK, int)
- PadronId (FK -> padron.Padron)
- BeneficiarioId (FK -> core.Beneficiario)
- UbigeoId (FK -> ref.Ubigeo)
- EstadoBeneficiarioId (FK -> ref.EstadoBeneficiario)
- TipoMovimiento (ALTA, CONTINUA, BAJA)
- MotivoMovimiento
- MontoPension

### padron.Pago
- PagoId (PK, int)
- PadronDetalleId (FK -> padron.PadronDetalle)
- FechaProgramadaPago
- FechaPago
- EstadoPago
- MontoPagado
- CanalPago

### padron.ExtornoPago
- ExtornoId (PK, int)
- PagoId (FK -> padron.Pago)
- FechaExtorno
- MotivoExtorno
- UsuarioRegistro

## Esquema `seg` (seguimiento y auditoría)

### seg.EventoSuspension
- SuspensionId (PK, int)
- BeneficiarioId (FK -> core.Beneficiario)
- TipoEventoId (FK -> ref.TipoEvento)
- Causal
- FechaInicio, FechaFin
- Resolucion

### seg.EventoDesafiliacion
- DesafiliacionId (PK, int)
- BeneficiarioId (FK -> core.Beneficiario)
- TipoEventoId
- Causal
- FechaDesafiliacion
- Resolucion

### seg.VisitaDomiciliaria
- VisitaId (PK, int)
- BeneficiarioId (FK -> core.Beneficiario)
- FechaVisita
- UsuarioVisitador
- ResultadoVisita
- Observaciones
- ActaNumero

### seg.Notificacion
- NotificacionId (PK, int)
- BeneficiarioId (FK -> core.Beneficiario)
- TipoNotificacion
- FechaEnvio
- Medio
- ReferenciaDocumento
- EstadoLectura

### seg.AuditoriaOperacion
- AuditoriaId (PK, int)
- FechaHora
- Usuario
- Operacion
- EsquemaTabla
- ClaveRegistro
- ValoresAntes
- ValoresDespues
- Origen

## Esquema `ref` (catálogos)

- ref.Ubigeo(UbigeoId, Departamento, Provincia, Distrito, Activo)
- ref.TipoDocumento
- ref.TipoParentesco
- ref.EstadoBeneficiario
- ref.EstadoAutorizacion
- ref.TipoEvento
