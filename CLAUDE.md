# CLAUDE.md - AI Assistant Guide for Image Processor

## Project Overview

This is a Python-based image processing tool designed to automatically detect, extract, and deskew card images from photographs. The tool uses OpenCV for computer vision tasks.

**Primary Purpose**: Process photographs of cards (playing cards, trading cards, etc.) by:
- Detecting card edges using contour detection
- Applying perspective transformation to correct skew/angle
- Ensuring cards are in portrait orientation
- Saving clean, straightened images

**Current State**: Single-file implementation with basic card detection and processing capabilities.

---

## Repository Structure

```
imageprocessor/
├── image_processor.py    # Main processing script (only source file)
├── cards_in/            # Input folder (not tracked in git)
├── cards_out/           # Output folder (created automatically)
└── CLAUDE.md           # This file
```

**Key Files**:
- `image_processor.py` (3200 bytes, ~97 lines) - Complete card processing pipeline

---

## Codebase Architecture

### Core Functions

#### 1. `order_points(pts)` (Lines 11-19)
**Purpose**: Orders corner points in a consistent manner (top-left, top-right, bottom-right, bottom-left)

**Algorithm**:
- Uses sum of coordinates to find top-left (minimum) and bottom-right (maximum)
- Uses difference of coordinates to find top-right and bottom-left
- Returns ordered 4x2 numpy array

**When to modify**: If corner detection order needs different logic

---

#### 2. `four_point_transform(image, pts)` (Lines 21-41)
**Purpose**: Applies perspective transformation to deskew the card

**Process**:
1. Orders the 4 corner points
2. Calculates target width (max of top/bottom edge lengths)
3. Calculates target height (max of left/right edge lengths)
4. Creates destination rectangle
5. Applies perspective warp using `cv2.getPerspectiveTransform`

**Key Feature**: Preserves aspect ratio while straightening the image

**When to modify**:
- If output dimensions need constraints (e.g., standard card size)
- If different perspective correction is needed

---

#### 3. `process_image(filename)` (Lines 43-89)
**Purpose**: Main processing pipeline for a single image

**Pipeline Steps**:
1. **Load Image**: Read from INPUT_FOLDER
2. **Preprocessing**: Convert to grayscale, apply Gaussian blur
3. **Thresholding**: Binary threshold using Otsu's method
4. **Contour Detection**: Find external contours
5. **Card Detection**: Find largest 4-sided contour
6. **Perspective Transform**: Deskew the card
7. **Orientation Fix**: Rotate to portrait if landscape (Lines 76-83)
8. **Save**: Write to OUTPUT_FOLDER

**Error Handling**:
- Skips if image can't be loaded
- Skips if no contours found
- Fails if no 4-corner polygon detected

**When to modify**:
- Adding batch processing features
- Implementing different detection algorithms
- Adding quality checks or filters

---

#### 4. Main Execution Block (Lines 91-96)
**Purpose**: Iterates through all images in INPUT_FOLDER

**Behavior**:
- Creates OUTPUT_FOLDER if it doesn't exist
- Processes .jpg, .jpeg, .png files
- Case-insensitive file extension matching

---

## Configuration

### Current Settings (Lines 5-9)

```python
INPUT_FOLDER = './cards_in'      # Source images directory
OUTPUT_FOLDER = './cards_out'    # Processed images directory
INVERT_THRESHOLD = False         # Set True for white backgrounds
```

**Configuration Guidelines**:
- `INVERT_THRESHOLD`: Use `True` when cards have white backgrounds on dark surfaces
- Folders are relative to script location
- No validation on folder paths (creates output automatically)

---

## Dependencies

### Required Libraries
- **OpenCV (cv2)**: Image processing and computer vision
- **NumPy**: Array operations and mathematical functions
- **os**: File system operations

### Installation
```bash
pip install opencv-python numpy
```

**Version Considerations**:
- Code uses `cv2.findContours` which has different return signatures in OpenCV 3 vs 4
- Current code assumes OpenCV 4.x (returns 2 values, not 3)

---

## Development Workflow

