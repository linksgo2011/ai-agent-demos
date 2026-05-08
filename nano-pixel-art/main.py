import argparse
import io
import os
from pathlib import Path
from typing import Tuple

try:
    from dotenv import load_dotenv
except Exception:
    def load_dotenv() -> None:
        return None

load_dotenv()

PIXEL_SIZE = 10

PIXEL_PROMPT = """
8-bit retro console pixel art portrait, NES/SNES era style,
true 8-bit pixel art, low resolution, solid color blocks,
no anti-aliasing, no dithering, hard edges only,
preserve identity, hairstyle and expression,
centered head portrait, clean background,
limited retro palette, high readability facial features,
cute and playful mood, lively expression, charming and friendly vibe.
""".strip()

NEGATIVE_PROMPT = """
realistic skin texture, painterly detail, smooth gradient,
anti-aliased edges, blurry, photographic style, 3D render
""".strip()


def _load_genai():
    try:
        import google.genai as genai
        from google.genai import types
        return genai, types
    except Exception:
        try:
            from google import genai
            from google.genai import types
            return genai, types
        except Exception as exc:
            raise RuntimeError("无法加载 google-genai。请先执行: pip install -r requirements.txt") from exc


def _extract_image_bytes(response) -> bytes:
    for candidate in response.candidates or []:
        content = getattr(candidate, "content", None)
        for part in getattr(content, "parts", None) or []:
            if part.inline_data and part.inline_data.data:
                return part.inline_data.data
    raise RuntimeError("模型未返回图片数据，请检查模型能力或 Key 权限。")


def _generate_image_response(client, model: str, contents, types):
    fallback_models = [
        model,
        "gemini-2.5-flash-image",
        "gemini-3.1-flash-image-preview",
        "gemini-3-pro-image-preview",
    ]
    seen = set()
    candidates = []
    for item in fallback_models:
        if item and item not in seen:
            seen.add(item)
            candidates.append(item)
    last_error = None
    for current_model in candidates:
        try:
            response = client.models.generate_content(
                model=current_model,
                contents=contents,
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            return response, current_model
        except Exception as exc:
            last_error = exc
            if "NOT_FOUND" in str(exc) or "not found" in str(exc).lower():
                continue
            raise
    raise RuntimeError(f"可用模型不可用，最后错误: {last_error}")


def preprocess_image(input_path: Path, size: int = 512):
    from PIL import Image, ImageOps

    image = Image.open(input_path).convert("RGB")
    image = ImageOps.exif_transpose(image)
    width, height = image.size
    side = min(width, height)
    left = (width - side) // 2
    top = (height - side) // 2
    image = image.crop((left, top, left + side, top + side))
    return image.resize((size, size), Image.Resampling.LANCZOS)


def generate_pixel_base(preprocessed_image, model: str, api_key: str, base_resolution: int) -> Tuple[object, str]:
    genai, types = _load_genai()
    from PIL import Image

    instruction = (
        f"{PIXEL_PROMPT}\n"
        f"output resolution target: {base_resolution}x{base_resolution}\n"
        f"negative prompt: {NEGATIVE_PROMPT}"
    )
    buffer = io.BytesIO()
    preprocessed_image.save(buffer, format="PNG")
    client = genai.Client(api_key=api_key)
    response, used_model = _generate_image_response(
        client=client,
        model=model,
        contents=[
            types.Part.from_text(text=instruction),
            types.Part.from_bytes(data=buffer.getvalue(), mime_type="image/png"),
        ],
        types=types,
    )
    image_bytes = _extract_image_bytes(response)
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return image.resize((base_resolution, base_resolution), Image.Resampling.NEAREST), used_model


def clean_pixel_colors(image, palette_size: int):
    from PIL import Image

    return image.quantize(
        colors=max(16, min(64, palette_size)),
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    ).convert("RGB")


def upscale_to_10px(image):
    from PIL import Image

    width, height = image.size
    return image.resize((width * PIXEL_SIZE, height * PIXEL_SIZE), Image.Resampling.NEAREST)


def overlay_normalized_grid(image, grid_color: str, grid_width: int):
    from PIL import ImageDraw

    output = image.copy()
    draw = ImageDraw.Draw(output)
    width, height = output.size
    for x in range(0, width, PIXEL_SIZE):
        draw.line((x, 0, x, height - 1), fill=grid_color, width=grid_width)
    for y in range(0, height, PIXEL_SIZE):
        draw.line((0, y, width - 1, y), fill=grid_color, width=grid_width)
    draw.line((width - 1, 0, width - 1, height - 1), fill=grid_color, width=grid_width)
    draw.line((0, height - 1, width - 1, height - 1), fill=grid_color, width=grid_width)
    return output


def run_pipeline(
    input_path: Path,
    output_path: Path,
    model: str,
    api_key: str,
    base_resolution: int,
    palette_size: int,
    grid_color: str,
    grid_width: int,
):
    preprocessed = preprocess_image(input_path=input_path)
    pixel_base, used_model = generate_pixel_base(
        preprocessed_image=preprocessed,
        model=model,
        api_key=api_key,
        base_resolution=base_resolution,
    )
    cleaned = clean_pixel_colors(pixel_base, palette_size=palette_size)
    upscaled = upscale_to_10px(cleaned)
    final_image = overlay_normalized_grid(
        upscaled,
        grid_color=grid_color,
        grid_width=max(1, grid_width),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_image.save(output_path)
    return used_model, output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="10像素块 8位风格人像像素画生成")
    parser.add_argument("--input-image", required=True, help="输入图片路径（JPG/PNG）")
    parser.add_argument("--output", default="output/pixel_10x.png", help="输出 PNG 路径")
    parser.add_argument("--base-resolution", type=int, default=64, choices=[32, 64], help="基础像素分辨率")
    parser.add_argument("--palette-size", type=int, default=32, help="调色板大小（16-64）")
    parser.add_argument("--grid-color", default="#000000", help="网格颜色")
    parser.add_argument("--grid-width", type=int, default=1, help="网格线宽")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("缺少 GEMINI_API_KEY，请在 .env 中配置。")
    model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
    input_path = Path(args.input_image).expanduser().resolve()
    if not input_path.exists():
        raise RuntimeError(f"输入图片不存在: {input_path}")
    base_dir = Path(__file__).resolve().parent
    output_path = (base_dir / args.output).resolve()
    used_model, saved_path = run_pipeline(
        input_path=input_path,
        output_path=output_path,
        model=model,
        api_key=api_key,
        base_resolution=args.base_resolution,
        palette_size=args.palette_size,
        grid_color=args.grid_color,
        grid_width=args.grid_width,
    )
    print(f"模型: {used_model}")
    print(f"输出图片: {saved_path}")
    print(f"像素块大小: {PIXEL_SIZE}")


if __name__ == "__main__":
    main()
