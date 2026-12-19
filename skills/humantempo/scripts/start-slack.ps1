# Start manually on a personal Windows PC. No Slack secrets in command arguments or files.
$ErrorActionPreference = 'Stop'
$ao = Join-Path $env:LOCALAPPDATA 'Programs\agent-orchestrator\resources\daemon\ao.exe'
if (!(Test-Path -LiteralPath $ao)) { throw 'Local AO desktop installation not found.' }
$node = (Get-Command node.exe -CommandType Application | Select-Object -First 1).Source
if ([version](& $node -p 'process.versions.node') -lt [version]'22.4.0') { throw 'Use Node.js 22.4 or newer.' }
$list = (& $ao orchestrator ls --json | ConvertFrom-Json).data
$live = @($list | Where-Object { $_.role -eq 'orchestrator' -and !$_.isTerminated -and $_.status -notin @('exited','terminated','stopped','failed') })
if (!$live.Count) { throw 'Open or resume your personal coordinator in AO, then run this again.' }
$live | Format-Table -Property id,projectId,status | Out-Host
$session = (Read-Host 'Enter the personal AO coordinator id shown above').Trim()
if ($session -cnotin $live.id) { throw 'Select a listed running coordinator.' }
& $ao send --session $session --steer --message 'HumanTempo permission check' --dry-run
if ($LASTEXITCODE -ne 0) { throw 'AO delivery permission check failed.' }
Write-Host 'Use only your PERSONAL Slack workspace. Open the private channel in a browser and copy its address bar URL.'
$link = (Read-Host 'Personal channel URL (https://app.slack.com/client/T.../C...)').Trim()
if ($link -cnotmatch '^https://app\.slack\.com/client/(T[A-Z0-9]+)/([CG][A-Z0-9]+)(?:[/?#].*)?$') { throw 'Use the address bar of the Slack web app, not Copy link.' }
$team = $Matches[1]
$channel = $Matches[2]
$member = (Read-Host 'Your personal Slack member ID (profile > three dots > Copy member ID)').Trim()
if ($member -cnotmatch '^[UW][A-Z0-9]+$') { throw 'Invalid member ID.' }
Write-Host "Personal team $team, channel $channel, member $member -> coordinator $session."
if ((Read-Host 'Type PERSONAL to allow the bridge to connect to this personal workspace for up to 12 hours') -cne 'PERSONAL') { return }
function Read-PrivateToken([string]$label) {
    $secret = Read-Host $label -AsSecureString
    return [Net.NetworkCredential]::new('', $secret).Password.Trim()
}
$cfg = @{ team=$team; channel=$channel; member=$member; session=$session; ao=$ao }
try {
    $cfg.app = Read-PrivateToken 'Slack app-level token (xapp-, hidden)'
    $cfg.bot = Read-PrivateToken 'Bot user OAuth token (xoxb-, hidden)'
    $cfg | ConvertTo-Json -Compress | & $node (Join-Path $PSScriptRoot 'slack-bridge.mjs') start
} finally {
    $cfg.Clear()
}
