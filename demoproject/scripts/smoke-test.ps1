param(
    [string]$BaseUrl = "http://localhost:8081"
)

$ErrorActionPreference = "Stop"

function Test-Api {
    param(
        [string]$Path,
        [string]$Method = "GET",
        [object]$Body
    )

    $arguments = @{
        Uri = "$BaseUrl$Path"
        Method = $Method
        ContentType = "application/json"
    }
    if ($null -ne $Body) {
        $arguments.Body = $Body | ConvertTo-Json -Depth 5
    }
    $response = Invoke-RestMethod @arguments
    Write-Host "PASS $Method $Path"
    return $response
}

$page = Invoke-WebRequest -Uri "$BaseUrl/" -UseBasicParsing
if ($page.StatusCode -ne 200 -or $page.Content -notmatch "Find your next flight") {
    throw "Frontend page did not return the expected content"
}
Write-Host "PASS GET /"

Test-Api "/api/auth/login" "POST" @{ username = "demo-user"; password = "demo" } | Out-Null
Test-Api "/api/users/demo-user" | Out-Null
Test-Api "/api/flights/search?origin=SFO&destination=JFK" | Out-Null
Test-Api "/api/inventory/SW101/seats" | Out-Null
$booking = Test-Api "/api/bookings" "POST" @{
    user_id = "demo-user"
    flight_id = "SW101"
    passenger_name = "Demo Passenger"
}
Test-Api "/api/bookings" | Out-Null
Test-Api "/api/payments" "POST" @{
    booking_id = $booking.id
    amount = 249
    currency = "USD"
} | Out-Null
Test-Api "/api/tickets" "POST" @{
    booking_id = $booking.id
    passenger_name = "Demo Passenger"
    flight_id = "SW101"
} | Out-Null
Test-Api "/api/checkin" "POST" @{
    booking_id = $booking.id
    passenger_name = "Demo Passenger"
} | Out-Null
Test-Api "/api/notifications" "POST" @{
    user_id = "demo-user"
    message = "Your booking is confirmed"
    channel = "email"
} | Out-Null
Test-Api "/api/loyalty/demo-user/points" | Out-Null

Write-Host "All 11 application services passed through $BaseUrl"
