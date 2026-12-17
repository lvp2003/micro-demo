param(
    [Parameter(Mandatory = $true)]
    [string]$DockerHubUsername,

    [string]$Tag = "1.0.0",

    [switch]$BuildOnly
)

$images = @(
    @{ Folder = "frontend-service"; Image = "flight-frontend" },
    @{ Folder = "auth-service"; Image = "flight-auth-service" },
    @{ Folder = "user-service"; Image = "flight-user-service" },
    @{ Folder = "flight-search-service"; Image = "flight-search-service" },
    @{ Folder = "inventory-service"; Image = "flight-inventory-service" },
    @{ Folder = "booking-service"; Image = "flight-booking-service" },
    @{ Folder = "payment-service"; Image = "flight-payment-service" },
    @{ Folder = "ticket-service"; Image = "flight-ticket-service" },
    @{ Folder = "checkin-service"; Image = "flight-checkin-service" },
    @{ Folder = "notification-service"; Image = "flight-notification-service" },
    @{ Folder = "loyalty-service"; Image = "flight-loyalty-service" }
)

foreach ($item in $images) {
    $imageTag = "${DockerHubUsername}/$($item.Image):$Tag"
    Write-Host "Building $imageTag"
    docker build --pull=false -t $imageTag $item.Folder
    if ($LASTEXITCODE -ne 0) {
        throw "Docker build failed for $($item.Folder)"
    }
    if ($BuildOnly) {
        continue
    }
    docker push $imageTag
    if ($LASTEXITCODE -ne 0) {
        throw "Docker push failed for $imageTag"
    }
}
