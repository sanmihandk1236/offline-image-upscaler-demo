import argparse
from pathlib import Path
from PIL import Image

SUPPORTED = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tif', '.tiff'}


def upscale_image(src, dst, scale):
    with Image.open(src) as im:
        im = im.convert('RGB')
        new_size = (im.width * scale, im.height * scale)
        resized = im.resize(new_size, Image.LANCZOS)
        resized.save(dst, quality=95, optimize=True)
    return new_size


def main():
    parser = argparse.ArgumentParser(description='Offline batch image upscaler demo')
    parser.add_argument('input', type=Path, help='Input image file or folder')
    parser.add_argument('-o', '--output', type=Path, default=Path('upscaled'), help='Output folder')
    parser.add_argument('-s', '--scale', type=int, default=4, choices=[2, 4, 8], help='Upscale factor')
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)

    if args.input.is_file():
        files = [args.input]
    elif args.input.is_dir():
        files = [p for p in args.input.rglob('*') if p.suffix.lower() in SUPPORTED]
    else:
        raise SystemExit(f'Input not found: {args.input}')

    if not files:
        raise SystemExit('No supported images found.')

    for src in files:
        rel = src.name if args.input.is_file() else src.relative_to(args.input)
        dst = args.output / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.suffix.lower() not in {'.jpg', '.jpeg', '.png', '.webp'}:
            dst = dst.with_suffix('.png')
        try:
            size = upscale_image(src, dst, args.scale)
            print(f'{src} -> {dst} ({size[0]}x{size[1]})')
        except Exception as exc:
            print(f'Skip {src}: {exc}')

    print('Done.')


if __name__ == '__main__':
    main()