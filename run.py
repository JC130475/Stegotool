from PIL import Image

from codec import convert_image, embed_message, extract_message
from pixels import get_pixel_order, text_to_bits


def print_banner():
    print("----------------------------------------------------")
    print("Welcome to STEGOTOOL")
    print("Modes: Hide or Seek")
    print("----------------------------------------------------")


def image_details(img):
    print(f"Format: {img.format}")
    print(f"Mode: {img.mode}")
    print(f"Size: {img.size} (width, height)")
    print(f"Info: {img.info}")
    return img.width, img.height


def get_image():
    image_name = input("Image path: ")
    return convert_image(Image.open(image_name))


def load_session():
    img = get_image()
    width, height = image_details(img)
    seed = input("Seed phrase: ")
    return img, get_pixel_order(width, height, seed)


def save_img(img):
    print("Don't include filetype (ex. '.png' '.jpg')")
    new_name = input("Name new image: ")
    img.save(f'{new_name}.png')


def main():
    print_banner()
    while True:
        mode = input("Choose mode: ").strip().lower()
        if mode == "hide":
            print("Hide mode selected...")
            img, pixel_order = load_session()
            message = input("Write message to obfuscate: ")
            message_binary = text_to_bits(message)
            altered_img = embed_message(img, message_binary, pixel_order)
            if altered_img is not None:
                save_img(altered_img)
            break
        elif mode == "seek":
            print("Seek mode selected...")
            img, pixel_order = load_session()
            message = extract_message(img, pixel_order)
            print(f"----------------------------------------\n {message} \n----------------------------------------")
            break
        else:
            print("Enter valid mode")


if __name__ == "__main__":
    main()
