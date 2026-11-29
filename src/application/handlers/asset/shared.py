from pathlib import Path

# from : current_file.py -> endpoints -> v1 -> api -> src -> backend -> /assets
UPLOAD_PATH = Path(__file__).resolve().parent.parent.parent.parent.parent / "assets"
UPLOAD_PATH.mkdir(parents=True, exist_ok=True)

# Allowed extension
allowed_exts = [".png", ".jpg", ".jpeg", ".webp", ".avif"]

# Allowed maximum 1MB
allowed_max_size = 1024 * 1024 * 1024
