<?php
require_once "db_connect.php";

// Fetch data from the database
$sql = "SELECT * FROM focus_tracking ORDER BY timestamp DESC";
$result = $conn->query($sql);

// Prepare data for charts
$focus_data = ["Focused ✅" => 0, "Not Focused ❌" => 0];
$response_times = [];
$scores = [];

if ($result->num_rows > 0) {
    while($row = $result->fetch_assoc()) {
        // Count focus
        if (isset($focus_data[$row["focus_status"]])) {
            $focus_data[$row["focus_status"]]++;
        }

        // Collect response time and scores
        $response_times[] = $row["response_time"];
        $scores[] = $row["score"];
    }
}
$conn->close();
?>