### Git Branch Strategy
- **Feature branches**: Use `claude/` prefix for AI-generated branches
- **Current branch**: `claude/claude-md-mkp17hv6ljwac9xu-m6jTP`
- **Commit style**: Simple, descriptive messages (e.g., "Create image_processor.py")

### Making Changes

1. **Before modifying code**:
   - Read `image_processor.py` completely
   - Understand the full pipeline before making changes
   - Test assumptions about OpenCV behavior

2. **When adding features**:
   - Keep single-file architecture unless complexity demands modules
   - Maintain existing code style (minimal comments, clear variable names)
   - Preserve the functional programming style (functions, not classes)

3. **Testing changes**:
   - Create test images in `cards_in/` folder
   - Run script and verify output in `cards_out/`
   - Check console output for processing status
   - Verify edge cases (rotated cards, poor lighting, multiple cards)

4. **Committing work**:
   - Stage only the files you modified
   - Use clear commit messages
   - Push to the designated `claude/` branch

---

## Common Tasks for AI Assistants

### 1. Adding New Image Formats
**Files to modify**: `image_processor.py:95`
**Change**: Add extensions to the tuple in `endswith()`
```python
if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff')):
```

### 2. Adjusting Detection Sensitivity
**Files to modify**: `image_processor.py:66`
**Change**: Modify approximation epsilon in `approxPolyDP`
```python
approx = cv2.approxPolyDP(c, 0.02 * peri, True)  # 0.02 is 2% tolerance
```
- Lower value (0.01): More strict, requires more rectangular shape
- Higher value (0.05): More lenient, accepts rougher shapes

### 3. Adding Image Quality Filters
**Location**: After line 73 (after perspective transform)
**Example additions**:
- Brightness/contrast adjustment
- Sharpening
- Noise reduction
- Color correction

### 4. Implementing Batch Output Naming
**Files to modify**: `image_processor.py:85`
**Current**: Uses original filename
**Possible enhancement**: Add prefixes, suffixes, or sequential numbering

### 5. Adding Progress Indicators
**Files to modify**: `image_processor.py:94-96`
**Enhancement**: Add total count and progress percentage

---

## Code Conventions & Patterns

### Style Guidelines
1. **Naming**:
   - Functions: `snake_case` (e.g., `order_points`, `four_point_transform`)
   - Constants: `UPPER_SNAKE_CASE` (e.g., `INPUT_FOLDER`)
   - Variables: `snake_case` (e.g., `card_contour`, `img_path`)

2. **Comments**:
   - Section headers use `# ---` delimiters
   - Inline comments for non-obvious operations
   - Function docstrings: NONE (code is self-documenting)

3. **Imports**:
   - Standard library last (os)
   - Third-party first (cv2, numpy)
   - No aliases except standard ones (np for numpy)

4. **Error Handling**:
   - Early returns for failures (lines 46, 58)
   - Print status messages to console
   - No exceptions raised (fail silently with logging)

### OpenCV-Specific Patterns

1. **Image Loading**: Always check for `None` after `cv2.imread()`
2. **Contour Unpacking**: Use `cnts, _` for OpenCV 4.x compatibility
3. **Color Conversion**: Explicit conversion (BGR to GRAY)
4. **Threshold Methods**: Prefer Otsu's method for automatic threshold selection

---

## Algorithm Details

### Edge Detection Strategy
1. **Gaussian Blur (5x5)**: Reduces noise before thresholding
2. **Otsu's Threshold**: Automatically finds optimal threshold value
3. **Binary Inversion**: Optional for white-background scenarios

### Contour Selection Logic
1. Sort all contours by area (largest first)
2. Iterate through contours
3. Find first contour with exactly 4 corners after approximation
4. Assume this is the card

**Limitations**:
- Fails with multiple cards (takes largest)
- Requires card to be the largest object
- Needs relatively clean background

### Perspective Correction
- Uses `getPerspectiveTransform` with 4 point correspondences
- Destination dimensions based on actual measured edge lengths
- Preserves aspect ratio (important for cards)

