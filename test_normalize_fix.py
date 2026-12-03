from shared.models.execution import ExecutionRequest
from shared.models.openai_converter import OpenAIRequestConverter

def normalize_request(request):
    if isinstance(request, ExecutionRequest):
        return request
    if isinstance(request, dict) and "model" in request and "metadata" in request:
        return OpenAIRequestConverter.to_execution_request(request)
    return ExecutionRequest.from_dict(request)

d = {
    "task_id": 123,
    "subtask_id": 456,
    "task_title": "Test Task",
    "type": "online",
    "prompt": "Hello world"
}

req = normalize_request(d)
print(type(req), req.task_id, req.subtask_id, req.prompt)
