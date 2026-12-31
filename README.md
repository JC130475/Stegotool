# Stegotool

## About
Stegotool is a steganography tool that embeds data into a PNG file by overwriting the least significant bit (LSB) of pixels in the image. It uses a SHA-256 hash function seeded with a passphrase provided by the user that is passed into numpy's default RNG algorithm to deterministically select the order of pixels. Stegotool has two modes "hide" and "seek" for embedding and extracting data. 

If you input a file other than a PNG, Stegotool will convert it to an RGB PNG file. 

> [!Warning]
> Images with embedded data that undergo lossy compression (such as JPEGs or images uploaded to most social media sites) will likely lose steganographic information. 

## Key Features
- `Hide` mode for embedding messages into images
- `Seek` mode for message extraction
- Passphrase based deterministic pixel-order selection

## Shortcomings and Goals for the Project
- Convert to CLI tool
- Improve efficiency on large images
- Switch to more secure Key Derivation Function (KDF) such as Argon2 for brute force resistance

## Usage

### Prerequisites
- **Python 3.x**
- **NumPy** and **Pillow**

### Installation
1. Clone the repository:
  ```bash
  git clone https://github.com/JC130475/Stegotool.git
  cd Stegotool
   ```
2. Install dependencies:
  ```bash
  pip install -r requirements.txt
  ```

### Running the tool
```bash
python run.py
```

- *hide* mode: You will be prompted to provide the input image path, your message, and a passphrase to embed the data. Non-PNG images are automatically converted to RGB PNGs.
- *seek* mode: You will be prompted to provide an image path and passphrase to extract the hidden message.

> [!NOTE]
> Stegotool currently relies on interactive terminal prompts. Converting it to accept command-line arguments is planned for the future.

## Contributing
Bug reports, feature suggestions, and pull requests are welcome. Feel free to open an [issue](https://github.com/JC130475/Stegotool/issues) if you run into problems or have ideas.

## License
This project is licensed under the MIT License.


