"""
Simple Example: Perspective Correction for Real Estate Photos

This is the simplest way to use the perspective corrector.
Replace the image path with your actual photo.
"""

from perspective_correction import PerspectiveCorrector

def simple_correction():
    """
    Basic perspective correction - just 4 lines of code!
    """
    # Initialize the corrector
    corrector = PerspectiveCorrector()
    
    # Replace with your actual image path
    my_image = "G:/realE/photos/room1_dark.jpg"
    
    # Process and save
    corrector.process(
        image_path=my_image,
        output_path='room1_corrected.jpg',
        method='auto',              # Automatic vertical line detection
        sensitivity=50,             # 1-100, lower = more sensitive
        correct_distortion=True,    # Fix wide-angle lens distortion
        auto_crop=True              # Remove black borders
    )
    
    print("✅ Done! Check room1_corrected.jpg")

def manual_correction():
    """
    Manual correction for precise control
    Use when auto detection doesn't work well
    """
    corrector = PerspectiveCorrector()
    
    my_image = "G:/realE/photos/room2.jpg"
    
    # Define the four corners of the area you want to straighten
    # Order: [top-left, top-right, bottom-right, bottom-left]
    # You can get these coordinates using an image viewer or photo editor
    corners = [
        (150, 100),   # Top-left corner
        (1850, 120),  # Top-right corner
        (1900, 1400), # Bottom-right corner
        (100, 1380)   # Bottom-left corner
    ]
    
    corrector.process(
        image_path=my_image,
        output_path='room2_corrected.jpg',
        method='manual',
        corner_points=corners,
        auto_crop=True
    )
    
    print("✅ Done! Check room2_corrected.jpg")

def visualize_detection():
    """
    See which lines are being detected
    Useful for tuning sensitivity
    """
    corrector = PerspectiveCorrector()
    
    my_image = "G:/realE/photos/room1.jpg"
    
    # Visualize detected lines
    corrector.visualize_lines(
        image_path=my_image,
        output_path='lines_detected.jpg',
        sensitivity=50  # Adjust this to see more/fewer lines
    )
    
    print("✅ Done! Check lines_detected.jpg to see detected lines")

def batch_correct_folder():
    """
    Correct multiple photos at once
    """
    import os
    from pathlib import Path
    
    corrector = PerspectiveCorrector()
    
    # Folder containing your images
    input_folder = "G:/realE/photos/"
    output_folder = "G:/realE/corrected/"
    
    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Process all JPG files
    for filename in os.listdir(input_folder):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            try:
                input_path = os.path.join(input_folder, filename)
                output_path = os.path.join(output_folder, f"corrected_{filename}")
                
                corrector.process(
                    image_path=input_path,
                    output_path=output_path,
                    method='auto',
                    correct_distortion=True
                )
                print(f"✅ Processed: {filename}")
                
            except Exception as e:
                print(f"❌ Error processing {filename}: {e}")

def adjust_sensitivity():
    """
    If auto-correction isn't working well, try adjusting sensitivity
    """
    corrector = PerspectiveCorrector()
    
    my_image = "G:/realE/photos/room1.jpg"
    
    # Try different sensitivity values
    sensitivities = [30, 50, 70]  # Lower = detect more lines
    
    for sens in sensitivities:
        output_name = f'corrected_sensitivity_{sens}.jpg'
        
        corrector.process(
            image_path=my_image,
            output_path=output_name,
            method='auto',
            sensitivity=sens,
            correct_distortion=True
        )
        print(f"✅ Created: {output_name}")
    
    print("\nCompare the results to find the best sensitivity!")

def fix_lens_distortion_only():
    """
    Just fix wide-angle lens distortion without perspective correction
    """
    corrector = PerspectiveCorrector()
    
    my_image = "G:/realE/photos/wide_angle.jpg"
    
    # Load image
    image = corrector.load_image(my_image)
    
    # Only correct distortion
    result = corrector.correct_lens_distortion(
        image,
        k1=-0.2  # Negative for barrel distortion (wide-angle)
                 # Positive for pinhushion distortion (telephoto)
    )
    
    # Save
    import cv2
    cv2.imwrite('distortion_fixed.jpg', result)
    print("✅ Done! Check distortion_fixed.jpg")


if __name__ == "__main__":
    # Run the simple example
    # Uncomment the function you want to use:
    
    simple_correction()           # For single photo (recommended to start)
    # manual_correction()           # For precise control
    # visualize_detection()         # See detected lines (debugging)
    # batch_correct_folder()        # For multiple photos
    # adjust_sensitivity()          # Try different sensitivity values
    # fix_lens_distortion_only()    # Just lens distortion correction
    
    print("\n💡 Instructions:")
    print("1. Uncomment one of the functions above")
    print("2. Update the image paths to match your files")
    print("3. Run this script: python example_perspective.py")
    print("\n📝 Tips:")
    print("- Start with simple_correction() for most cases")
    print("- Use visualize_detection() if results aren't good")
    print("- Adjust sensitivity (lower = more sensitive)")
    print("- Use manual_correction() for extreme cases")
