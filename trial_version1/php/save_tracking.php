<?php
header("Content-Type: application/json");
include "db_connect.php"; // Your connection file

$data = json_decode(file_get_contents("php://input"), true);

$student_id = $data['student_id'];
$timestamp = $data['timestamp'];
$focus_status = $data['focus_status'];
$activity_status = $data['activity_status'];
$heard_word = $data['heard_word'];
$correct_answer = $data['correct_answer'];
$score = $data['score'];
$response_time = $data['response_time'];

$sql = "INSERT INTO focus_tracking (student_id, timestamp, focus_status, activity_status, heard_word, correct_answer, score, response_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)";

$stmt = $conn->prepare($sql);
$stmt->bind_param("ssssssii", $student_id, $timestamp, $focus_status, $activity_status, $heard_word, $correct_answer, $score, $response_time);

if ($stmt->execute()) {
    echo json_encode(["status" => "success"]);
} else {
    echo json_encode(["status" => "error", "message" => $stmt->error]);
}
$stmt->close();
$conn->close();
?>
