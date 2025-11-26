------------------------------------------------------------------
-- CONSULTAS ANALÍTICAS DE EJEMPLO - PROGRAMA CONTIGO
-- Base de datos: BD_Prog_Contigo
-- Esquemas principales: ref, core, padron, seg
------------------------------------------------------------------

/* Q01: Total de beneficiarios por estado (activo, suspendido, desafiliado) */
SELECT eb.Codigo        AS EstadoCodigo,
       eb.Descripcion   AS EstadoDescripcion,
       COUNT(*)         AS TotalBeneficiarios
FROM core.Beneficiario b
JOIN ref.EstadoBeneficiario eb
  ON b.EstadoBeneficiarioId = eb.EstadoBeneficiarioId
GROUP BY eb.Codigo, eb.Descripcion
ORDER BY TotalBeneficiarios DESC;


/* Q02: Distribución de beneficiarios por departamento según el hogar */
SELECT u.Departamento,
       COUNT(DISTINCT b.BeneficiarioId) AS TotalBeneficiarios
FROM core.Beneficiario b
JOIN core.Hogar h            ON b.HogarId = h.HogarId
JOIN ref.Ubigeo u            ON h.UbigeoId = u.UbigeoId
GROUP BY u.Departamento
ORDER BY TotalBeneficiarios DESC;


/* Q03: Beneficiarios activos por nivel de CSE (SISFOH) */
SELECT c.NivelCSE,
       COUNT(DISTINCT b.BeneficiarioId) AS BeneficiariosActivos
FROM core.Beneficiario b
JOIN core.Hogar h    ON b.HogarId = h.HogarId
JOIN core.CSE c      ON c.HogarId = h.HogarId
WHERE b.EstadoBeneficiarioId = 1    -- 1 = AFI (Afiliado activo)
  AND c.FechaVigenciaHasta IS NULL  -- CSE vigente
GROUP BY c.NivelCSE
ORDER BY BeneficiariosActivos DESC;


/* Q04: Evolución de altas de beneficiarios por año de afiliación */
SELECT YEAR(b.FechaAltaPrograma) AS AnioAlta,
       COUNT(*)                  AS Altas
FROM core.Beneficiario b
GROUP BY YEAR(b.FechaAltaPrograma)
ORDER BY AnioAlta;


/* Q05: Beneficiarios con autorizaciones de cobro vigentes (con datos de persona autorizada) */
SELECT TOP 50
       b.BeneficiarioId,
       b.CodigoUsuarioPrograma,
       pa.NumeroDocumento      AS DocAutorizado,
       pa.ApellidoPaterno + ' ' + pa.ApellidoMaterno + ', ' + pa.Nombres AS Autorizado,
       ta.Descripcion          AS Parentesco,
       ea.Codigo               AS EstadoAutorizacion,
       ac.FechaInicio,
       ac.FechaFin
FROM core.AutorizacionCobro ac
JOIN core.Beneficiario b       ON ac.BeneficiarioId = b.BeneficiarioId
JOIN core.Persona pa           ON ac.PersonaAutorizadaId = pa.PersonaId
JOIN ref.TipoParentesco ta     ON ac.TipoParentescoId = ta.TipoParentescoId
JOIN ref.EstadoAutorizacion ea ON ac.EstadoAutorizacionId = ea.EstadoAutorizacionId
ORDER BY b.BeneficiarioId;


/* Q06: Padrón más reciente y total de beneficiarios incluidos */
SELECT TOP 1
       p.PadronId,
       p.Periodo,
       p.Descripcion,
       COUNT(DISTINCT pd.BeneficiarioId) AS BeneficiariosEnPadron
FROM padron.Padron p
JOIN padron.PadronDetalle pd ON p.PadronId = pd.PadronId
GROUP BY p.PadronId, p.Periodo, p.Descripcion, p.FechaCorte
ORDER BY p.FechaCorte DESC;


/* Q07: Beneficiarios continuadores por periodo (TipoMovimiento = CONTINUA) */
SELECT p.Periodo,
       COUNT(*) AS BeneficiariosContinuadores
FROM padron.PadronDetalle pd
JOIN padron.Padron p ON pd.PadronId = p.PadronId
WHERE pd.TipoMovimiento = 'CONTINUA'
GROUP BY p.Periodo
ORDER BY p.Periodo;


/* Q08: Monto total programado por padrón y departamento */
SELECT p.Periodo,
       u.Departamento,
       SUM(pd.MontoPension) AS MontoTotalProgramado
FROM padron.PadronDetalle pd
JOIN padron.Padron p ON pd.PadronId = p.PadronId
JOIN ref.Ubigeo u    ON pd.UbigeoId = u.UbigeoId
GROUP BY p.Periodo, u.Departamento
ORDER BY p.Periodo, u.Departamento;


