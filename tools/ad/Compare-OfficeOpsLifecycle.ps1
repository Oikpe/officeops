#requires -Version 5.1
#requires -Modules ActiveDirectory
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('Setup','Generate','Plan','Onboard','Offboard','Cleanup')]
    [string]$Mode,
    [ValidatePattern('^[a-z][a-z0-9]{2,7}$')]
    [string]$RunId = 'pilot01',
    [ValidateSet(3,20,100,500)] [int]$Population = 20,
    [string]$DataRoot = 'C:\OfficeOps\Automation',
    [switch]$Apply
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module ActiveDirectory
$server = 'dc01.officeops.test'
$root = 'OU=AutomationLab,DC=officeops,DC=test'
$domain = 'officeops.test'
$departments = @('Finance','Operations','IT')
$groups = @{}
$marker = "OfficeOps benchmark:$RunId"
$mutating = $Mode -in @('Setup','Onboard','Offboard','Cleanup')
if ($mutating -and -not $Apply) { throw 'Mutation requires -Apply. Use Plan for read-only preview.' }
if ($env:COMPUTERNAME -ne 'DC01' -or (Get-ADDomain -Server $server).DNSRoot -ne $domain) { throw 'Wrong server/domain.' }
$ou = Get-ADOrganizationalUnit -Identity $root -Server $server
if ($ou.ObjectGUID.ToString() -ne '380c096e-4c94-4c79-9824-ee6582929561') { throw 'Unexpected automation OU identity.' }
foreach ($dept in $departments) {
    $name = 'GG_AB_' + $dept
    $dn = "CN=$name,$root"
    $g = @(Get-ADGroup -LDAPFilter "(sAMAccountName=$name)" -Server $server -Properties Description)
    if ($g.Count -eq 0 -and $Mode -eq 'Setup') {
        $g = @(New-ADGroup -Name $name -SamAccountName $name -Path $root -GroupScope Global -GroupCategory Security -Description 'OfficeOps benchmark only' -Server $server -PassThru)
        $g = @(Get-ADGroup -Identity $g[0].DistinguishedName -Server $server -Properties Description)
    }
    if ($g.Count -ne 1 -or $g[0].DistinguishedName -ne $dn -or $g[0].GroupCategory -ne 'Security' -or $g[0].GroupScope -ne 'Global' -or $g[0].Description -ne 'OfficeOps benchmark only') { throw "Missing or unexpected benchmark group: $name" }
    $groups[$dept] = $dn
}
if ($Mode -eq 'Setup') { $groups.GetEnumerator() | Sort-Object Name | Format-Table Name,Value; return }
$datasetDir = Join-Path $DataRoot 'datasets'
$resultDir = Join-Path $DataRoot 'results'
$csv = Join-Path $datasetDir "$RunId-$Population.csv"
function New-ExpectedRows {
    for ($i=1; $i -le $Population; $i++) {
        $sam = 'ab-{0}-{1:D4}' -f $RunId,$i
        $dept = $departments[($i-1) % 3]
        [pscustomobject]@{ SamAccountName=$sam; Department=$dept; UserPrincipalName="$sam@$domain" }
    }
}
$expected = @(New-ExpectedRows)
if ($Mode -eq 'Generate') {
    New-Item -ItemType Directory -Path $datasetDir -Force | Out-Null
    if (Test-Path -LiteralPath $csv) { throw "Dataset already exists: $csv" }
    $expected | Export-Csv -LiteralPath $csv -NoTypeInformation -Encoding UTF8
    Write-Host "Generated $Population rows: $csv"
    return
}
$rows = @(Import-Csv -LiteralPath $csv)
if ($rows.Count -ne $Population) { throw 'Unexpected CSV row count.' }
for ($i=0; $i -lt $rows.Count; $i++) {
    foreach ($field in @('SamAccountName','Department','UserPrincipalName')) {
        if ($rows[$i].$field -cne $expected[$i].$field) { throw "CSV mismatch at row $($i+1): $field" }
    }
}
function Find-User($row) {
    $found = @(Get-ADUser -LDAPFilter "(sAMAccountName=$($row.SamAccountName))" -Server $server -Properties Description,Department,MemberOf,PrimaryGroupID)
    if ($found.Count -gt 1) { throw 'Duplicate SAM account.' }
    if ($found.Count -eq 0) { return $null }
    $u = $found[0]
    if ($u.DistinguishedName -ne "CN=$($row.SamAccountName),$root" -or $u.Description -ne $marker -or $u.Department -ne $row.Department -or $u.UserPrincipalName -ne $row.UserPrincipalName -or $u.PrimaryGroupID -ne 513) { throw "Identity/scope mismatch: $($row.SamAccountName)" }
    $memberships = @($u.MemberOf | Where-Object { $_ })
    if (@($memberships | Where-Object { $_ -ne $groups[$row.Department] }).Count -gt 0) { throw "Unexpected membership: $($row.SamAccountName)" }
    return $u
}
function Has-Group($u,$row) { return ($null -ne $u -and $u.MemberOf -contains $groups[$row.Department]) }
function New-RandomPassword {
    $bytes = New-Object byte[] 24
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes); return ConvertTo-SecureString ('Aa9!' + [Convert]::ToBase64String($bytes)) -AsPlainText -Force }
    finally { $rng.Dispose(); [Array]::Clear($bytes,0,$bytes.Length) }
}
$started = Get-Date
$timer = [Diagnostics.Stopwatch]::StartNew()
$plan = @()
# Validate every row before writing any AD object.
foreach ($row in $rows) {
    $u = Find-User $row
    $action = 'NoChange'
    if ($Mode -in @('Plan','Onboard')) {
        if ($null -eq $u) {
            $conflict = @(Get-ADObject -LDAPFilter "(|(sAMAccountName=$($row.SamAccountName))(userPrincipalName=$($row.UserPrincipalName)))" -Server $server)
            if ($conflict.Count) { throw "Identity conflict: $($row.SamAccountName)" }
            $action = 'Create'
        } elseif (-not $u.Enabled -or -not (Has-Group $u $row)) { throw "Existing account is not in onboarded state: $($row.SamAccountName)" }
    } elseif ($Mode -eq 'Offboard') {
        if ($null -eq $u) { throw "Missing account: $($row.SamAccountName)" }
        if ($u.Enabled -or (Has-Group $u $row)) { $action = 'Disable' }
    } elseif ($Mode -eq 'Cleanup') {
        if ($null -ne $u) {
            if ($u.Enabled -or (Has-Group $u $row)) { throw "Offboard before cleanup: $($row.SamAccountName)" }
            $action = 'Delete'
        }
    }
    $plan += [pscustomobject]@{ Row=$row; Action=$action; Guid=if ($null -ne $u) { $u.ObjectGUID } else { $null } }
}
if ($Mode -eq 'Plan') {
    $timer.Stop()
    $plan | Group-Object Action | Select-Object Name,Count | Format-Table
    Write-Host ('PLAN ONLY: {0} rows; no AD mutations; elapsed={1:N3}s' -f $rows.Count,$timer.Elapsed.TotalSeconds)
    return
}
New-Item -ItemType Directory -Path $resultDir -Force | Out-Null
$log = Join-Path $resultDir ('{0}-{1}-{2}-{3}.csv' -f $RunId,$Population,$Mode,(Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$results = New-Object 'System.Collections.Generic.List[object]'
$failure = $false
foreach ($item in $plan) {
    $row = $item.Row
    $created = $null
    try {
        # Revalidate exact object before mutation; never use a broad delete.
        $u = Find-User $row
        if ($item.Guid -and ($null -eq $u -or $u.ObjectGUID -ne $item.Guid)) { throw 'Object changed since preflight.' }
        switch ($item.Action) {
            'Create' {
                if ($null -ne $u) { throw 'Account appeared since preflight.' }
                $created = New-ADUser -Name $row.SamAccountName -SamAccountName $row.SamAccountName -UserPrincipalName $row.UserPrincipalName -Department $row.Department -Description $marker -Path $root -Enabled $false -AccountNotDelegated $true -Server $server -PassThru
                $password = New-RandomPassword
                try { Set-ADAccountPassword -Identity $created.ObjectGUID -Reset -NewPassword $password -Server $server }
                finally { $password.Dispose() }
                Add-ADGroupMember -Identity $groups[$row.Department] -Members $created.DistinguishedName -Server $server
                Enable-ADAccount -Identity $created.ObjectGUID -Server $server
            }
            'Disable' {
                if ($u.Enabled) { Disable-ADAccount -Identity $u.ObjectGUID -Server $server }
                if (Has-Group $u $row) { Remove-ADGroupMember -Identity $groups[$row.Department] -Members $u.DistinguishedName -Server $server -Confirm:$false }
            }
            'Delete' {
                if ($u.Enabled -or (Has-Group $u $row)) { throw 'Account not safely offboarded.' }
                Remove-ADUser -Identity $u.ObjectGUID -Server $server -Confirm:$false
            }
        }
        $after = Find-User $row
        if ($Mode -eq 'Onboard' -and ($null -eq $after -or -not $after.Enabled -or -not (Has-Group $after $row))) { throw 'Onboard postcondition failed.' }
        if ($Mode -eq 'Offboard' -and ($null -eq $after -or $after.Enabled -or (Has-Group $after $row))) { throw 'Offboard postcondition failed.' }
        if ($Mode -eq 'Cleanup' -and $null -ne $after) { throw 'Cleanup postcondition failed.' }
        $results.Add([pscustomobject]@{SamAccountName=$row.SamAccountName;Department=$row.Department;Action=$item.Action;Status='PASS';ObjectGuid=if ($null -ne $after) {$after.ObjectGUID} else {$item.Guid};Error=''})
    } catch {
        $message = $_.Exception.Message
        if ($null -ne $created) { try { Disable-ADAccount -Identity $created.ObjectGUID -Server $server } catch { Write-Warning 'Could not disable partially created account; inspect immediately.' } }
        $results.Add([pscustomobject]@{SamAccountName=$row.SamAccountName;Department=$row.Department;Action=$item.Action;Status='FAIL';ObjectGuid=$item.Guid;Error=$message})
        $failure = $true
        break
    }
}
$timer.Stop()
$results | Export-Csv -LiteralPath $log -NoTypeInformation -Encoding UTF8
$results | Group-Object Action,Status | Select-Object Name,Count | Format-Table
[pscustomobject]@{RunId=$RunId;Population=$Population;Mode=$Mode;Start=$started.ToString('o');End=(Get-Date).ToString('o');ElapsedSeconds=[Math]::Round($timer.Elapsed.TotalSeconds,3);Processed=$results.Count;Failures=@($results | Where-Object Status -eq 'FAIL').Count;Log=$log} | Format-List
if ($failure) { throw 'Stopped at first failure. Inspect CSV; no automatic broad rollback.' }

