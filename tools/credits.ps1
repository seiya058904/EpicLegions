# Optional online verification. Retain only attribution facts, never page cookies or headers.
$ErrorActionPreference='Stop'
$repo=Split-Path -Parent $PSScriptRoot
$list=Get-Content -LiteralPath (Join-Path $repo 'licenses/Freesound.md') -Encoding UTF8 -Raw
$links=[regex]::Matches($list,'\x60([\w-]+\.mp3)\x60 \| \[.*?\]\((https://freesound.org/people/([\w-]+)/sounds/(\d+)/)\)')
if ($links.Count -ne 16) {throw 'Unexpected attribution table'}
$lines=@("file`tid`tcreator`tsource`tverified_utc`tlicense_url`tgame_file_sha256")
$fail=0
foreach($item in $links){
    $file=$item.Groups[1].Value
    $uri=$item.Groups[2].Value
    $creator=$item.Groups[3].Value
    $ref=$item.Groups[4].Value
    $digest=(Get-FileHash -LiteralPath (Join-Path $repo "audio/$file") -Algorithm SHA256).Hash.ToLowerInvariant()
    try {
        $page=Invoke-WebRequest -Uri $uri -TimeoutSec 14
        $license=[regex]::Match($page.Content,'href="(https?://creativecommons.org/publicdomain/zero/1.0/)"[^>]*>\s*Creative Commons 0')
        if ($page.StatusCode -ne 200 -or -not $license.Success -or -not $page.Content.Contains("/people/$creator/sounds/$ref/")) {throw "Author, id or licence mismatch"}
        $lines+="$file`t$ref`t$creator`t$uri`t$([DateTime]::UtcNow.ToString('yyyy-MM-dd'))`t$($license.Groups[1].Value)`t$digest"
        Write-Output "$ref $file CC0"
    } catch {
        $fail++
        Write-Output "$ref $file unverified $($_.Exception.Message)"
    }
    Start-Sleep -Milliseconds 500
}
[IO.File]::WriteAllText((Join-Path $repo 'build/credits.tsv'),($lines -join "`n")+"`n",[Text.UTF8Encoding]::new($false))
if ($fail) {throw "$fail incomplete source checks"}
