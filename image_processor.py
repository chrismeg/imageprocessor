import cv2
import numpy as np
import os

# --- CONFIG ---
INPUT_FOLDER = './cards_in'
OUTPUT_FOLDER = './cards_out'
INVERT_THRESHOLD = False # Set True if you have a white background
# ----------------

def order_points(pts):
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def four_point_transform(image, pts):
    rect = order_points(pts)
    (tl, tr, br, bl) = rect

    widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
    widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
    maxWidth = max(int(widthA), int(widthB))

    heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
    heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
    maxHeight = max(int(heightA), int(heightB))

    dst = np.array([
        [0, 0],
        [maxWidth - 1, 0],
        [maxWidth - 1, maxHeight - 1],
        [0, maxHeight - 1]], dtype="float32")

    M = cv2.getPerspectiveTransform(rect, dst)
    warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))
    return warped

def process_image(filename):
    img_path = os.path.join(INPUT_FOLDER, filename)
    image = cv2.imread(img_path)
    if image is None: return

    # 1. Edge Detection
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    thresh_type = cv2.THRESH_BINARY_INV if INVERT_THRESHOLD else cv2.THRESH_BINARY
    _, thresh = cv2.threshold(blur, 0, 255, thresh_type + cv2.THRESH_OTSU)

    # 2. Find Contours
    cnts, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        print(f"[SKIP] No card found in {filename}")
        return

    # Sort by area, grab the largest one
    cnts = sorted(cnts, key=cv2.contourArea, reverse=True)
    card_contour = None
    
    for c in cnts:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4:
            card_contour = approx
            break

    if card_contour is not None:
        # 3. Apply Perspective Transform (Deskew)
        warped = four_point_transform(image, card_contour.reshape(4, 2))
        
        # --- NEW SECTION: FORCE PORTRAIT ---
        (h, w) = warped.shape[:2]
        
        # If the image is wider than it is tall (Landscape), rotate it!
        if w > h:
            # You mentioned it was rotating clockwise, so we rotate Counter-Clockwise to fix it
            warped = cv2.rotate(warped, cv2.ROTATE_90_COUNTERCLOCKWISE)
            print(f"  > Fixed orientation for {filename}")
        # -----------------------------------

        out_path = os.path.join(OUTPUT_FOLDER, filename)
        cv2.imwrite(out_path, warped)
        print(f"[OK] Processed {filename}")
    else:
        print(f"[FAIL] Could not find 4 corners for {filename}")

# --- MAIN ---
if not os.path.exists(OUTPUT_FOLDER): os.makedirs(OUTPUT_FOLDER)

for f in os.listdir(INPUT_FOLDER):
    if f.lower().endswith(('.jpg', '.jpeg', '.png')):
        process_image(f)
