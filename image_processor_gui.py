#!/usr/bin/env python3
"""
Image Processor GUI - Simple batch image processing interface
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import cv2
import numpy as np
from pathlib import Path


class ImageProcessorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Batch Image Processor")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # Processing state
        self.is_processing = False
        self.processing_thread = None

        # Default settings
        self.input_folder = tk.StringVar(value="./cards_in")
        self.output_folder = tk.StringVar(value="./cards_out")
        self.invert_threshold = tk.BooleanVar(value=False)

        self.setup_ui()

    def setup_ui(self):
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)

        # === FOLDER SELECTION SECTION ===
        folder_frame = ttk.LabelFrame(main_frame, text="Folders", padding="10")
        folder_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        folder_frame.columnconfigure(1, weight=1)

        # Input folder
        ttk.Label(folder_frame, text="Input Folder:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(folder_frame, textvariable=self.input_folder).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(folder_frame, text="Browse...", command=self.browse_input).grid(row=0, column=2, pady=5)

        # Output folder
        ttk.Label(folder_frame, text="Output Folder:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(folder_frame, textvariable=self.output_folder).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(folder_frame, text="Browse...", command=self.browse_output).grid(row=1, column=2, pady=5)

        # === SETTINGS SECTION ===
        settings_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        settings_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Checkbutton(
            settings_frame,
            text="Invert Threshold (check if images have white background)",
            variable=self.invert_threshold
        ).grid(row=0, column=0, sticky=tk.W)

        # === CONTROLS SECTION ===
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        control_frame.columnconfigure(0, weight=1)

        # Buttons frame
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=0, column=0, sticky=tk.W)

        self.start_button = ttk.Button(button_frame, text="Start Processing", command=self.start_processing)
        self.start_button.grid(row=0, column=0, padx=(0, 5))

        self.stop_button = ttk.Button(button_frame, text="Stop", command=self.stop_processing, state=tk.DISABLED)
        self.stop_button.grid(row=0, column=1)

        # Progress bar
        self.progress = ttk.Progressbar(control_frame, mode='determinate')
        self.progress.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 0))

        self.progress_label = ttk.Label(control_frame, text="Ready")
        self.progress_label.grid(row=2, column=0, sticky=tk.W, pady=(5, 0))

        # === LOG SECTION ===
        log_frame = ttk.LabelFrame(main_frame, text="Processing Log", padding="10")
        log_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, wrap=tk.WORD, state=tk.DISABLED)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Clear log button
        ttk.Button(log_frame, text="Clear Log", command=self.clear_log).grid(row=1, column=0, sticky=tk.E, pady=(5, 0))

    def browse_input(self):
        folder = filedialog.askdirectory(title="Select Input Folder", initialdir=self.input_folder.get())
        if folder:
            self.input_folder.set(folder)

    def browse_output(self):
        folder = filedialog.askdirectory(title="Select Output Folder", initialdir=self.output_folder.get())
        if folder:
            self.output_folder.set(folder)

    def log(self, message):
        """Thread-safe logging to the text widget"""
        def append():
            self.log_text.config(state=tk.NORMAL)
            self.log_text.insert(tk.END, message + "\n")
            self.log_text.see(tk.END)
            self.log_text.config(state=tk.DISABLED)
        self.root.after(0, append)

    def clear_log(self):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)

    def update_progress(self, current, total):
        """Thread-safe progress update"""
        def update():
            self.progress['value'] = (current / total * 100) if total > 0 else 0
            self.progress_label['text'] = f"Processing {current}/{total}"
        self.root.after(0, update)

    def start_processing(self):
        # Validate inputs
        input_folder = self.input_folder.get()
        output_folder = self.output_folder.get()

        if not os.path.exists(input_folder):
            messagebox.showerror("Error", f"Input folder does not exist:\n{input_folder}")
            return

        # Create output folder if it doesn't exist
        os.makedirs(output_folder, exist_ok=True)

        # Get list of image files
        image_files = [
            f for f in os.listdir(input_folder)
            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff'))
        ]

        if not image_files:
            messagebox.showwarning("No Images", "No image files found in the input folder.")
            return

        self.log(f"Found {len(image_files)} images to process")
        self.log(f"Input: {input_folder}")
        self.log(f"Output: {output_folder}")
        self.log("=" * 50)

        # Disable start button, enable stop button
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.is_processing = True

        # Start processing in a separate thread
        self.processing_thread = threading.Thread(
            target=self.process_images,
            args=(image_files, input_folder, output_folder),
            daemon=True
        )
        self.processing_thread.start()

    def stop_processing(self):
        self.is_processing = False
        self.log("Stopping processing...")

    def process_images(self, image_files, input_folder, output_folder):
        """Process images in a background thread"""
        total = len(image_files)
        processed = 0
        success = 0
        failed = 0

        for i, filename in enumerate(image_files):
            if not self.is_processing:
                self.log("Processing stopped by user")
                break

            self.update_progress(i + 1, total)

            try:
                result = self.process_single_image(filename, input_folder, output_folder)
                processed += 1
                if result:
                    success += 1
                else:
                    failed += 1
            except Exception as e:
                self.log(f"[ERROR] {filename}: {str(e)}")
                failed += 1
                processed += 1

        # Processing complete
        self.log("=" * 50)
        self.log(f"Processing complete!")
        self.log(f"Total: {processed} | Success: {success} | Failed: {failed}")

        # Re-enable buttons
        def finish():
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.progress_label['text'] = "Complete"
            self.is_processing = False
        self.root.after(0, finish)

    def process_single_image(self, filename, input_folder, output_folder):
        """Process a single image - returns True on success, False on failure"""
        img_path = os.path.join(input_folder, filename)
        image = cv2.imread(img_path)

        if image is None:
            self.log(f"[SKIP] Could not read {filename}")
            return False

        # 1. Edge Detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)

        thresh_type = cv2.THRESH_BINARY_INV if self.invert_threshold.get() else cv2.THRESH_BINARY
        _, thresh = cv2.threshold(blur, 0, 255, thresh_type + cv2.THRESH_OTSU)

        # 2. Find Contours
        cnts, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not cnts:
            self.log(f"[SKIP] No card found in {filename}")
            return False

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
            warped = self.four_point_transform(image, card_contour.reshape(4, 2))

            # Force Portrait Orientation
            (h, w) = warped.shape[:2]
            if w > h:
                warped = cv2.rotate(warped, cv2.ROTATE_90_COUNTERCLOCKWISE)

            out_path = os.path.join(output_folder, filename)
            cv2.imwrite(out_path, warped)
            self.log(f"[OK] {filename}")
            return True
        else:
            self.log(f"[FAIL] Could not find 4 corners for {filename}")
            return False

    @staticmethod
    def order_points(pts):
        rect = np.zeros((4, 2), dtype="float32")
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]
        rect[2] = pts[np.argmax(s)]
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]
        rect[3] = pts[np.argmax(diff)]
        return rect

    @staticmethod
    def four_point_transform(image, pts):
        rect = ImageProcessorGUI.order_points(pts)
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


def main():
    root = tk.Tk()
    app = ImageProcessorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
