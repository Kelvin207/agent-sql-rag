Q: ¿Cuántos beneficiarios activos por departamento?
SQL:
SELECT u.Departamento, COUNT(*) AS Total
FROM dbo.Beneficiario b
JOIN cat.Ubigeo u ON u.UbigeoId=b.UbigeoId
JOIN cat.EstadoGenerico e
  ON e.EstadoId = b.EstadoId
 AND e.Dominio = 'ESTADO_BENEF'
 AND e.Nombre  = 'ACTIVO'
GROUP BY u.Departamento
ORDER BY Total DESC;
