SUPPORTED_IMAGE_FORMATS = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/bmp",
    "image/tiff",
}
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}

AVAILABLE_MODELS = {
    "birefnet-general": "BiRefNet General (лучшее качество)",
    "birefnet-portrait": "BiRefNet Portrait (портреты)",
    "isnet-general-use": "IS-Net General (быстрое, хорошее)",
    "u2net": "U2-Net (классическое)",
    "u2net_human_seg": "U2-Net Human (сегментация людей)",
    "bria-rmbg": "BRIA RMBG (коммерческие фото)",
    "silueta": "Silueta (самое быстрое)",
}

DEFAULT_MODEL_ID = "birefnet-general"

OUTPUT_FORMATS = {"png", "webp"}

MAX_IMAGE_DIMENSION = 4096
MIN_IMAGE_DIMENSION = 10
