import boto3
import json

# Initialize the Bedrock Runtime client
bedrock_runtime = boto3.client(
    service_name='bedrock-runtime',
    region_name='us-west-2' # Ensure this matches your region
)

# Example: Invoke an OpenAI text model
model_id = 'openai.gpt-oss-120b-1:0'
body = {
    "messages": [
        {
            "role": "user",
            "content": "What is the capital of France?"
        }
    ],
    "max_completion_tokens": 200,
    "temperature": 0.7
}

response = bedrock_runtime.invoke_model(
        modelId=model_id,
        body=json.dumps(body),
        contentType='application/json',
        accept='application/json'
    )

response_body = json.loads(response['body'].read())
print(response_body['choices'][0]['message']['content'])
