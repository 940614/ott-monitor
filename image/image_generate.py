from diffusers import StableDiffusionPipeline
import torch

model_id = "sd-legacy/stable-diffusion-v1-5"

pipe = StableDiffusionPipeline.from_pretrained(model_id, torch_dtype=torch.float32)
pipe = pipe.to("cuda")

prompt = "A cyberpunk dog wearing sunglasses, 4k digital art, highly detailed"

image = pipe(
    prompt,
    num_inference_steps=15,
    height=512,
    width=512
).images[0]

image.save("result.png")
print("완료")