# The U device in PowerShell. Universal device, unknown device, U.
# Three faces: "1", "0" and "u". Same four functions, same 22-character tape.
# PROVENANCE.md records contributions. Equal tables do not prove authorship.

function Get-U([string]$Why = "") {
    if ([string]::IsNullOrWhiteSpace($Why)) {
        throw "a u names the one observation that would settle it"
    }
    return "u"
}

function Assert-Face([string]$V) {
    if ($V -cne "1" -and $V -cne "0" -and $V -cne "u") {   # -cne: "U" is not u
        throw "expected 1, 0 or u as a string"
    }
    return $V
}

function Invoke-UNot([string]$A) {
    [void](Assert-Face $A)
    if ($A -eq "u") { return "u" }
    if ($A -eq "1") { return "0" }
    return "1"
}

function Invoke-UAnd([string]$A, [string]$B) {
    [void](Assert-Face $A); [void](Assert-Face $B)
    if ($A -eq "0" -or $B -eq "0") { return "0" }
    if ($A -eq "u" -or $B -eq "u") { return "u" }
    return "1"
}

function Invoke-UOr([string]$A, [string]$B) {
    [void](Assert-Face $A); [void](Assert-Face $B)
    if ($A -eq "1" -or $B -eq "1") { return "1" }
    if ($A -eq "u" -or $B -eq "u") { return "u" }
    return "0"
}

$Faces = @("1", "0", "u")
$Known = "01u10u000u0u11110u1uu1"
$Tape = ""
foreach ($a in $Faces) { $Tape += Invoke-UNot $a }
foreach ($a in $Faces) { foreach ($b in $Faces) { $Tape += Invoke-UAnd $a $b } }
foreach ($a in $Faces) { foreach ($b in $Faces) { $Tape += Invoke-UOr $a $b } }
$Guard = "0"
try { [void](Get-U "") } catch { $Guard = "1" }
$Tape += $Guard

Write-Output "tape       $Tape"
Write-Output "known      $Known"
Write-Output ("match      " + ($(if ($Tape -ceq $Known) { "1" } else { "0" })))
Write-Output ("all is     " + (Invoke-UOr "u" (Invoke-UNot "u")))
Write-Output ("and isn't  " + (Invoke-UAnd "u" (Invoke-UNot "u")))
