/*
  Marks Accessory_Verification rows verify1 = 1 and verify2 = 1 when the
  inward's bill passing (tmBP) is MD approved.

  view_accinward_verification.No is the INWARD number and tmBP.No is the BILL
  PASSING number, so they cannot be joined directly. They are linked through
  txBP_Acces_PIs / txBP_General_PIs (PI_CompanyID, PI_Year, PI_No).

  @Apply = 0  preview only
  @Apply = 1  update
*/
SET NOCOUNT ON;
DECLARE @Apply bit = 0;

IF OBJECT_ID('tempdb..#bp') IS NOT NULL DROP TABLE #bp;
IF OBJECT_ID('tempdb..#approved') IS NOT NULL DROP TABLE #approved;

-- Inward -> bill passing, one row per inward + bill.
SELECT x.CompanyID, x.No, x.Date, x.SupplierID, x.SupplierDCNo, x.PONo, be.BillNo,
       MIN(CASE WHEN bp.isMDApproved = 1 THEN 1 ELSE 0 END) AS approved
INTO #bp
FROM (
    SELECT pi.CompanyID, pi.No, pi.Date, pi.SupplierID, pi.SupplierDCNo, pi.PONo,
           l.CompanyID AS BPCompanyID, l.Year AS BPYear, l.No AS BPNo
    FROM testerphero.dbo.tmPI_Acces pi
    JOIN testerphero.dbo.txBP_Acces_PIs l
      ON l.PI_CompanyID = pi.CompanyID AND l.PI_Year = pi.Year AND l.PI_No = pi.No
    WHERE pi.Date >= '20260401'
    UNION ALL
    SELECT pi.CompanyID, pi.No, pi.Date, pi.SupplierID, pi.SupplierDCNo, pi.PONo,
           l.CompanyID, l.Year, l.No
    FROM testerphero.dbo.tmPI_GeneralItems pi
    JOIN testerphero.dbo.txBP_General_PIs l
      ON l.PI_CompanyID = pi.CompanyID AND l.PI_Year = pi.Year AND l.PI_No = pi.No
    WHERE pi.Date >= '20260401'
) x
JOIN testerphero.dbo.tmBP bp
  ON bp.CompanyID = x.BPCompanyID AND bp.Year = x.BPYear AND bp.No = x.BPNo
 AND bp.SupplierID = x.SupplierID
JOIN testerphero.dbo.tmBillEntries be
  ON be.CompanyID = bp.BECompanyID AND be.Year = bp.BEYear AND be.No = bp.BENo
GROUP BY x.CompanyID, x.No, x.Date, x.SupplierID, x.SupplierDCNo, x.PONo, be.BillNo;

-- A pk can repeat in the view: every one of its rows must be approved.
SELECT v.pk COLLATE DATABASE_DEFAULT AS pk_name
INTO #approved
FROM testerphero.dbo.view_accinward_verification v
LEFT JOIN #bp b
  ON b.CompanyID = v.CompanyID AND b.No = v.No AND b.Date = v.Date
 AND b.SupplierID = v.SupplierID AND b.PONo = v.PONo
 AND b.SupplierDCNo = v.SupplierDCNo COLLATE DATABASE_DEFAULT
 AND b.BillNo = v.BillNo COLLATE DATABASE_DEFAULT
WHERE v.pk IS NOT NULL
GROUP BY v.pk COLLATE DATABASE_DEFAULT
HAVING MIN(ISNULL(b.approved, 0)) = 1;

IF @Apply = 0
    SELECT a.id, a.pk_name, a.verify1, a.verify2, a.verify1_date, a.verify2_date
    FROM hfapi.dbo.bit_checking_accessory_verification a
    JOIN #approved p ON p.pk_name = a.pk_name COLLATE DATABASE_DEFAULT
    WHERE a.verify1 = 0 OR a.verify2 = 0
    ORDER BY a.id;
ELSE
BEGIN
    -- Flags already 1 keep their original date.
    UPDATE a
    SET verify1_date = CASE WHEN a.verify1 = 0 THEN GETDATE() ELSE a.verify1_date END,
        verify2_date = CASE WHEN a.verify2 = 0 THEN GETDATE() ELSE a.verify2_date END,
        verify1 = 1,
        verify2 = 1
    FROM hfapi.dbo.bit_checking_accessory_verification a
    JOIN #approved p ON p.pk_name = a.pk_name COLLATE DATABASE_DEFAULT
    WHERE a.verify1 = 0 OR a.verify2 = 0;

    SELECT @@ROWCOUNT AS rows_updated;
END
