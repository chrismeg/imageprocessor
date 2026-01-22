# Batch Image Processor

A simple GUI application for batch processing and deskewing card images.

## Features

- **Automatic Card Detection**: Detects card edges and corners in images
- **Perspective Correction**: Automatically deskews and straightens cards
- **Portrait Orientation**: Forces all output images to portrait orientation
- **Batch Processing**: Process multiple images at once
- **Easy-to-Use GUI**: Simple interface for selecting folders and configuring settings
- **Real-time Progress**: See processing status and logs in real-time

## Installation

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### GUI Mode (Recommended)

Run the graphical interface:

```bash
python image_processor_gui.py
```

**Steps:**
1. Click "Browse..." next to Input Folder and select the folder containing your images
2. Click "Browse..." next to Output Folder and select where you want processed images saved
3. (Optional) Check "Invert Threshold" if your images have a white background
4. Click "Start Processing" to begin batch processing
5. Monitor progress in the log window

### Command-Line Mode

For automated/scripted processing, you can still use the original script:

```bash
python image_processor.py
```

Edit the config variables at the top of `image_processor.py` to change settings:
- `INPUT_FOLDER`: Path to input images
- `OUTPUT_FOLDER`: Path to save processed images
- `INVERT_THRESHOLD`: Set to `True` for white backgrounds

## Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- BMP (.bmp)
- GIF (.gif)
- TIFF (.tiff)

## How It Works

1. **Edge Detection**: Converts image to grayscale and applies thresholding
2. **Contour Finding**: Identifies the largest 4-sided shape (the card)
3. **Perspective Transform**: Deskews the card using the detected corners
4. **Orientation Fix**: Rotates landscape images to portrait
5. **Save**: Outputs the processed image to the output folder

## Troubleshooting

- **No card found**: Make sure the card is clearly visible with good contrast against the background
- **Wrong corners detected**: Try enabling/disabling the "Invert Threshold" option
- **Images not loading**: Ensure your input folder path is correct and contains valid image files

## Tips for Best Results

- Use images with good lighting and contrast
- Ensure the entire card is visible in the frame
- Avoid heavy shadows or glare on the card surface
- For white/light backgrounds, enable "Invert Threshold"
