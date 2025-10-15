import pytesseract
import cv2
import numpy as np
from PIL import Image
import re

class PlateOCR:
    @staticmethod
    def preprocess_image(image_path):
        """Preprocess image for better OCR results"""
        try:
            # Read image
            image = cv2.imread(image_path)
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply noise reduction
            denoised = cv2.medianBlur(gray, 3)
            
            # Apply thresholding
            _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            return thresh
        except Exception as e:
            print(f"Image preprocessing error: {e}")
            return None

    @staticmethod
    def extract_plate_number(image_path):
        """Extract plate number from image using OCR"""
        try:
            # Preprocess image
            processed_image = PlateOCR.preprocess_image(image_path)
            
            if processed_image is None:
                return None, "Image processing failed"
            
            # OCR configuration for license plates
            custom_config = r'--oem 3 --psm 8 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
            
            # Perform OCR
            plate_text = pytesseract.image_to_string(processed_image, config=custom_config)
            
            # Clean and validate plate number
            cleaned_text = PlateOCR.clean_plate_text(plate_text)
            
            if cleaned_text:
                return cleaned_text, "Success"
            else:
                return None, "No valid plate number detected"
                
        except Exception as e:
            return None, f"OCR processing error: {str(e)}"

    @staticmethod
    def clean_plate_text(text):
        """Clean and validate plate number text"""
        if not text:
            return None
            
        # Remove special characters and extra spaces
        cleaned = re.sub(r'[^A-Z0-9]', '', text.upper())
        
        # Basic validation for plate number format
        if len(cleaned) >= 4 and len(cleaned) <= 10:
            return cleaned
        else:
            # Try alternative cleaning
            alternative = ''.join(re.findall(r'[A-Z0-9]', text.upper()))
            if len(alternative) >= 4 and len(alternative) <= 10:
                return alternative
                
        return None