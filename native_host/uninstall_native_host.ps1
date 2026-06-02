param(
    [ValidateSet("All", "Comet", "Yandex", "Chrome", "Edge")]
    [string]$Browser = "All"
)

$ErrorActionPreference = "Stop"

$HostName = "com.planfixtools.scenario_watcher"
$BrowserRegistryPaths = [ordered]@{
    Comet = @(
        "HKCU:\Software\Perplexity\Comet\NativeMessagingHosts\$HostName",
        "HKCU:\Software\Chromium\NativeMessagingHosts\$HostName",
        "HKCU:\Software\Google\Chrome\NativeMessagingHosts\$HostName"
    )
    Yandex = @(
        "HKCU:\Software\Yandex\YandexBrowser\NativeMessagingHosts\$HostName",
        "HKCU:\Software\Chromium\NativeMessagingHosts\$HostName",
        "HKCU:\Software\Google\Chrome\NativeMessagingHosts\$HostName"
    )
    Chrome = @(
        "HKCU:\Software\Google\Chrome\NativeMessagingHosts\$HostName"
    )
    Edge = @(
        "HKCU:\Software\Microsoft\Edge\NativeMessagingHosts\$HostName"
    )
}

function Unregister-NativeHost {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RegistryPath
    )

    if (Test-Path -LiteralPath $RegistryPath) {
        Remove-Item -LiteralPath $RegistryPath -Recurse -Force
        Write-Host "Removed: $RegistryPath"
    }
}

$Targets = if ($Browser -eq "All") {
    @("Comet", "Yandex", "Chrome", "Edge")
} else {
    @($Browser)
}

foreach ($Target in $Targets) {
    foreach ($RegistryPath in $BrowserRegistryPaths[$Target]) {
        Unregister-NativeHost -RegistryPath $RegistryPath
    }
}

Write-Host "Done. Native host unregistered where it was present."
