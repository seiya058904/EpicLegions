param(
    [string]$Program = "build/EpicLegions/EpicLegions.exe",
    [string]$Size = "1440x810",
    [switch]$Endurance
)
$ErrorActionPreference = "Stop"
$tag = if ($Endurance) {"v2-endurance"} else {"v2-test"}
$out = Join-Path (Get-Location) "build/$tag-$Size"
$argList = '--log-file "' + $out + '.log" --audio-driver Dummy --resolution ' + $Size + ' -- --legions-benchmark'
if ($Endurance) { $argList += ' --endurance' }
$clock = [System.Diagnostics.Stopwatch]::StartNew()
$process = Start-Process -FilePath (Resolve-Path -LiteralPath $Program).Path -WindowStyle Hidden -ArgumentList $argList -PassThru
"elapsed_s,rss_bytes,private_bytes,threads" | Set-Content "$out.csv" -Encoding ASCII
while (-not $process.WaitForExit(1000)) {
    $process.Refresh()
    "{0},{1},{2},{3}" -f [math]::Round($clock.Elapsed.TotalSeconds,1),$process.WorkingSet64,$process.PrivateMemorySize64,$process.Threads.Count | Add-Content "$out.csv" -Encoding ASCII
    if ($clock.Elapsed.TotalSeconds -gt 330) { throw "Benchmark timeout. Check process $($process.Id)." }
}
$process.WaitForExit()
Get-Content -LiteralPath "$out.log" -Encoding UTF8
if ($process.ExitCode -ne 0 -or (Select-String -Path "$out.log" -Pattern "ERROR|WARNING|failed=true") -or !(Select-String -Path "$out.log" -Pattern "QA end")) { throw "QA failed" }
