# Mesmo instalador de instalar.ps1, com o nome usado no kit de escrita.
# Same installer as instalar.ps1, under the name used by the writing kit.
# Aceita as opções em português ou em inglês. / Accepts Portuguese or English options.
param(
    [Alias("Test")][switch]$Teste,
    [Alias("SkipSkills")][switch]$PularSkills,
    [switch]$Drivers
)
$opcoes = @{}
if ($Teste) { $opcoes["Teste"] = $true }
if ($PularSkills) { $opcoes["PularSkills"] = $true }
if ($Drivers) { $opcoes["Drivers"] = $true }
& (Join-Path $PSScriptRoot "instalar.ps1") @opcoes
exit $LASTEXITCODE
