# Run once on the ONE computer that should send the reports.
# As administrator: runs as SYSTEM, also when nobody is logged in.
# Otherwise: runs as the current user, only while that user is logged in.
# Remove again: Unregister-ScheduledTask HF_LiveReportAuto
$python = Join-Path $PSScriptRoot "venv\Scripts\python.exe"
# conhost --headless: no console window every minute
$action = New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\conhost.exe" -Argument "--headless `"$python`" manage.py send_live_report" -WorkingDirectory $PSScriptRoot
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 1)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
if (([Security.Principal.WindowsPrincipal]$identity).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    $principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -RunLevel Highest
} else {
    $principal = New-ScheduledTaskPrincipal -UserId $identity.Name -LogonType Interactive
}
Register-ScheduledTask -TaskName "HF_LiveReportAuto" -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force -ErrorAction Stop
