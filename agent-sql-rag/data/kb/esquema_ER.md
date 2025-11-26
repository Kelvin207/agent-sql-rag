# Esquema Entidad–Relación – Resumen

## Núcleo persona / hogar / beneficiario

Persona (core.Persona)  
  ├─ 1:N HogarMiembro (core.HogarMiembro)  
  ├─ 1:N SolicitudAfiliacion (core.SolicitudAfiliacion)  
  ├─ 1:N CuentaBancaria (core.CuentaBancaria)  
  └─ 1:N AutorizacionCobro (como PersonaAutorizada)

Hogar (core.Hogar)  
  ├─ 1:N HogarMiembro  
  ├─ 1:N Beneficiario (core.Beneficiario)  
  └─ 1:N CSE (core.CSE)

Beneficiario (core.Beneficiario)  
  ├─ N:1 Persona  
  ├─ N:1 Hogar  
  └─ N:1 SolicitudAfiliacion

## Padrones y pagos

Padron (padron.Padron)  
  └─ 1:N PadronDetalle (padron.PadronDetalle)

PadronDetalle  
  ├─ N:1 Padron  
  ├─ N:1 Beneficiario  
  └─ N:1 Ubigeo (ref.Ubigeo)

Pago (padron.Pago)  
  └─ N:1 PadronDetalle

ExtornoPago (padron.ExtornoPago)  
  └─ N:1 Pago

## Autorizaciones

AutorizacionCobro (core.AutorizacionCobro)  
  ├─ N:1 Beneficiario  
  ├─ N:1 Persona (autorizada)  
  ├─ N:1 CuentaBancaria  
  ├─ N:1 TipoParentesco (ref.TipoParentesco)  
  └─ N:1 EstadoAutorizacion (ref.EstadoAutorizacion)

## Seguimiento

EventoSuspension, EventoDesafiliacion, VisitaDomiciliaria, Notificacion  
  └─ N:1 Beneficiario

AuditoriaOperacion  
  - Referencia lógica a cualquier tabla vía EsquemaTabla + ClaveRegistro.
