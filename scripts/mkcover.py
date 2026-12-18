import subprocess
from PIL import Image, ImageFilter
b = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", "6.2", "-i", "g2.mp4", "-frames:v", "1", "-vf", "scale=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
im = Image.frombytes("RGB", (1080, 1920), b)
out = im.filter(ImageFilter.GaussianBlur(30)); out.paste(im, (0, 300))
out.paste(im.crop((0, 0, 1080, 300)).filter(ImageFilter.GaussianBlur(18)), (0, 0)); out.save("cover_bg.jpg", quality=93)
