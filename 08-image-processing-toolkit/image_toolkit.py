import argparse
from pathlib import Path

import cv2


EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}


def main():
    parser = argparse.ArgumentParser(description="Process images in a directory")
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--width", type=int, default=800)
    parser.add_argument("--faces", action="store_true")
    args = parser.parse_args()

    if args.width < 1:
        parser.error("Width must be positive.")
    if not args.input_dir.is_dir():
        parser.error("Input directory does not exist.")

    args.output_dir.mkdir(parents=True, exist_ok=True)

    detector = None
    if args.faces:
        cascade = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
        detector = cv2.CascadeClassifier(str(cascade))
        if detector.empty():
            parser.error("Face detection model is unavailable.")

    count = 0

    for path in sorted(args.input_dir.iterdir()):
        if path.suffix.lower() not in EXTENSIONS or not path.is_file():
            continue

        image = cv2.imread(str(path))
        if image is None:
            print(f"Skipped unreadable image: {path.name}")
            continue

        height, width = image.shape[:2]
        new_height = max(1, round(height * args.width / width))
        resized = cv2.resize(image, (args.width, new_height))
        gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

        gray_output = args.output_dir / f"{path.stem}_gray.png"
        if not cv2.imwrite(str(gray_output), gray):
            raise OSError(f"Could not write {gray_output}")

        if detector is not None:
            annotated = resized.copy()
            faces = detector.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5
            )
            for x, y, face_width, face_height in faces:
                cv2.rectangle(
                    annotated,
                    (x, y),
                    (x + face_width, y + face_height),
                    (0, 255, 0),
                    2,
                )
            face_output = args.output_dir / f"{path.stem}_faces.png"
            if not cv2.imwrite(str(face_output), annotated):
                raise OSError(f"Could not write {face_output}")

        count += 1

    print(f"Processed {count} image(s).")


if __name__ == "__main__":
    main()
