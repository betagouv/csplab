from typing import Any


def image(name: str, alt: str | None = "Un atelier") -> dict[str, Any]:
    return {"name": name, "width": 800, "height": 450, "alt": alt}


def image_block(name: str, alt: str | None = "Un atelier") -> dict[str, Any]:
    return {"type": "image", "image": image(name, alt)}