/* Q09: Número de pagos realizados por canal (ventanilla, cuenta, etc.) */
SELECT pg.CanalPago,
       COUNT(*) AS PagosRealizados
FROM padron.Pago pg
GROUP BY pg.CanalPago
ORDER BY PagosRealizados DESC;


/* Q10: Tasas de suspensión y desafiliación sobre el total de beneficiarios */
SELECT
    (SELECT COUNT(*) FROM seg.EventoSuspension)    * 1.0 / COUNT(*) AS TasaSuspension,
    (SELECT COUNT(*) FROM seg.EventoDesafiliacion) * 1.0 / COUNT(*) AS TasaDesafiliacion
FROM core.Beneficiario;


/* Q11: Beneficiarios con visitas domiciliarias registradas */
SELECT TOP 50
       b.BeneficiarioId,
       b.CodigoUsuarioPrograma,
       COUNT(v.VisitaId) AS VisitasRegistradas,
       MIN(v.FechaVisita) AS PrimeraVisita,
       MAX(v.FechaVisita) AS UltimaVisita
FROM core.Beneficiario b
JOIN seg.VisitaDomiciliaria v ON b.BeneficiarioId = v.BeneficiarioId
GROUP BY b.BeneficiarioId, b.CodigoUsuarioPrograma
ORDER BY VisitasRegistradas DESC;


/* Q12: Beneficiarios con notificaciones enviadas (por medio) */
SELECT n.Medio,
       COUNT(DISTINCT n.BeneficiarioId) AS BeneficiariosNotificados,
       COUNT(*) AS NotificacionesEnviadas
FROM seg.Notificacion n
GROUP BY n.Medio
ORDER BY NotificacionesEnviadas DESC;


/* Q13: Beneficiarios suspendidos con motivo y último padrón donde aparecieron */
SELECT TOP 100
       b.BeneficiarioId,
       b.CodigoUsuarioPrograma,
       s.Causal,
       MAX(p.Periodo) AS UltimoPeriodoEnPadron
FROM core.Beneficiario b
JOIN seg.EventoSuspension s ON b.BeneficiarioId = s.BeneficiarioId
LEFT JOIN padron.PadronDetalle pd ON b.BeneficiarioId = pd.BeneficiarioId
LEFT JOIN padron.Padron p        ON pd.PadronId = p.PadronId
GROUP BY b.BeneficiarioId, b.CodigoUsuarioPrograma, s.Causal
ORDER BY UltimoPeriodoEnPadron DESC;


/* Q14: Calidad de datos - personas sin teléfono o correo electrónico */
SELECT
    SUM(CASE WHEN (p.Telefono IS NULL OR p.Telefono = '') THEN 1 ELSE 0 END) AS PersonasSinTelefono,
    SUM(CASE WHEN (p.CorreoElectronico IS NULL OR p.CorreoElectronico = '') THEN 1 ELSE 0 END) AS PersonasSinCorreo,
    COUNT(*) AS TotalPersonas
FROM core.Persona p;


/* Q15: Hogares con más de un beneficiario activo (posibles duplicidades) */
SELECT h.HogarId,
       COUNT(*) AS BeneficiariosActivos
FROM core.Beneficiario b
JOIN core.Hogar h ON b.HogarId = h.HogarId
WHERE b.EstadoBeneficiarioId = 1
GROUP BY h.HogarId
HAVING COUNT(*) > 1
ORDER BY BeneficiariosActivos DESC;


/* Q16: Tiempo promedio entre solicitud y alta en programa (en días) */
SELECT AVG(DATEDIFF(DAY, s.FechaSolicitud, b.FechaAltaPrograma)) AS DiasPromedioSolicitudAlta
FROM core.Beneficiario b
JOIN core.SolicitudAfiliacion s ON b.SolicitudId = s.SolicitudId;


/* Q17: Beneficiarios con CSE no vigente pero aún activos (alerta de revisión) */
SELECT TOP 100
       b.BeneficiarioId,
       b.CodigoUsuarioPrograma,
       c.NivelCSE,
       c.FechaVigenciaHasta
FROM core.Beneficiario b
JOIN core.Hogar h ON b.HogarId = h.HogarId
JOIN core.CSE c   ON h.HogarId = c.HogarId
WHERE b.EstadoBeneficiarioId = 1
  AND c.FechaVigenciaHasta IS NOT NULL
ORDER BY c.FechaVigenciaHasta DESC;


/* Q18: Log de auditoría: últimas operaciones sobre Beneficiario */
SELECT TOP 50
       a.FechaHora,
       a.Usuario,
       a.Operacion,
       a.ClaveRegistro,
       a.Origen
FROM seg.AuditoriaOperacion a
WHERE a.EsquemaTabla = 'core.Beneficiario'
ORDER BY a.FechaHora DESC;
