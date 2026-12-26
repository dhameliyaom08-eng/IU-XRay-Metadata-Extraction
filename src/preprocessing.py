
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps


class ChestXrayPreprocessor:

    def __init__(
        self,
        image_size=(256, 256),
        brightness=1.0,
        contrast=1.0,
        gamma=1.0,
        padding_value=0.0
    ):
        self.image_size = image_size
        self.brightness = brightness
        self.contrast = contrast
        self.gamma = gamma
        self.padding_value = padding_value

        # Basic configuration checks
        if len(image_size) != 2 or min(image_size) <= 0:
            raise ValueError("image_size must contain two positive dimensions.")

        if brightness < 0 or contrast < 0 or gamma <= 0:
            raise ValueError("Invalid brightness, contrast, or gamma value.")

        if not 0 <= padding_value <= 1:
            raise ValueError("padding_value must be between 0 and 1.")

    def load_image(self, image_path):
        """Load an image, correct its orientation, and convert it to grayscale."""

        image_path = Path(image_path)

        if not image_path.is_file():
            raise FileNotFoundError(f"Image not found: {image_path}")

        try:
            with Image.open(image_path) as image:
                image = ImageOps.exif_transpose(image)
                image = image.convert("L")
                return image.copy()

        except (OSError, ValueError) as error:
            raise RuntimeError(
                f"Could not load image: {image_path}"
            ) from error

    def apply_intensity_transforms(self, image):
        """Apply brightness, contrast, and gamma using float32 values."""

        # Convert grayscale pixels from 0-255 to 0-1
        pixels = np.asarray(image, dtype=np.float32) / 255.0

        # Brightness: multiply pixel intensity
        pixels = pixels * self.brightness

        # Contrast: adjust values around the image mean
        mean_value = np.mean(pixels)
        pixels = (pixels - mean_value) * self.contrast + mean_value

        # Keep pixel values within the valid range
        pixels = np.clip(pixels, 0.0, 1.0)

        # Gamma transformation
        pixels = np.power(pixels, self.gamma)

        # Keep the result as a floating-point image
        return Image.fromarray(pixels.astype(np.float32), mode="F")

    def resize_and_pad(self, image):
        """Resize without distortion and pad to the target dimensions."""

        target_width, target_height = self.image_size
        original_width, original_height = image.size

        # Find the scale factor that fits the image inside the target
        scale = min(
            target_width / original_width,
            target_height / original_height
        )

        new_width = max(1, round(original_width * scale))
        new_height = max(1, round(original_height * scale))

        # Resize while preserving the original aspect ratio
        image = image.resize(
            (new_width, new_height),
            Image.Resampling.LANCZOS
        )

        # Create a target-sized canvas
        canvas = Image.new(
            "F",
            (target_width, target_height),
            color=self.padding_value
        )

        # Calculate the position to center the resized image
        left = (target_width - new_width) // 2
        top = (target_height - new_height) // 2

        # Place the resized image in the center
        canvas.paste(image, (left, top))

        return canvas

    
    def preprocess(self, image_path):
        """Run the complete preprocessing pipeline."""
    
        # Step 1: Load the image
        image = self.load_image(image_path)
    
        # Step 2: Apply intensity transformations
        image = self.apply_intensity_transforms(image)
    
        # Step 3: Resize and add padding
        image = self.resize_and_pad(image)
    
        # Step 4: Convert image into a float32 NumPy array
        image_array = np.asarray(image, dtype=np.float32).copy()
    
        # Step 5: Correct possible LANCZOS interpolation overshoot
        image_array = np.clip(image_array, 0.0, 1.0)
    
        # Step 6: Validate output dimensions
        expected_shape = (
            self.image_size[1],
            self.image_size[0]
        )
    
        if image_array.shape != expected_shape:
            raise ValueError("Unexpected output image dimensions.")
    
        # Step 7: Validate numerical values
        if not np.isfinite(image_array).all():
            raise ValueError("Output contains invalid numerical values.")
    
        # Step 8: Validate pixel range
        if image_array.min() < 0.0 or image_array.max() > 1.0:
            raise ValueError("Output values are outside the 0-1 range.")
    
        return image_array


    def get_config(self):
        """Return the settings used by this preprocessor."""

        return {
            "image_size": list(self.image_size),
            "color_mode": "grayscale",
            "input_range": [0, 255],
            "output_range": [0.0, 1.0],
            "output_dtype": "float32",
            "brightness": self.brightness,
            "contrast": self.contrast,
            "gamma": self.gamma,
            "padding_value": self.padding_value,
            "resize_method": "LANCZOS",
            "aspect_ratio_preserved": True,
            "padding_method": "center",
            "exif_orientation_corrected": True
        }
