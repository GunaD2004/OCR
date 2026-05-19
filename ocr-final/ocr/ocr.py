from PIL import Image
import pytesseract
import cv2

# Path to Tesseract executable (required for Windows users)
# Uncomment and set the correct path if needed
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Load the image
image_path = "testocr.png"  # Replace with your image file
image = cv2.imread(image_path)

# Preprocess the image (optional but improves accuracy)
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)  # Convert to grayscale
gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]  # Apply threshold
gray = cv2.medianBlur(gray, 3)  # Reduce noise

# Save the preprocessed image (optional for debugging)
preprocessed_image_path = "preprocessed_image.jpg"
cv2.imwrite(preprocessed_image_path, gray)

# Extract text from the image
text = pytesseract.image_to_string(gray)

print("Extracted Text:")
print(text)
