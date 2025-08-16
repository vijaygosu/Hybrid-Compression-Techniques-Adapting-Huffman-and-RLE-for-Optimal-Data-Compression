
# Hybrid Compression Techniques: Adapting Huffman and RLE for Optimal Data Compression

## 🗜️ Overview

This project implements and compares multiple lossless and lossy image compression techniques using Python. It includes:

- **Huffman Coding** (lossless)
- **Run-Length Encoding (RLE)** (lossless)
- **Transform Coding (DCT-based)** (lossy)
- **Arithmetic Coding** (lossless using `zlib`)

The goal is to understand the trade-offs between these compression algorithms and evaluate compression performance across grayscale images.

---

## 🧠 Algorithms Implemented

### 🔡 Huffman Coding
- Builds a binary tree based on pixel frequency.
- Assigns shorter codes to more frequent pixel values.
- Suitable for natural images with redundancy.

### 🔁 Run-Length Encoding (RLE)
- Compresses sequences of repeated values.
- Best suited for simple or binary images with long runs.

### 🔄 Transform Coding (DCT)
- Applies block-wise Discrete Cosine Transform.
- Retains important frequency components.
- Used in JPEG-like compression (lossy).

### ➗ Arithmetic Coding (zlib)
- Uses built-in `zlib` library for efficient entropy-based compression.
- High compression ratio for noisy data.

---

## 📂 File Structure

```
├── main.py                      # Main compression logic
├── image.png                    # Input grayscale image
├── compressed_output.png        # Output image after decompression
├── README.md                    # Project documentation
```

---

## ⚙️ How to Run

### 🔧 Requirements

Install dependencies:
```bash
pip install numpy opencv-python scikit-image imageio
```

### ▶️ Run the script

Edit and run `main.py`:
```python
image_path = 'image.png'
output_image_path = 'compressed_output.png'
algorithm = 'transform'  # Options: 'huffman', 'rle', 'transform', 'arithmetic'
```

Then execute:
```bash
python main.py
```

---

## 📊 Sample Output

```
Image compressed using transform and saved at: compressed_output.png
Original size: 131072 bytes
Compressed size: 55321 bytes
Compression percentage: 57.80%
```

---

## 🔍 Evaluation Metrics

- **Original size**: Image size in bytes.
- **Compressed size**: Size after saving decompressed output.
- **Compression percentage**: Relative reduction in size.

---

## 🧪 Notes

- The code assumes grayscale images.
- For color image support, modifications are required.
- Huffman and RLE are **lossless**, while Transform coding is **lossy**.

---

## ✍️ Author

- Vijay Gosu
- [Your GitHub](https://github.com/vijaygosu)

---

## 📄 License

This project is licensed for educational and academic use.
