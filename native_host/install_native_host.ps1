param(
    [Parameter(Mandatory = $true)]
    [string]$ExtensionId,

    [ValidateSet("All", "Comet", "Yandex", "Chrome", "Edge")]
    [string]$Browser = "All"
)

$ErrorActionPreference = "Stop"

$HostName = "com.planfixtools.scenario_watcher"
$NativeHostDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$HostCommandPath = Join-Path $NativeHostDir "planfix_scenario_watcher_host.cmd"
$BrowserConfigs = [ordered]@{
    Comet = @{
        Manifest = "manifest.comet.json"
        RegistryPaths = @(
            "HKCU:\Software\Perplexity\Comet\NativeMessagingHosts\$HostName",
            "HKCU:\Software\Chromium\NativeMessagingHosts\$HostName",
            "HKCU:\Software\Google\Chrome\NativeMessagingHosts\$HostName"
        )
    }
    Yandex = @{
        Manifest = "manifest.yandex.json"
        RegistryPaths = @(
            "HKCU:\Software\Yandex\YandexBrowser\NativeMessagingHosts\$HostName",
            "HKCU:\Software\Chromium\NativeMessagingHosts\$HostName",
            "HKCU:\Software\Google\Chrome\NativeMessagingHosts\$HostName"
        )
    }
    Chrome = @{
        Manifest = "manifest.chrome.json"
        RegistryPaths = @(
            "HKCU:\Software\Google\Chrome\NativeMessagingHosts\$HostName"
        )
    }
    Edge = @{
        Manifest = "manifest.edge.json"
        RegistryPaths = @(
            "HKCU:\Software\Microsoft\Edge\NativeMessagingHosts\$HostName"
        )
    }
}

if (-not (Test-Path -LiteralPath $HostCommandPath)) {
    throw "Native host command file not found: $HostCommandPath"
}

if ($ExtensionId -notmatch "^[a-p]{32}$") {
    Write-Warning "ExtensionId does not look like a Chrome/Edge extension id. Continuing anyway."
}

function New-NativeManifest {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    $manifest = [ordered]@{
        name = $HostName
        description = "Planfix Scenario Watcher Native Host"
        path = $HostCommandPath
        type = "stdio"
        allowed_origins = @("chrome-extension://$ExtensionId/")
    }

    $json = $manifest | ConvertTo-Json -Depth 5
    Set-Content -LiteralPath $Path -Value $json -Encoding UTF8
}

function Register-NativeHost {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RegistryPath,

        [Parameter(Mandatory = $true)]
        [string]$ManifestPath
    )

    if (-not (Test-Path -LiteralPath $RegistryPath)) {
        New-Item -Path $RegistryPath -Force | Out-Null
    }

    Set-Item -Path $RegistryPath -Value $ManifestPath
}

$Targets = if ($Browser -eq "All") {
    @("Comet", "Yandex", "Chrome", "Edge")
} else {
    @($Browser)
}

foreach ($Target in $Targets) {
    $Config = $BrowserConfigs[$Target]
    $ManifestPath = Join-Path $NativeHostDir $Config.Manifest
    New-NativeManifest -Path $ManifestPath
    foreach ($RegistryPath in $Config.RegistryPaths) {
        Register-NativeHost -RegistryPath $RegistryPath -ManifestPath $ManifestPath
        Write-Host "$Target native-host registered: $RegistryPath -> $ManifestPath"
    }
}

Write-Host "Done. Native host name: $HostName"
