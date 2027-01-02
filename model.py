# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Tmbp(models.Model):
    pk = models.CompositePrimaryKey('CompanyID', 'Year', 'No')
    companyid = models.SmallIntegerField(db_column='CompanyID')  # Field name made lowercase.
    year = models.SmallIntegerField(db_column='Year')  # Field name made lowercase.
    no = models.IntegerField(db_column='No')  # Field name made lowercase.
    edate = models.DateTimeField(db_column='EDate')  # Field name made lowercase.
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    reference = models.CharField(db_column='Reference', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    moduleid = models.IntegerField(db_column='ModuleID')  # Field name made lowercase.
    supplierid = models.IntegerField(db_column='SupplierID')  # Field name made lowercase.
    beno = models.IntegerField(db_column='BENo')  # Field name made lowercase.
    beyear = models.SmallIntegerField(db_column='BEYear')  # Field name made lowercase.
    becompanyid = models.SmallIntegerField(db_column='BECompanyID')  # Field name made lowercase.
    totalbillvalue = models.DecimalField(db_column='TotalBillValue', max_digits=19, decimal_places=4)  # Field name made lowercase.
    totalbpquantity = models.DecimalField(db_column='TotalBPQuantity', max_digits=18, decimal_places=4)  # Field name made lowercase.
    totalbpvalue = models.DecimalField(db_column='TotalBPValue', max_digits=19, decimal_places=4)  # Field name made lowercase.
    totalshortquantity = models.DecimalField(db_column='TotalShortQuantity', max_digits=18, decimal_places=4)  # Field name made lowercase.
    totalshortvalue = models.DecimalField(db_column='TotalShortValue', max_digits=19, decimal_places=4)  # Field name made lowercase.
    totalrejectedquantity = models.DecimalField(db_column='TotalRejectedQuantity', max_digits=18, decimal_places=4)  # Field name made lowercase.
    totalrejectedvalue = models.DecimalField(db_column='TotalRejectedValue', max_digits=19, decimal_places=4)  # Field name made lowercase.
    totalratediffvalue = models.DecimalField(db_column='TotalRateDiffValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalexcessquantity = models.DecimalField(db_column='TotalExcessQuantity', max_digits=18, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalexcessvalue = models.DecimalField(db_column='TotalExcessValue', max_digits=19, decimal_places=4)  # Field name made lowercase.
    totalocamount = models.DecimalField(db_column='TotalOCAmount', max_digits=19, decimal_places=4)  # Field name made lowercase.
    grandtotalbillvalue = models.DecimalField(db_column='GrandTotalBillValue', max_digits=19, decimal_places=4)  # Field name made lowercase.
    grandtotalbpvalue = models.DecimalField(db_column='GrandTotalBPValue', max_digits=19, decimal_places=4)  # Field name made lowercase.
    inchargeid = models.IntegerField(db_column='InchargeID')  # Field name made lowercase.
    creditsupplierid = models.IntegerField(db_column='CreditSupplierID', blank=True, null=True)  # Field name made lowercase.
    supplier_ledgerid = models.IntegerField(db_column='Supplier_LedgerID', blank=True, null=True)  # Field name made lowercase.
    debit_ledgerid = models.IntegerField(db_column='Debit_LedgerID', blank=True, null=True)  # Field name made lowercase.
    short_ledgerid = models.IntegerField(db_column='Short_LedgerID', blank=True, null=True)  # Field name made lowercase.
    rejected_ledgerid = models.IntegerField(db_column='Rejected_LedgerID', blank=True, null=True)  # Field name made lowercase.
    ratediff_ledgerid = models.IntegerField(db_column='RateDiff_LedgerID', blank=True, null=True)  # Field name made lowercase.
    excess_ledgerid = models.IntegerField(db_column='Excess_LedgerID', blank=True, null=True)  # Field name made lowercase.
    remarks = models.CharField(db_column='Remarks', max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    debitremarks = models.CharField(db_column='DebitRemarks', max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    completed = models.SmallIntegerField(db_column='Completed')  # Field name made lowercase.
    cancelled = models.SmallIntegerField(db_column='Cancelled')  # Field name made lowercase.
    loginemployeeid = models.IntegerField(db_column='LoginEmployeeID', blank=True, null=True)  # Field name made lowercase.
    departmentid = models.IntegerField(db_column='DepartmentID', blank=True, null=True)  # Field name made lowercase.
    createdon = models.DateTimeField(db_column='CreatedOn')  # Field name made lowercase.
    modifiedon = models.DateTimeField(db_column='ModifiedOn')  # Field name made lowercase.
    auditemployeeid = models.IntegerField(db_column='AuditEmployeeID', blank=True, null=True)  # Field name made lowercase.
    auditon = models.DateTimeField(db_column='AuditOn', blank=True, null=True)  # Field name made lowercase.
    transno1 = models.IntegerField(db_column='TransNo1')  # Field name made lowercase.
    transno2 = models.IntegerField(db_column='TransNo2')  # Field name made lowercase.
    yarn_ledgerid = models.CharField(db_column='Yarn_LedgerID', max_length=4, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    totalyarnshortqty = models.DecimalField(db_column='TotalYarnShortQty', max_digits=18, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalyarnshortvalue = models.DecimalField(db_column='TotalYarnShortValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    fabric_ledgerid = models.CharField(db_column='Fabric_LedgerID', max_length=4, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    totalrejfabricdebit = models.DecimalField(db_column='TotalRejFabricDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherdebit_ledgerid = models.IntegerField(db_column='OtherDebit_LedgerID', blank=True, null=True)  # Field name made lowercase.
    otherdebitamount = models.DecimalField(db_column='OtherDebitAmount', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    authorized = models.SmallIntegerField(db_column='Authorized', blank=True, null=True)  # Field name made lowercase.
    rejyarn_ledgerid = models.IntegerField(db_column='RejYarn_LedgerID', blank=True, null=True)  # Field name made lowercase.
    totalrejyarndebit = models.DecimalField(db_column='TotalRejYarnDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    shortvalue = models.DecimalField(db_column='ShortValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    rejectedvalue = models.DecimalField(db_column='RejectedValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    ratediffvalue = models.DecimalField(db_column='RateDiffValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    excessvalue = models.DecimalField(db_column='ExcessValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    yarnshortvalue = models.DecimalField(db_column='YarnShortValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    rejfabricdebit = models.DecimalField(db_column='RejFabricDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    othershortvalue = models.DecimalField(db_column='OtherShortValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherrejectedvalue = models.DecimalField(db_column='OtherRejectedValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherratediffvalue = models.DecimalField(db_column='OtherRateDiffValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherexcessvalue = models.DecimalField(db_column='OtherExcessValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otheryarnshortvalue = models.DecimalField(db_column='OtherYarnShortValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherrejfabricdebit = models.DecimalField(db_column='OtherRejFabricDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    rejyarndebit = models.DecimalField(db_column='RejYarnDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherrejyarndebit = models.DecimalField(db_column='OtherRejYarnDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    balanceledgerid = models.IntegerField(db_column='BalanceLedgerID', blank=True, null=True)  # Field name made lowercase.
    balancevalue = models.DecimalField(db_column='BalanceValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherbalancevalue = models.DecimalField(db_column='OtherBalanceValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalbalancevalue = models.DecimalField(db_column='TotalBalanceValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    rejqtydebitledgerid = models.IntegerField(db_column='RejQtyDebitLedgerID', blank=True, null=True)  # Field name made lowercase.
    rejqtyvalue = models.DecimalField(db_column='RejQtyValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherrejqtydebit = models.DecimalField(db_column='OtherRejQtyDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalrejqtydebit = models.DecimalField(db_column='TotalRejQtyDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    balyarndebit = models.DecimalField(db_column='BalYarnDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    balfabricdebit = models.DecimalField(db_column='BalFabricDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherdebit = models.DecimalField(db_column='OtherDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherbalyarndebit = models.DecimalField(db_column='OtherBalYarnDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    otherbalfabricdebit = models.DecimalField(db_column='OtherBalFabricDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    modifiedotherdebit = models.DecimalField(db_column='ModifiedOtherDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalbalyarndebit = models.DecimalField(db_column='TotalBalYarnDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalbalfabricdebit = models.DecimalField(db_column='TotalBalFabricDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalotherdebit = models.DecimalField(db_column='TotalOtherDebit', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    balfabricdt_ledgerid = models.IntegerField(db_column='BalFabricDt_LedgerID', blank=True, null=True)  # Field name made lowercase.
    balyarndt_ledgerid = models.IntegerField(db_column='BalYarnDt_LedgerID', blank=True, null=True)  # Field name made lowercase.
    suppliertdscategoryid = models.IntegerField(db_column='SupplierTDSCategoryID', blank=True, null=True)  # Field name made lowercase.
    suppliertdsper = models.DecimalField(db_column='SupplierTDSPer', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    tdsledgerid = models.IntegerField(db_column='TDSLedgerID', blank=True, null=True)  # Field name made lowercase.
    debitvoucherno = models.IntegerField(db_column='DebitVoucherNo', blank=True, null=True)  # Field name made lowercase.
    version = models.IntegerField(db_column='Version', blank=True, null=True)  # Field name made lowercase.
    ismdapproved = models.IntegerField(db_column='isMDApproved', blank=True, null=True)  # Field name made lowercase.
    totalsgstvalue = models.DecimalField(db_column='TotalSGSTValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalcgstvalue = models.DecimalField(db_column='TotalCGSTValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totaligstvalue = models.DecimalField(db_column='TotalIGSTValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totaltaxvalue = models.DecimalField(db_column='TotalTaxValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    mode = models.IntegerField(db_column='Mode', blank=True, null=True)  # Field name made lowercase.
    sgst_ledgerid = models.IntegerField(db_column='SGST_LedgerID', blank=True, null=True)  # Field name made lowercase.
    cgst_ledgerid = models.IntegerField(db_column='CGST_LedgerID', blank=True, null=True)  # Field name made lowercase.
    igst_ledgerid = models.IntegerField(db_column='IGST_LedgerID', blank=True, null=True)  # Field name made lowercase.
    totaldebitvalue = models.DecimalField(db_column='TotalDebitValue', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    ispaymentplanning = models.IntegerField(db_column='ISPaymentPlanning', blank=True, null=True)  # Field name made lowercase.
    ismdapprovedpp = models.IntegerField(db_column='IsMDApprovedPP', blank=True, null=True)  # Field name made lowercase.
    mdapprovedamount = models.DecimalField(db_column='MDApprovedAmount', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    isreplan = models.IntegerField(db_column='IsRePlan', blank=True, null=True)  # Field name made lowercase.
    assamtadjustment = models.DecimalField(db_column='AssAmtAdjustment', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totaldebitadjusted = models.DecimalField(db_column='TotalDebitAdjusted', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totaladvanceadjusted = models.DecimalField(db_column='TotalAdvanceAdjusted', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    alreadypaidamount = models.DecimalField(db_column='AlreadyPaidAmount', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    totalpaidamount = models.DecimalField(db_column='TotalPaidAmount', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    proceedtopayment = models.BooleanField(db_column='ProceedtoPayment', blank=True, null=True)  # Field name made lowercase.
    banktransferinprocess = models.IntegerField(db_column='BankTransferInProcess', blank=True, null=True)  # Field name made lowercase.
    waitingforapproval = models.IntegerField(db_column='WaitingForApproval', blank=True, null=True)  # Field name made lowercase.
    adjustedamount = models.DecimalField(db_column='AdjustedAmount', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'tmBP'
