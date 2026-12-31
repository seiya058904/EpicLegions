# Reproducible Windows process-level sampling. Always an isolated in-game profile.
[CmdletBinding()]
param(
    [string]$Program = 'build/EpicLegions/EpicLegions.exe',
    [ValidatePattern('^\d+x\d+$')][string]$Size='1440x810',
    [switch]$Endurance,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='sample',
    [ValidateSet('short','endurance','marathon','watch')][string]$Duration = 'short',
    [ValidateSet('WASAPI','Dummy')][string]$Driver = 'WASAPI',
    [switch]$Unlimited
)
$ErrorActionPreference='Stop'
if ($Endurance) { $Duration='endurance' }
$exe=(Get-Item -LiteralPath $Program).FullName
$folder=New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot '../build/v3')
$log=Join-Path $folder.FullName ($Name+'.log')
$options=@('--log-file',('"'+$log+'"'),'--audio-driver',$Driver,'--resolution',$Size)
if ($Unlimited) { $options+=@('--max-fps','0') }
$options+=@('--','--legions-benchmark')
if ($Duration -ne 'short') { $options+='--'+$Duration }
$clock=[Diagnostics.Stopwatch]::StartNew()
$app=Start-Process -FilePath $exe -ArgumentList $options -WindowStyle Hidden -PassThru
Write-Output "QA PID $($app.Id), samples in $log.csv"
$csv=[IO.StreamWriter]::new($log+'.csv',$false,[Text.UTF8Encoding]::new($false))
$csv.AutoFlush=$true
try {
    $csv.WriteLine('sec,rss,private,threads,cpu,handles')
    while (-not $app.WaitForExit(1000)) {
        $app.Refresh()
        if ($app.HasExited) { break }
        $csv.WriteLine([string]::Format([Globalization.CultureInfo]::InvariantCulture,
            '{0:F1},{1},{2},{3},{4:F3},{5}', $clock.Elapsed.TotalSeconds,
            $app.WorkingSet64,$app.PrivateMemorySize64,$app.Threads.Count,
            $app.TotalProcessorTime.TotalSeconds,$app.HandleCount))
    }
} finally { $csv.Dispose() }
$app.WaitForExit()
$trace=Get-Content -LiteralPath $log -Encoding UTF8 -Raw
Get-Content -LiteralPath $log -Encoding UTF8 -Tail 7
if ($app.ExitCode -ne 0 -or $trace -notmatch "QA driver=$Driver " -or
    $trace -notmatch 'QA end .*failed=false' -or $trace -match 'ERROR:|WARNING:|SCRIPT ERROR') {
    throw "Incomplete or invalid benchmark. Inspect $log"
}
