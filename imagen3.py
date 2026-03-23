from openai import OpenAI
client = OpenAI(api_key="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")

result = client.images.generate(
    model="gpt-image-1",
    prompt="A realistic photo of a soccer player scoring a header goal in a stadium, dramatic lighting",
    size="1024x1024"
)

# 이미지 저장
image_base64 = result.data[0].b64_json

import base64
with open("output.png", "wb") as f:
    f.write(base64.b64decode(image_base64))
