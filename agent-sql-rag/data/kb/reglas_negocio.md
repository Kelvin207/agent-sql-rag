# Reglas de negocio clave para el Agente IA

1. Beneficiario activo  
   - core.Beneficiario.EstadoBeneficiarioId vincula a ref.EstadoBeneficiario.  
   - El código de estado **AFI** indica beneficiario activo.  
   - Para filtrar beneficiarios activos, usar ese estado.

2. Continuadores, altas y bajas de padrón  
   - padron.PadronDetalle.TipoMovimiento:  
     - 'ALTA'      → nuevo en el padrón.  
     - 'CONTINUA'  → beneficiario continuador.  
     - 'BAJA'      → sale del padrón.  
   - Para análisis por periodo usar padron.Padron.Periodo (AAAAMM).

3. CSE vigente  
   - En core.CSE la fila vigente es aquella con `FechaVigenciaHasta IS NULL`.  
   - NivelCSE (NO_POBRE, POBRE, POBRE_EXTREMO) se usa para análisis de pobreza.  

4. Autorizaciones vigentes  
   - core.AutorizacionCobro debe considerarse vigente si:  
     - EstadoAutorizacion corresponde a código 'VIG' en ref.EstadoAutorizacion.  
     - FechaInicio <= fecha de referencia  
     - y (FechaFin IS NULL o FechaFin >= fecha de referencia).

5. Pagos efectivos  
   - Los pagos planificados están en padron.PadronDetalle (MontoPension).  
   - Los pagos ejecutados están en padron.Pago.  
   - Para montos efectivamente cobrados considerar posibles extornos
     en padron.ExtornoPago.

6. Georreferenciación  
   - Ubicación territorial del beneficiario:  
     - core.Hogar.UbigeoId (domicilio habitual) o  
     - padron.PadronDetalle.UbigeoId (ubicación usada en padrón).  
   - ref.Ubigeo permite agrupar por Departamento, Provincia o Distrito.

7. Trazabilidad  
   - seg.AuditoriaOperacion permite responder quién y cuándo modificó
     registros críticos (por ejemplo, cambios de estado de beneficiario).

8. Reglas para el Agente IA  
   - Si la pregunta es “beneficiarios activos por X”, filtrar por estado AFI.  
   - Si se habla de “continuadores” o “padrón”, usar PadronDetalle + Padron.  
   - Si se menciona “CSE” o “pobreza”, unir Beneficiario → Hogar → CSE.  
   - Si la pregunta es sobre “suspensiones” o “desafiliaciones”, usar seg.EventoSuspension / seg.EventoDesafiliacion y sus causales.
