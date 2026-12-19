# must download pillow and pyfiglet libraries
from PIL import Image
import hashlib
import io
import os
import random
import pyfiglet
import math


pixelList = []
message = ""
allBin = ""
messageBin = []
a = 0
n = 0
decodedHeaderInt = ""
decodeBodyBin = ""
bodyBinary = ""

def to_8bit(char_int):
    return format(char_int, '08b')

def start():
    print("_________________________________________________________________________")
    
    veilHeader = pyfiglet.figlet_format("VEIL")
    print(veilHeader)
    
    print("Welcome to Veil...")  
    print("Hide or Seek")

    while True:
        mode = input("Choose mode: ")
        if mode == "Hide" or mode == "hide":
            print("Hide mode selected...")
            getImg()
            getPixelList()
            shufflePixelList()
            getMessage()
            embed_message()  
            saveImg()
            break
        elif mode == "Seek" or mode == "seek":
            print("Seek mode selected...")
            getImg()
            getPixelList()
            shufflePixelList()
            extract_message() 
            
        else:
            print("Enter valid mode")

def imgDetails():
    global img
    print(f"Format: {img.format}")
    print(f"Mode: {img.mode}")
    print(f"Size: {img.size} (width, height)")
    print(f"Info: {img.info}")
    global width
    global height
    width = img.width
    height = img.height

def convertImg():
    global img
    print("Converting image to necessary specifications...")
    img = img.convert("RGB")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    img = Image.open(buffer)

def getImg():
    print("Select an image...")
    print("Ensure your image is in the photos file of Veil")
    imageName = input("Image Name: ")
    #Works with any file organization as long as photos is next to veil.py
    baseDir = os.path.dirname(__file__)
    absPath = os.path.abspath(os.path.join(baseDir,"photos", imageName))
    #Image.open("filepath")
    global img
    img = Image.open(absPath)
    convertImg()
    imgDetails()
    

def shufflePixelList():
    print("Choose a seed phrase")
    seedPhrase = input("Seed Phrase: ")
    global seedPhraseBytes
    seedPhraseBytes = seedPhrase.encode("utf-8")

    #hash function
    global hash
    hash_obj = hashlib.sha256(seedPhraseBytes)
    hash = hash_obj.digest()
    seed = int.from_bytes(hash, "big")
    global rng
    rng = random.Random(seed)
    rng.shuffle(pixelList)

def getPixelList():
    x = 0
    y = 0
    
    while x < height:
        while y < height:
            pixelList.append((x,y))
            y += 1
        y = 0
        x += 1

def getMessage():
    global allBin
    allBin = ""
    message = input("Write message to obfuscate: ")

    for char in message:
        # Get number id (integer) of character 
        
        char_int = ord(char)
        binary=to_8bit(char_int)

        allBin += binary

    print(f"Binary Stream: {allBin}")
    #add binary to the list
    global messageBin
    messageBin = []

    for bit in allBin:
        messageBin.append(int(bit))
def embed_message():
    global img
    global messageBin
    global pixelList

    print("Embedding data...")


    msg_len = len(messageBin)

    header_string = format(msg_len, '032b')
    
    # Convert header string to a list of integers [0, 0, 1, 0...]
    full_payload = []
    for bit in header_string:
        full_payload.append(int(bit))
    

    full_payload.extend(messageBin)

    # STEP C: Write it all to the pixels in one loop
    data_idx = 0
    pixel_idx = 0
    total_bits_to_write = len(full_payload)
    
    # Safety Check: Do we have enough pixels?
    # We need 3 bits (R, G, B) per pixel.
    max_capacity = len(pixelList) * 3
    if total_bits_to_write > max_capacity:
        print(f"ERROR: Image is too small. Needed {total_bits_to_write} bits, have {max_capacity}.")
        return

    while data_idx < total_bits_to_write:
        # Get the coordinate from your shuffled list
        x, y = pixelList[pixel_idx]
        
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

def extract_message():
    global img
    global pixelList
    
    print("Extracting data...")
    
    extracted_bits = ""
    pixel_idx = 0
    max_pixels = len(pixelList)
    
    while len(extracted_bits) < 32:
        if pixel_idx >= max_pixels:
            print("Error: End of image reached. Wrong seed or no message.")
            return

        x, y = pixelList[pixel_idx]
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
            
        x, y = pixelList[pixel_idx]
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

def saveImg():
    print("Don't include filetype (ex. '.png' '.jpg')")
    newName = input("Name new image: ")
    img.save(f'{newName}.png')

def getHeader():
    global n
    global a
    global decodedHeaderInt
    while n < 8:
        r, g, b = img.getpixel(pixelList[n])
        #get the lsb of each channel
        r = r & 1
        r = bin(r)[2:]
        a +=1
        g = g & 1
        g = bin(g)[2:]
        a +=1
        b = b & 1
        b = bin(b)[2:]
        a +=1

        #set the changes to the pixel
        decodedHeaderInt += r + g + b

        n+=1
    #turn binary into an integer.
    decodedHeaderInt = int(decodedHeaderInt, 2)
    print(decodedHeaderInt)
    print("GetHeader done...")

def getBody():
    print("Beginning getBody function...")
    global n
    global a
    global decodedHeaderInt
    global decodeBodyBin
    #maybe error?
    while n < ((math.floor(decodedHeaderInt)//3)+3):
        r, g, b = img.getpixel(pixelList[n])
        #get the lsb of each channel
        r = r & 1
        r = bin(r)[2:]
        a +=1
        g = g & 1
        g = bin(g)[2:]
        a += 1
        b = b & 1
        b = bin(b)[2:]
        a +=1
        
        #compile binary into list
        decodeBodyBin += r + g + b
        
        n+=1

    print("This is an error marker")
    print(repr(decodeBodyBin))
    output = int(decodeBodyBin, 2)
    output = output.to_bytes(len(decodeBodyBin)//8, 'big')
    output = output.decode('ascii')
    print("Decoded:")
    print(output)
start()