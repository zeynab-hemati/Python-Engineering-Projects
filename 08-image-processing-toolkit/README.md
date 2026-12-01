# Image Processing Toolkit

A collection of practical image operations for inspecting, transforming, and exporting images through reusable processing steps.

## Features
- Load common image formats supported by the installed imaging library.
- Resize, crop, rotate, and convert images using explicit options.
- Apply selected enhancement or filter operations where implemented.
- Preserve aspect ratio when requested and report unsupported inputs clearly.
- Process individual images or batches, with output paths controlled by the user.

## Architecture
Image input/output is isolated from transformation functions. Each operation accepts an image and options, while a pipeline or command interface selects and composes operations. This design makes transformations reusable and avoids coupling image logic to the user interface.

## Requirements
- Python 3.10 or newer
- pip
- Dependencies listed in `requirements.txt` (for example, Pillow if used by this project)

## Setup and run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python main.py --help
python main.py --input images/source.jpg --output output/result.jpg
```
Use paths and option names supported by the projectâ€™s command-line interface. Keep original files when performing destructive transformations.
