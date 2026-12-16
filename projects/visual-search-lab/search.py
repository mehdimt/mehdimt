"""Small RGB histogram retrieval example; standard library only."""
from math import sqrt

Pixel = tuple[int, int, int]
Image = list[list[Pixel]]


def embedding(image: Image, bins: int = 4) -> tuple[float, ...]:
    if type(bins) is not int or not 2 <= bins <= 16:
        raise ValueError("bins must be an integer from 2 to 16")
    if not image or not image[0] or any(len(row) != len(image[0]) for row in image):
        raise ValueError("Expected nonempty rectangular RGB image")
    h, w = len(image), len(image[0])
    if h < 2 or w < 2:
        raise ValueError("At least 2 x 2 pixels required")
    # Four spatial cells, each with a joint RGB histogram.
    stride = bins ** 3
    vector = [0.0] * (4 * stride)
    for y, row in enumerate(image):
        for x, pixel in enumerate(row):
            if len(pixel) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in pixel):
                raise ValueError("Invalid RGB pixel")
            r, g, b = [v * bins // 256 for v in pixel]
            cell = (2 * y // h) * 2 + (2 * x // w)
            vector[cell * stride + r * bins * bins + g * bins + b] += 1
    norm = sqrt(sum(v*v for v in vector))
    return tuple(v / norm for v in vector)


def search(query: Image, catalog: dict[str, Image], k: int = 3) -> list[tuple[str, float]]:
    if type(k) is not int or k < 0:
        raise ValueError("Invalid k")
    q = embedding(query)
    result = []
    for key, image in catalog.items():
        score = sum(a*b for a, b in zip(q, embedding(image)))
        result.append((key, min(1.0, max(0.0, score))))
    return sorted(result, key=lambda x: (-x[1], x[0]))[:k]


def swatch(top: Pixel, bottom: Pixel) -> Image:
    return [[top] * 8 for _ in range(4)] + [[bottom] * 8 for _ in range(4)]


if __name__ == "__main__":
    red, blue, gray = (240, 32, 32), (32, 32, 240), (128, 128, 128)
    query = swatch(red, blue)
    catalog = {"matching": swatch(red, blue), "reversed": swatch(blue, red),
               "partial": swatch(red, gray), "gray": swatch(gray, gray)}
    for item, score in search(query, catalog, 4):
        print(f"{item}: {score:.3f}")
