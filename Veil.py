# must download pillow and pyfiglet libraries
from PIL import Image
import hashlib
import io
import os
import pyfiglet
import math
import numpy as np


pixel_List = []
message = ""
allBin = ""
decodedHeaderInt = ""
decodeBodyBin = ""

def to_8bit(char_int):
    return format(char_int, '08b')

def start():
    global img, width, height, pixel_List
    print("_________________________________________________________________________")
    
    veilHeader = pyfiglet.figlet_format("VEIL")
    print(veilHeader)
    
    print("Welcome to Veil...")  
    print("Hide or Seek")

    while True:
        mode = input("Choose mode: ")
        if mode == "Hide" or mode == "hide":
            print("Hide mode selected...")
            img = get_Image()
            width, height = image_Details(img)
            print("Choose a seed phrase")
            seed = input("Seed Phrase: ")
            pixel_List = get_pixel_order(width, height, seed)
            message_binary = getMessage()
            altered_Img = embed_message(img, message_binary, pixel_List)  
            if altered_Img is not None:
                saveImg(altered_Img)
            break
        elif mode == "Seek" or mode == "seek":
            print("Seek mode selected...")
            img = get_Image()
            width, height = image_Details(img)
            print("Choose a seed phrase")
            seed = input("Seed Phrase: ")
            pixel_List = get_pixel_order(width, height, seed)
            extract_message() 
            break
            
        else:
            print("Enter valid mode")

def image_Details(img): #returns touple of width, height
    print(f"Format: {img.format}")
    print(f"Mode: {img.mode}")
    print(f"Size: {img.size} (width, height)")
    print(f"Info: {img.info}")
    width = img.width
    height = img.height
    return(width, height)

def convert_Image(img):
    print("Converting image to necessary specifications...")
    #convert image to RGB and assign copy to
    new_image = img.convert("RGB")
    return new_image

def get_Image():
    image_name = input("Image path: ")
    img = Image.open(image_name)
    return convert_Image(img)


def get_pixel_order(width, height, seed):
    seed_value = int.from_bytes(
        hashlib.sha256(seed.encode("utf-8")).digest(),
        "big",
    )
    coordinates = np.indices((width, height)).reshape(2, -1).T
    shuffled = np.random.default_rng(seed_value).permutation(coordinates)
    return [tuple(map(int, coordinate)) for coordinate in shuffled]

def getMessage():
    binary_message = ""
    message = input("Write message to obfuscate: ")

    for char in message:
        # Get number id (integer) of character 
        char_int = ord(char)
        binary = to_8bit(char_int)
        binary_message += binary

    print(f"Binary Stream: {binary_message}")
    binary_message = list(binary_message)
    return [int(c) for c in binary_message]

def embed_message(img, message_binary, pixel_List):

    print("Embedding data...")


    message_length = len(message_binary)

    header_string = list(format(message_length, '032b')) #header of 32 bits
    header_binary = [int(c) for c in header_string] # Convert header string to a list of binary [0, 0, 1, 0...]

    full_payload = header_binary + message_binary

    data_idx = 0
    pixel_idx = 0
    total_bits_to_write = len(full_payload)
    
    # Check that we have enough pixels
    max_capacity = len(pixel_List) * 3
    if total_bits_to_write > max_capacity:
        print(f"ERROR: Image is too small. Needed {total_bits_to_write} bits, have {max_capacity}.")
        return


    while data_idx < total_bits_to_write:
        # Get the coordinate from your shuffled list
        x, y = pixel_List[pixel_idx]
        
        # Get current pixel colors
        r, g, b = img.getpixel((x, y))
        
        # Modify Red (if we still have data to write)
        if data_idx < total_bits_to_write:
            # & ~1 clears the last bit, | adds our new bit
            r = (r & ~1) | full_payload[data_idx]
            data_idx += 1
            
        # Modify Green
        if data_idx < total_bits_to_write:
            g = (g & ~1) | full_payload[data_idx]
            data_idx += 1
            
        # Modify Blue
        if data_idx < total_bits_to_write:
            b = (b & ~1) | full_payload[data_idx]
            data_idx += 1
            
        # Update the pixel in the image
        img.putpixel((x, y), (r, g, b))
        
        # Move to the next pixel
        pixel_idx += 1

    print("Success: Message embedded.")
    return img

def extract_message():
    global img
    global pixel_List
    
    print("Extracting data...")
    
    extracted_bits = ""
    pixel_idx = 0
    max_pixels = len(pixel_List)
    
    while len(extracted_bits) < 32:
        if pixel_idx >= max_pixels:
            print("Error: End of image reached. Wrong seed or no message.")
            return

        x, y = pixel_List[pixel_idx]
        r, g, b = img.getpixel((x, y))
        
        # Extract the LSB (Least Significant Bit) from each color
        extracted_bits += str(r & 1)
        extracted_bits += str(g & 1)
        extracted_bits += str(b & 1)
        
        pixel_idx += 1
        

    # We only want the first 32 for the header.
    header_binary = extracted_bits[:32]
    
    # Convert that binary string to an integer (The Length)
    msg_length = int(header_binary, 2)
    print(f"Header Detected: Message is {msg_length} bits long.")
    

    # Calculate exactly how many total bits we need (Header + Body)
    total_bits_needed = 32 + msg_length
    
    # Continue the loop from where pixel_idx left off
    while len(extracted_bits) < total_bits_needed:
        if pixel_idx >= max_pixels:
            break # Stop if we run out of pixels
            
        x, y = pixel_List[pixel_idx]
        r, g, b = img.getpixel((x, y))
        
        extracted_bits += str(r & 1)
        extracted_bits += str(g & 1)
        extracted_bits += str(b & 1)
        
        pixel_idx += 1

    # Slice off the header (first 32) and take only the message length
    message_payload = extracted_bits[32 : 32 + msg_length]
    
    decoded_message = ""
    
    # Loop through the string in chunks of 8 (Byte by Byte)
    for i in range(0, len(message_payload), 8):
        byte_chunk = message_payload[i : i+8]
        
        # Only convert if we have a full 8 bits (avoids errors at the end)
        if len(byte_chunk) == 8:
            char_code = int(byte_chunk, 2) # Turn "01000001" -> 65
            decoded_message += chr(char_code) # Turn 65 -> "A"

    print("\n------------------------------------------------")
    print(f"SECRET MESSAGE: {decoded_message}")
    print("------------------------------------------------\n")

def saveImg(img):
    print("Don't include filetype (ex. '.png' '.jpg')")
    newName = input("Name new image: ")
    img.save(f'{newName}.png')

start()