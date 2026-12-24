def convert_image(img):
    print("Converting image to necessary specifications...")
    return img.convert("RGB")


def embed_message(img, message_binary, pixel_order):
    print("Embedding data...")

    message_length = len(message_binary)
    header_string = list(format(message_length, '032b'))
    header_binary = [int(bit) for bit in header_string]
    full_payload = header_binary + message_binary

    data_idx = 0
    pixel_idx = 0
    total_bits_to_write = len(full_payload)

    max_capacity = len(pixel_order) * 3
    if total_bits_to_write > max_capacity:
        print(f"ERROR: Image is too small. Needed {total_bits_to_write} bits, have {max_capacity}.")
        return

    while data_idx < total_bits_to_write:
        x, y = pixel_order[pixel_idx]
        r, g, b = img.getpixel((x, y))

        if data_idx < total_bits_to_write:
            r = (r & ~1) | full_payload[data_idx]
            data_idx += 1

        if data_idx < total_bits_to_write:
            g = (g & ~1) | full_payload[data_idx]
            data_idx += 1

        if data_idx < total_bits_to_write:
            b = (b & ~1) | full_payload[data_idx]
            data_idx += 1

        img.putpixel((x, y), (r, g, b))
        pixel_idx += 1

    print("Success: Message embedded.")
    return img


def extract_message(img, pixel_order):
    print("Extracting data...")

    extracted_bits = ""
    pixel_idx = 0
    max_pixels = len(pixel_order)

    while len(extracted_bits) < 32:
        if pixel_idx >= max_pixels:
            print("Error: End of image reached. Wrong seed or no message.")
            return

        x, y = pixel_order[pixel_idx]
        r, g, b = img.getpixel((x, y))
        extracted_bits += str(r & 1) + str(g & 1) + str(b & 1)
        pixel_idx += 1

    header_binary = extracted_bits[:32]
    message_length = int(header_binary, 2)
    print(f"Header Detected: Message is {message_length} bits long.")

    total_bits_needed = 32 + message_length
    while len(extracted_bits) < total_bits_needed:
        if pixel_idx >= max_pixels:
            break

        x, y = pixel_order[pixel_idx]
        r, g, b = img.getpixel((x, y))
        extracted_bits += str(r & 1) + str(g & 1) + str(b & 1)
        pixel_idx += 1

    message_payload = extracted_bits[32:total_bits_needed]
    decoded_message = ""

    for i in range(0, len(message_payload), 8):
        byte_chunk = message_payload[i:i + 8]
        if len(byte_chunk) == 8:
            char_code = int(byte_chunk, 2)
            decoded_message += chr(char_code)

    return decoded_message
