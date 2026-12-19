# Windows PowerShell 5.1. Setup and Disable are for the person at the terminal.
# No arbitrary messages, token arguments, channel overrides or automatic retries.
[CmdletBinding()]
param(
    [ValidateSet('Status','Setup','Disable','Preview','Send')]
    [string]$Action = 'Status',
    [ValidateSet('Personal','Work')][string]$Route,
    [ValidateSet('Protected','UrgentOnly','HighValue')][string]$Policy = 'Protected',
    [string]$Decision,
    [ValidateSet('Test','Deadline','Cost','Earlier','ExtraTask')][string]$Reason,
    [int]$Minutes = 0, [int]$Gain = 0,
    [string]$Until, [string]$NextReview
)
$ErrorActionPreference = 'Stop'
$VerbosePreference = 'SilentlyContinue'
$DebugPreference = 'SilentlyContinue'
$ProgressPreference = 'SilentlyContinue'
function Stop-Alert([string]$message) {
    Write-Output "HOLD. $message"
    exit 1
}
function Read-Time([string]$value) {
    if ($value -cnotmatch '\A[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}[+-][0-9]{2}:[0-9]{2}\z') {
        Stop-Alert 'Use ISO timestamps with explicit offsets, including seconds.'
    }
    return [DateTimeOffset]::ParseExact($value,'yyyy-MM-ddTHH:mm:sszzz',[Globalization.CultureInfo]::InvariantCulture)
}
function Send-FixedMessage([string]$endpoint,[string]$message) {
    if ($endpoint -cnotmatch '\Ahttps://hooks\.slack\.com/services/[A-Za-z0-9_-]+/[A-Za-z0-9_-]+/[A-Za-z0-9_-]+\z') {
        Stop-Alert 'Invalid Slack webhook format.'
    }
    try {
        $body = @{text=$message;unfurl_links=$false;unfurl_media=$false} | ConvertTo-Json -Compress
        $reply = Invoke-RestMethod -Method Post -Uri $endpoint -ContentType 'application/json; charset=utf-8' -Body $body -MaximumRedirection 0 -TimeoutSec 8 -ErrorAction Stop
        if ($reply -ne 'ok') { Stop-Alert 'Acceptance unknown. Do not retry.' }
    } catch { Stop-Alert 'Slack delivery unconfirmed. Do not retry.' }
}
function Reserve-Attempt([string]$key) {
    $path = Join-Path $folder ("{0}-{1}.used" -f $config.id,$key)
    try {
        $handle = [IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
        $handle.Dispose()
    } catch { Stop-Alert 'Attempt already reserved or unavailable. Do not retry.' }
}
try {
    if ($env:OS -ne 'Windows_NT' -or $PSVersionTable.PSEdition -ne 'Desktop') {
        Stop-Alert 'Use Windows PowerShell (powershell.exe).'
    }
    $folder = Join-Path $env:LOCALAPPDATA 'HumanTempo'
    $file = Join-Path $folder 'slack-v1.dat'
    if ($Action -eq 'Disable') {
        if (Test-Path -LiteralPath $file) { [IO.File]::WriteAllText($file,'OFF') }
        Write-Output 'Disabled on this PC. Revoke the webhook in Slack to invalidate the URL.'
        exit 0
    }
    if ($Action -ne 'Status' -and !$Route) { Stop-Alert 'Specify the agreed route.' }
    if ($Action -eq 'Setup') {
        [void][IO.Directory]::CreateDirectory($folder)
        [IO.File]::WriteAllText($file,'OFF')
        Write-Output "Verify the webhook belongs to your $Route workspace and private trial channel. Setup sends one test there."
        $inputKey = Read-Host 'Paste the Slack incoming webhook URL (hidden)' -AsSecureString
        $url = [Net.NetworkCredential]::new('', $inputKey).Password.Trim()
        Send-FixedMessage $url "HumanTempo setup test ($Route). Check that this arrived in your intended private channel on your phone."
        $yes = Read-Host "Type YES only if the phone notification arrived in the correct $Route workspace and channel"
        if ($yes -cne 'YES') { Stop-Alert 'Unconfirmed. Alerts remain disabled.' }
        $expires = [DateTimeOffset]::Now.AddHours(12).ToString('o')
        $json = @{route=$Route;url=$url;expires=$expires;id=[guid]::NewGuid().ToString('N')} | ConvertTo-Json -Compress
        # Windows DPAPI protects the saved value for this Windows user.
        $cipher = ConvertTo-SecureString $json -AsPlainText -Force | ConvertFrom-SecureString
        [IO.File]::WriteAllText($file,$cipher)
        Write-Output "Armed for $Route until $expires. Confirm the policy separately with your coordinator."
        exit 0
    }
    if ($Action -in 'Preview','Send') {
        if ($Reason -eq 'Test') {
            if ($Decision -or $Minutes -or $Gain -or $Until -or $NextReview -or $Policy -ne 'Protected') {
                Stop-Alert 'Test takes Route only.'
            }
            $message = "HumanTempo coordinator test ($Route). No decision or reply needed."
        } else {
            if ($Policy -eq 'Protected') { Stop-Alert 'Protected time.' }
            if (!$Reason -or $Decision -cnotmatch '\A[A-Z]{1,3}[0-9]{1,5}\z' -or $Minutes -lt 1) {
                Stop-Alert 'Need a reason, short decision ID and estimated effort.'
            }
            $deadline = Read-Time $Until
            $review = Read-Time $NextReview
            if ($deadline -ge $review -or [DateTimeOffset]::Now.AddMinutes($Minutes) -ge $deadline) {
                Stop-Alert 'No useful earlier response possible.'
            }
            $opportunity = $Reason -in 'Earlier','ExtraTask'
            if ($opportunity -and ($Policy -ne 'HighValue' -or $Minutes -gt 3)) {
                Stop-Alert 'Opportunity not permitted or too costly.'
            }
            if ($Reason -eq 'Earlier' -and $Gain -lt 30) { Stop-Alert 'Gain below 30 minutes.' }
            $why = switch ($Reason) {
                'Earlier' { "could finish about $Gain min sooner" }
                'ExtraTask' { 'could finish one more ticket today' }
                'Deadline' { 'deadline at risk' }
                'Cost' { 'avoidable cost at risk' }
            }
            $by = $deadline.ToString('HH:mm zzz')
            $message = "HumanTempo $Decision - $why. About $Minutes min. Answer in the coordinator by $by. Otherwise the decision waits for review."
        }
        if ($Action -eq 'Preview') { Write-Output "Preview only ($Route). $message"; exit 0 }
    }
    if (!(Test-Path -LiteralPath $file) -or ($saved = [IO.File]::ReadAllText($file)) -eq 'OFF') {
        Stop-Alert 'Slack is not armed.'
    }
    $key = ConvertTo-SecureString $saved
    $config = [Net.NetworkCredential]::new('', $key).Password | ConvertFrom-Json
    $expiry = [DateTimeOffset]::Parse($config.expires)
    if ($expiry -le [DateTimeOffset]::Now) { Stop-Alert 'Setup expired.' }
    if ($Route -and $config.route -ne $Route) { Stop-Alert 'Route mismatch.' }
    if ($Action -eq 'Status') {
        Write-Output "Armed for $($config.route) until $($config.expires). No delivery attempted."
        exit 0
    }
    if ($Action -ne 'Send') { Stop-Alert 'Missing send instruction.' }
    if ($Reason -eq 'Test') { Reserve-Attempt 'test' }
    else {
        Reserve-Attempt "decision-$Decision"
        if ($opportunity) { Reserve-Attempt "gap-$($review.UtcTicks)" }
    }
    if ([IO.File]::ReadAllText($file) -cne $saved) { Stop-Alert 'Route changed.' }
    Send-FixedMessage $config.url $message
    Write-Output 'Accepted by Slack. Phone receipt unknown.'
} catch { Stop-Alert 'Unable to verify local state or delivery. Do not retry automatically.' }
