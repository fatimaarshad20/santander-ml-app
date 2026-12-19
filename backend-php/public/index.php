
<?php

header("Content-Type: application/json");

function respond($data, $status = 200) {
    http_response_code($status);
    echo json_encode($data);
    exit;
}

function runInference($payload) {

    $python = getenv("SANTANDER_PYTHON") ?: "python";

    $script = __DIR__ . "/../inference.py";

    $command = [$python, $script];

    $descriptors = [
        0 => ["pipe", "r"],
        1 => ["pipe", "w"],
        2 => ["pipe", "w"]
    ];

    $process = proc_open($command, $descriptors, $pipes);

    if (!is_resource($process)) {
        respond([
            "error" => "Unable to start Python inference engine"
        ], 500);
    }

    fwrite($pipes[0], json_encode($payload));
    fclose($pipes[0]);

    $output = stream_get_contents($pipes[1]);
    fclose($pipes[1]);

    $errors = stream_get_contents($pipes[2]);
    fclose($pipes[2]);

    $exitCode = proc_close($process);

    $result = json_decode($output, true);

    if (!is_array($result)) {
        error_log("Inference output: " . $output);
        error_log("Inference error: " . $errors);

        respond([
            "error" => "Invalid inference engine response"
        ], 500);
    }

    if ($exitCode !== 0) {

        $status = (
            isset($result["missing"]) ||
            isset($result["extra"]) ||
            ($result["error"] ?? "") === "Invalid input"
        ) ? 400 : 500;

        respond($result, $status);
    }

    respond($result);
}


$method = $_SERVER["REQUEST_METHOD"];

$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);


if ($method === "OPTIONS") {

    header("Access-Control-Allow-Origin: *");
    header("Access-Control-Allow-Methods: GET, POST, OPTIONS");
    header("Access-Control-Allow-Headers: Content-Type");

    http_response_code(204);
    exit;
}

header("Access-Control-Allow-Origin: *");


if ($path === "/health" && $method === "GET") {

    runInference([
        "_action" => "health"
    ]);
}


if ($path === "/predict" && $method === "POST") {

    $raw = file_get_contents("php://input");

    $data = json_decode($raw, true);

    if (
        json_last_error() !== JSON_ERROR_NONE ||
        !is_array($data) ||
        array_is_list($data)
    ) {
        respond([
            "error" => "Expected a JSON object"
        ], 400);
    }

    runInference($data);
}


respond([
    "error" => "Endpoint not found"
], 404);

?>
