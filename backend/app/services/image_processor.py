import io

from PIL import Image


class ImageProcessor:
    @staticmethod
    def load_from_bytes(data: bytes) -> Image.Image:
        try:
            img = Image.open(io.BytesIO(data))
            img.load()
            return img
        except Exception as e:
            raise ValueError(f"Не удалось загрузить изображение: {e}") from e

    @staticmethod
    def to_bytes(img: Image.Image, output_format: str = "png") -> bytes:
        buf = io.BytesIO()
        fmt = output_format.upper()
        if fmt == "WEBP":
            img.save(buf, format="WEBP", quality=95, lossless=False)
        else:
            img.save(buf, format="PNG", optimize=True)
        return buf.getvalue()

    @staticmethod
    def fit_to_max_dimension(img: Image.Image, max_dim: int = 2048) -> Image.Image:
        width, height = img.size
        if width <= max_dim and height <= max_dim:
            return img

        scale = max_dim / max(width, height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        return img.resize((new_width, new_height), Image.Resampling.LANCZOS)

    @staticmethod
    def ensure_rgb(img: Image.Image) -> Image.Image:
        if img.mode == "RGB":
            return img
        if img.mode == "RGBA":
            return img
        return img.convert("RGB")
