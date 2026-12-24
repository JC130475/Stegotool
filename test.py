# test.py
from PIL import Image
from codec import embed_message, extract_message
from pixels import get_pixel_order, text_to_bits

def test_roundtrip():
    img = Image.new("RGB", (40, 30), (120, 60, 200))
    order = get_pixel_order(40, 30, "test phrase")
    stego = embed_message(img.copy(), text_to_bits("hello"), order)
    assert extract_message(stego, order) == "hello"