### Orientation Correction (Lines 76-83)
- Checks if width > height (landscape mode)
- Rotates 90° counter-clockwise to portrait
- Added to fix specific issue with landscape cards

---

## Testing Strategy

### Manual Testing Checklist
When making changes, test with:
- [ ] Single card, well-lit, straight-on photo
- [ ] Rotated card (various angles)
- [ ] Card with white background vs dark background
- [ ] Poor lighting conditions
- [ ] Multiple cards in frame (should process largest)
- [ ] Non-card objects in frame
- [ ] Already-straight card (should still work)

### Validation Points
1. **Corner Detection**: Verify 4 corners are correctly identified
2. **Orientation**: Ensure portrait mode is enforced
3. **Quality**: Check for image degradation or artifacts
4. **File Handling**: Confirm output files are created with correct names

### Performance Considerations
- Processing time ~0.1-1 second per image (depends on resolution)
- Memory usage scales with input image size
- No parallel processing (processes sequentially)

---

## Known Issues & Limitations

1. **Multiple Cards**: Only processes the largest card in frame
2. **Background Dependency**: Requires card to contrast with background
3. **No Validation**: Doesn't verify output quality
4. **Fixed Parameters**: Hardcoded blur kernel, approximation epsilon
5. **No Resume**: Can't resume interrupted batch processing
6. **Overwrite**: Silently overwrites existing output files

---

## Enhancement Opportunities

If asked to improve the codebase, consider:

1. **Configuration File**: Move constants to JSON/YAML config
2. **Command-Line Args**: Accept input/output folders as arguments
3. **Error Logging**: Write failed files to error log
4. **Quality Metrics**: Calculate and report processing quality
5. **Multi-card Support**: Detect and extract multiple cards per image
6. **Output Formats**: Support different output sizes/formats
7. **GUI**: Simple interface for parameter tuning
8. **Validation**: Check if detected card is reasonable (aspect ratio, size)
9. **Resume Capability**: Skip already-processed files
10. **Parallel Processing**: Use multiprocessing for batch jobs

---

## Security Considerations

### Input Validation
- **Current**: No validation on image files beyond extension check
- **Risk**: Malformed image files could cause crashes
- **Recommendation**: Add try-except around `cv2.imread()` and processing

### Path Traversal
- **Current**: Uses `os.path.join()` correctly
- **Risk**: Low - input folder is fixed
- **Recommendation**: If accepting user paths, validate against traversal

### Resource Limits
- **Current**: No limits on image size or processing time
- **Risk**: Very large images could consume excessive memory
- **Recommendation**: Add image dimension checks for production use

---

## Quick Reference

### File Processing Flow
```
Input Image → Grayscale → Blur → Threshold → Find Contours →
Filter 4-sided → Perspective Transform → Orient to Portrait → Save
```

### Key Line Numbers
- **Configuration**: Lines 5-9
- **Corner Ordering**: Lines 11-19
- **Perspective Transform**: Lines 21-41
- **Main Pipeline**: Lines 43-89
- **Orientation Fix**: Lines 76-83
- **Batch Processing**: Lines 91-96

### Console Output Meanings
- `[OK] Processed {filename}`: Successful processing
- `[SKIP] No card found`: No contours detected
- `[FAIL] Could not find 4 corners`: Contours found but none with 4 sides
- `> Fixed orientation`: Card was rotated from landscape to portrait

---

## Last Updated
**Date**: 2026-01-22
**Branch**: `claude/claude-md-mkp17hv6ljwac9xu-m6jTP`
**Commit**: `15133e9` - Create image_processor.py

---

## Questions to Ask Before Modifying

1. **Purpose**: What specific problem are you solving?
2. **Scope**: Does this require new dependencies?
3. **Testing**: How will you verify the change works?
4. **Compatibility**: Will this break existing functionality?
5. **Configuration**: Should this be a configurable option?
6. **Performance**: Will this impact processing speed?
7. **Edge Cases**: What happens with unusual inputs?

Remember: This is a focused, single-purpose tool. Keep changes simple and aligned with the card processing mission.
