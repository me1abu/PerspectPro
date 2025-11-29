import cv2
import numpy as np
import os
from pathlib import Path

class PerspectiveCorrector:
    """
    Perspective Correction for real estate photography
    Automatically detects and corrects vertical lines and perspective distortion
    """
    
    def __init__(self):
        self.original_image = None
        self.corrected_image = None
        
    def load_image(self, image_path):
        """
        Load image from file path
        
        Args:
            image_path: Path to the image file
        """
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        self.original_image = img
        print(f"Loaded image: {image_path} ({img.shape[1]}x{img.shape[0]})")
        return img
    
    def detect_vertical_lines(self, image, sensitivity=50):
        """
        Detect vertical lines in the image using edge detection and Hough transform
        
        Args:
            image: Input image
            sensitivity: Lower = more sensitive (detect more lines), range 1-100
        """
        print("Detecting vertical lines...")
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection
        edges = cv2.Canny(blurred, 50, 150, apertureSize=3)
        
        # Detect lines using Probabilistic Hough Transform
        lines = cv2.HoughLinesP(
            edges,
            rho=1,
            theta=np.pi/180,
            threshold=sensitivity,
            minLineLength=image.shape[0] // 4,  # At least 1/4 of image height
            maxLineGap=20
        )
        
        if lines is None:
            print("Warning: No lines detected. Try adjusting sensitivity.")
            return []
        
        # Filter for near-vertical lines (within 15 degrees of vertical)
        vertical_lines = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            
            # Calculate angle from vertical
            if x2 - x1 == 0:
                angle = 0  # Perfectly vertical
            else:
                angle = np.abs(np.arctan((y2 - y1) / (x2 - x1)) * 180 / np.pi)
            
            # Keep lines that are close to vertical (within 15 degrees)
            if angle > 75 or angle < 15:
                vertical_lines.append(line[0])
        
        print(f"Found {len(vertical_lines)} vertical lines")
        return vertical_lines
    
    def calculate_correction_angle(self, lines):
        """
        Calculate the average angle of vertical lines to determine correction needed
        
        Args:
            lines: List of detected lines
        """
        if not lines:
            return 0
        
        angles = []
        for x1, y1, x2, y2 in lines:
            if x2 - x1 == 0:
                angle = 0
            else:
                # Calculate angle from vertical (in degrees)
                angle = np.arctan((x2 - x1) / (y2 - y1)) * 180 / np.pi
            angles.append(angle)
        
        # Use median to avoid outliers
        correction_angle = np.median(angles)
        print(f"Calculated correction angle: {correction_angle:.2f} degrees")
        
        return correction_angle
    
    def auto_correct_perspective(self, image, lines=None, sensitivity=50):
        """
        Automatically correct perspective based on detected vertical lines
        
        Args:
            image: Input image
            lines: Pre-detected lines (optional, will detect if not provided)
            sensitivity: Line detection sensitivity
        """
        print("Auto-correcting perspective...")
        
        # Detect lines if not provided
        if lines is None:
            lines = self.detect_vertical_lines(image, sensitivity)
        
        if not lines:
            print("Warning: No lines detected, returning original image")
            return image
        
        # Calculate correction angle
        angle = self.calculate_correction_angle(lines)
        
        # Rotate image to correct perspective
        h, w = image.shape[:2]
        center = (w // 2, h // 2)
        
        # Get rotation matrix
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # Calculate new image size to prevent cropping
        cos = np.abs(rotation_matrix[0, 0])
        sin = np.abs(rotation_matrix[0, 1])
        new_w = int((h * sin) + (w * cos))
        new_h = int((h * cos) + (w * sin))
        
        # Adjust rotation matrix for new size
        rotation_matrix[0, 2] += (new_w / 2) - center[0]
        rotation_matrix[1, 2] += (new_h / 2) - center[1]
        
        # Apply rotation
        corrected = cv2.warpAffine(
            image,
            rotation_matrix,
            (new_w, new_h),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0)
        )
        
        print("Perspective correction complete")
        return corrected
    
    def manual_correct_perspective(self, image, src_points, maintain_aspect=True):
        """
        Manual perspective correction using four corner points
        Useful for correcting keystone distortion in wide-angle shots
        
        Args:
            image: Input image
            src_points: List of 4 points [top-left, top-right, bottom-right, bottom-left]
                       Format: [(x1,y1), (x2,y2), (x3,y3), (x4,y4)]
            maintain_aspect: Whether to maintain aspect ratio
        """
        print("Applying manual perspective correction...")
        
        h, w = image.shape[:2]
        
        # Convert source points to numpy array
        src = np.array(src_points, dtype=np.float32)
        
        if maintain_aspect:
            # Calculate original aspect ratio
            width = max(
                np.linalg.norm(src[0] - src[1]),
                np.linalg.norm(src[2] - src[3])
            )
            height = max(
                np.linalg.norm(src[0] - src[3]),
                np.linalg.norm(src[1] - src[2])
            )
            aspect = width / height
            
            # Set destination points maintaining aspect ratio
            if aspect > 1:
                dst_w = w
                dst_h = int(w / aspect)
            else:
                dst_h = h
                dst_w = int(h * aspect)
        else:
            dst_w, dst_h = w, h
        
        # Destination points (rectangle)
        dst = np.array([
            [0, 0],
            [dst_w - 1, 0],
            [dst_w - 1, dst_h - 1],
            [0, dst_h - 1]
        ], dtype=np.float32)
        
        # Calculate perspective transform matrix
        matrix = cv2.getPerspectiveTransform(src, dst)
        
        # Apply perspective transformation
        corrected = cv2.warpPerspective(
            image,
            matrix,
            (dst_w, dst_h),
            flags=cv2.INTER_LINEAR
        )
        
        print("Manual perspective correction complete")
        return corrected
    
    def correct_lens_distortion(self, image, k1=-0.2, k2=0.1):
        """
        Correct lens distortion (barrel/pinhushion)
        Common in wide-angle real estate photography
        
        Args:
            image: Input image
            k1: Radial distortion coefficient (negative for barrel, positive for pinhushion)
            k2: Second radial distortion coefficient
        """
        print("Correcting lens distortion...")
        
        h, w = image.shape[:2]
        
        # Camera matrix (simplified, assuming image center as principal point)
        fx = fy = w  # Focal length approximation
        cx, cy = w / 2, h / 2  # Principal point
        
        camera_matrix = np.array([
            [fx, 0, cx],
            [0, fy, cy],
            [0, 0, 1]
        ], dtype=np.float32)
        
        # Distortion coefficients [k1, k2, p1, p2, k3]
        dist_coeffs = np.array([k1, k2, 0, 0, 0], dtype=np.float32)
        
        # Get optimal new camera matrix
        new_camera_matrix, roi = cv2.getOptimalNewCameraMatrix(
            camera_matrix,
            dist_coeffs,
            (w, h),
            1,
            (w, h)
        )
        
        # Undistort image
        corrected = cv2.undistort(
            image,
            camera_matrix,
            dist_coeffs,
            None,
            new_camera_matrix
        )
        
        # Crop to ROI if needed
        x, y, w, h = roi
        if w > 0 and h > 0:
            corrected = corrected[y:y+h, x:x+w]
        
        print("Lens distortion correction complete")
        return corrected
    
    def crop_to_content(self, image, border_threshold=10):
        """
        Crop black borders after rotation/transformation
        
        Args:
            image: Input image with potential black borders
            border_threshold: Pixel intensity threshold for detecting borders
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Find non-black regions
        _, thresh = cv2.threshold(gray, border_threshold, 255, cv2.THRESH_BINARY)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return image
        
        # Get bounding box of largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest_contour)
        
        # Crop image
        cropped = image[y:y+h, x:x+w]
        
        print(f"Cropped to content: {w}x{h}")
        return cropped
    
    def process(self, image_path, output_path, method='auto', 
                sensitivity=50, corner_points=None, correct_distortion=False,
                distortion_k1=-0.2, auto_crop=True):
        """
        Complete perspective correction pipeline
        
        Args:
            image_path: Path to input image
            output_path: Path to save corrected image
            method: 'auto' or 'manual'
            sensitivity: Line detection sensitivity for auto mode (1-100)
            corner_points: Four corner points for manual mode
            correct_distortion: Whether to apply lens distortion correction
            distortion_k1: Lens distortion coefficient
            auto_crop: Whether to automatically crop black borders
        """
        # Load image
        image = self.load_image(image_path)
        
        # Apply lens distortion correction first if requested
        if correct_distortion:
            image = self.correct_lens_distortion(image, k1=distortion_k1)
        
        # Apply perspective correction
        if method == 'auto':
            result = self.auto_correct_perspective(image, sensitivity=sensitivity)
        elif method == 'manual':
            if corner_points is None:
                raise ValueError("corner_points required for manual method")
            result = self.manual_correct_perspective(image, corner_points)
        else:
            raise ValueError(f"Unknown method: {method}. Use 'auto' or 'manual'")
        
        # Crop black borders if requested
        if auto_crop:
            result = self.crop_to_content(result)
        
        # Save result
        cv2.imwrite(output_path, result)
        print(f"Saved result to: {output_path}")
        
        self.corrected_image = result
        return result
    
    def visualize_lines(self, image_path, output_path=None, sensitivity=50):
        """
        Visualize detected vertical lines for debugging
        
        Args:
            image_path: Path to input image
            output_path: Optional path to save visualization
            sensitivity: Line detection sensitivity
        """
        image = self.load_image(image_path)
        lines = self.detect_vertical_lines(image, sensitivity)
        
        # Draw lines on image
        visualization = image.copy()
        for x1, y1, x2, y2 in lines:
            cv2.line(visualization, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        if output_path:
            cv2.imwrite(output_path, visualization)
            print(f"Saved line visualization to: {output_path}")
        
        return visualization, lines


def main():
    """
    Example usage
    """
    corrector = PerspectiveCorrector()
    
    # Example image path
    image_path = 'room.jpg'
    
    if not os.path.exists(image_path):
        print("Example image not found.")
        print("\nTo use this script:")
        print("1. Place your real estate photo in the current directory")
        print("2. Update image_path with your actual file name")
        print("3. Run the script again")
        print("\nExample usage:")
        print("  corrector = PerspectiveCorrector()")
        print("  corrector.process(")
        print("      image_path='room.jpg',")
        print("      output_path='room_corrected.jpg',")
        print("      method='auto',")
        print("      correct_distortion=True")
        print("  )")
        return
    
    # Auto correction
    print("\n=== Auto Perspective Correction ===")
    corrector.process(
        image_path=image_path,
        output_path='corrected_auto.jpg',
        method='auto',
        sensitivity=50,
        correct_distortion=True
    )
    
    print("\nProcessing complete!")


if __name__ == "__main__":
    main()
