import os
import numpy as np
import cv2
from skimage import io
import collections
import zlib
import imageio
from flask import Flask, request, render_template, send_from_directory

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['COMPRESSED_FOLDER'] = 'compressed'

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

if not os.path.exists(app.config['COMPRESSED_FOLDER']):
    os.makedirs(app.config['COMPRESSED_FOLDER'])

# Huffman coding implementation
class Node:
    def __init__(self, freq, symbol, left=None, right=None):
        self.freq = freq
        self.symbol = symbol
        self.left = left
        self.right = right
        self.huff = ''

def huffman_coding(image):
    data = image.flatten()
    symbol_freq = collections.Counter(data)
    nodes = [Node(freq, symbol) for symbol, freq in symbol_freq.items()]
    
    while len(nodes) > 1:
        nodes = sorted(nodes, key=lambda x: x.freq)
        left = nodes[0]
        right = nodes[1]
        left.huff = '0'
        right.huff = '1'
        new_node = Node(left.freq + right.freq, left.symbol + right.symbol, left, right)
        nodes = nodes[2:]
        nodes.append(new_node)
    
    huff_codes = {}

    def generate_codes(node, val=''):
        new_val = val + node.huff
        if node.left:
            generate_codes(node.left, new_val)
        if node.right:
            generate_codes(node.right, new_val)
        if not node.left and not node.right:
            huff_codes[node.symbol] = new_val

    root = nodes[0]
    generate_codes(root)
    compressed_image = ''.join(huff_codes[pixel] for pixel in data)
    huff_codes = {int(k): v for k, v in huff_codes.items()}  # Convert keys to int for JSON compatibility
    return compressed_image, huff_codes

def huffman_decoding(compressed_image, huff_codes, shape):
    reversed_codes = {v: k for k, v in huff_codes.items()}
    current_code = ''
    decoded_image = []

    for bit in compressed_image:
        current_code += bit
        if current_code in reversed_codes:
            decoded_image.append(reversed_codes[current_code])
            current_code = ''

    decoded_image = np.array(decoded_image, dtype=np.uint8)
    return decoded_image.reshape(shape)

# RLE implementation
def rle_encoding(image):
    data = image.flatten()
    compressed_image = []
    i = 0
    while i < len(data):
        count = 1
        while i + 1 < len(data) and data[i] == data[i + 1]:
            i += 1
            count += 1
        compressed_image.append((int(data[i]), count))
        i += 1
    return compressed_image

def rle_decoding(compressed_image, shape):
    decompressed_image = []
    for pixel, count in compressed_image:
        decompressed_image.extend([pixel] * count)
    decompressed_image = np.array(decompressed_image, dtype=np.uint8)
    return decompressed_image.reshape(shape)

# Transform coding (DCT) implementation
def dct2(block):
    return cv2.dct(np.float32(block))

def idct2(block):
    return cv2.idct(np.float32(block))

def transform_coding(image, block_size=8):
    h, w = image.shape
    dct_image = np.zeros((h, w), np.float32)

    # Perform DCT on non-overlapping blocks
    for i in range(0, h, block_size):
        for j in range(0, w, block_size):
            block = image[i:i+block_size, j:j+block_size]
            if block.shape[0] != block_size or block.shape[1] != block_size:
                continue
            dct_image[i:i+block_size, j:j+block_size] = dct2(block)

    return dct_image

def inverse_transform_coding(dct_image, block_size=8):
    h, w = dct_image.shape
    reconstructed_image = np.zeros((h, w), np.float32)

    # Perform inverse DCT on non-overlapping blocks
    for i in range(0, h, block_size):
        for j in range(0, w, block_size):
            block = dct_image[i:i+block_size, j:j+block_size]
            if block.shape[0] != block_size or block.shape[1] != block_size:
                continue
            reconstructed_image[i:i+block_size, j:j+block_size] = idct2(block)

    return reconstructed_image

def arithmetic_coding(image):
    data = image.flatten().tobytes()
    compressed_image = zlib.compress(data)
    return compressed_image

def arithmetic_decoding(compressed_image, shape):
    decompressed_data = zlib.decompress(compressed_image)
    decompressed_image = np.frombuffer(decompressed_data, dtype=np.uint8)
    return decompressed_image.reshape(shape)

def calculate_compression_percentage(original_size, compressed_size):
    return 100 * (1 - (compressed_size / original_size))

def compress_image(image_path, output_image_path, algorithm):
    image = io.imread(image_path, as_gray=True)
    image = (image * 255).astype(np.uint8)  # Convert to uint8
    original_shape = image.shape

    # Calculate the size of the original image data
    original_image_size = image.nbytes

    if algorithm == 'huffman':
        compressed_image, huff_codes = huffman_coding(image)
        decompressed_image = huffman_decoding(compressed_image, huff_codes, original_shape)
        compressed_size = len(compressed_image) / 8  # Convert bits to bytes
    elif algorithm == 'rle':
        compressed_image = rle_encoding(image)
        decompressed_image = rle_decoding(compressed_image, original_shape)
        compressed_size = sum(len(str(pixel)) + len(str(count)) for pixel, count in compressed_image)
    elif algorithm == 'transform':
        compressed_image = transform_coding(image)
        decompressed_image = inverse_transform_coding(compressed_image)
        compressed_size = compressed_image.nbytes  # Total bytes of the transformed image
    elif algorithm == 'arithmetic':
        compressed_image = arithmetic_coding(image)
        decompressed_image = arithmetic_decoding(compressed_image, original_shape)
        compressed_size = len(compressed_image)  # Total bytes of the compressed data
    else:
        raise ValueError("Unknown compression algorithm: {}".format(algorithm))

    imageio.imwrite(output_image_path, decompressed_image.astype(np.uint8))
    
    # Calculate compressed image size after saving the output image
    compressed_image_size = os.path.getsize(output_image_path)

    return algorithm, output_image_path, original_image_size, compressed_image_size

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            return 'No file part'
        file = request.files['file']
        if file.filename == '':
            return 'No selected file'
        if file:
            filename = file.filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            algorithm = request.form.get('algorithm')
            compressed_image_path = os.path.join(app.config['COMPRESSED_FOLDER'], 'compressed_' + filename)
            compression_technique, compressed_image_path, original_image_size, compressed_size = compress_image(filepath, compressed_image_path, algorithm)
            compression_percentage = calculate_compression_percentage(original_image_size, compressed_size)
            return render_template('result.html', 
                                   original_image=filename, 
                                   compressed_image='compressed_' + filename,
                                   compression_technique=compression_technique,
                                   original_image_size=original_image_size,
                                   compressed_size=compressed_size,
                                   compression_percentage=compression_percentage)
    return render_template('upload.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/compressed/<filename>')
def compressed_file(filename):
    return send_from_directory(app.config['COMPRESSED_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)
