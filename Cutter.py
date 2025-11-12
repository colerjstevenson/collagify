import cv2
import numpy as np
import random
import os

def create_rough_mask(image_path, base_mask_path=None, output_prefix="output", roughness=15, simplify_factor=0.01):
    """
    Creates a rough, polygonal cutout mask around the main subject.
    
    Parameters:
        image_path: Path to the input image.
        base_mask_path: Optional existing mask (white=subject, black=background).
                        If None, a rough mask will be estimated automatically.
        output_prefix: Prefix for output file names.
        roughness: Maximum pixel jitter of polygon vertices.
        simplify_factor: Controls how much the contour is simplified.
    """
    img = cv2.imread(image_path)
    h, w = img.shape[:2]

    # Step 1: Get or create a base subject mask
    if base_mask_path and os.path.exists(base_mask_path):
        mask = cv2.imread(base_mask_path, 0)
    else:
        # Use OpenCV's grabCut for a rough subject mask
        mask = np.zeros((h, w), np.uint8)
        rect = (10, 10, w - 20, h - 20)
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        cv2.grabCut(img, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
        mask = np.where((mask == 2) | (mask == 0), 0, 255).astype('uint8')

    # Step 2: Find contours of the subject
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        print("No subject found.")
        return
    contour = max(contours, key=cv2.contourArea)

    # Step 3: Simplify the contour
    epsilon = simplify_factor * cv2.arcLength(contour, True)
    contour = cv2.approxPolyDP(contour, epsilon, True)

    # Step 4: Add random jitter to simulate scissor cuts
    rough_contour = []
    for pt in contour:
        x, y = pt[0]
        x += random.randint(-roughness, roughness)
        y += random.randint(-roughness, roughness)
        rough_contour.append([[max(0, min(w - 1, x)), max(0, min(h - 1, y))]])
    rough_contour = np.array(rough_contour, dtype=np.int32)

    # Step 5: Draw the rough mask
    rough_mask = np.zeros((h, w), np.uint8)
    cv2.fillPoly(rough_mask, [rough_contour], 255)

    # Combine with image for visualization
    result = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    result[:, :, 3] = rough_mask

    cv2.imwrite(f"{output_prefix}_rough_mask.png", rough_mask)
    cv2.imwrite(f"{output_prefix}_rough_cutout.png", result)

    print(f"Saved {output_prefix}_rough_mask.png and {output_prefix}_rough_cutout.png")



image = 'assets/rat_boarder.webp'
create_rough_mask(image)
