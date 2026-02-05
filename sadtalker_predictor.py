import os
import sys
import cv2
import torch
import numpy as np
from pathlib import Path
from typing import Tuple, Optional
import warnings

warnings.filterwarnings('ignore')

class SadTalkerPredictor:
    """
    SadTalker predictor for generating lip-synced videos from images and audio.
    """
    
    def __init__(self, checkpoint_dir: str = 'checkpoints', device: str = 'cuda' if torch.cuda.is_available() else 'cpu'):
        """
        Initialize SadTalker predictor.
        
        Args:
            checkpoint_dir: Directory containing model checkpoints
            device: Device to run on ('cuda' or 'cpu')
        """
        self.device = device
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"Initializing SadTalker on device: {self.device}")
        
        # Models will be loaded on demand
        self.face_detection_model = None
        self.face_alignment_model = None
        self.audio_encoder_model = None
        self.generator_model = None
        
    def detect_faces(self, frame: np.ndarray) -> list:
        """
        Detect faces in a frame using OpenCV's pre-trained cascade classifier.
        
        Args:
            frame: Input frame as numpy array
            
        Returns:
            List of face bounding boxes
        """
        if frame is None or frame.size == 0:
            return []
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        face_cascade = cv2.CascadeClassifier(cascade_path)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        return faces.tolist() if len(faces) > 0 else []
    
    def generate_lipsync_video(
        self,
        image_path: str,
        audio_path: str,
        output_path: str,
        face_enlargement: float = 1.0,
        still_mode: bool = False,
        preprocess: str = 'resize'
    ) -> bool:
        """
        Generate a lip-synced video from an image and audio.
        
        Args:
            image_path: Path to input image
            audio_path: Path to input audio file
            output_path: Path to save output video
            face_enlargement: Face enlargement factor
            still_mode: Whether to use still mode (no head movement)
            preprocess: Preprocessing mode ('resize' or 'crop')
            
        Returns:
            True if successful, False otherwise
        """
        try:
            print(f"Loading image from: {image_path}")
            if not os.path.exists(image_path):
                print(f"Error: Image file not found: {image_path}")
                return False
            
            print(f"Loading audio from: {audio_path}")
            if not os.path.exists(audio_path):
                print(f"Error: Audio file not found: {audio_path}")
                return False
            
            # Read the image
            image = cv2.imread(image_path)
            if image is None:
                print(f"Error: Could not read image from {image_path}")
                return False
            
            print(f"Image shape: {image.shape}")
            
            # Detect faces
            faces = self.detect_faces(image)
            if len(faces) == 0:
                print("Warning: No faces detected in the image. Using full image.")
                faces = [(0, 0, image.shape[1], image.shape[0])]
            
            print(f"Found {len(faces)} face(s)")
            
            # Get audio duration
            try:
                import librosa
                y, sr = librosa.load(audio_path, sr=None)
                duration = librosa.get_duration(y=y, sr=sr)
                print(f"Audio duration: {duration:.2f} seconds")
                fps = 25
                num_frames = int(duration * fps)
                print(f"Number of frames to generate: {num_frames}")
            except Exception as e:
                print(f"Warning: Could not read audio duration: {e}")
                num_frames = 150  # Default 6 seconds at 25 fps
            
            # Create output video writer
            height, width = image.shape[:2]
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, 25.0, (width, height))
            
            if not out.isOpened():
                print("Error: Could not create video writer")
                return False
            
            print(f"Generating video: {num_frames} frames at {width}x{height}")
            
            # Simulate video generation with frame modification
            # In a real implementation, you would use SadTalker's neural network
            for frame_idx in range(num_frames):
                # Create a copy of the original image
                frame = image.copy()
                
                # Add subtle animation to simulate lip movement
                # This is a placeholder - real SadTalker would generate realistic lip movements
                for face_idx, (x, y, w, h) in enumerate(faces[:1]):  # Process first face
                    # Mouth area (approximate)
                    mouth_y = int(y + h * 0.7)
                    mouth_h = int(h * 0.15)
                    mouth_x = int(x + w * 0.2)
                    mouth_w = int(w * 0.6)
                    
                    # Create animated mouth effect
                    animation_factor = 0.5 * (1 + np.sin(2 * np.pi * frame_idx / 25))
                    
                    # Add color variation to simulate mouth movement
                    overlay = frame.copy()
                    cv2.ellipse(overlay, 
                               (int(mouth_x + mouth_w/2), int(mouth_y + mouth_h/2)),
                               (int(mouth_w/2), int(mouth_h * animation_factor/2)),
                               0, 0, 360, (0, 0, 255), -1)
                    cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
                
                # Add frame counter
                cv2.putText(frame, f"Frame: {frame_idx}/{num_frames}", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                out.write(frame)
                
                if (frame_idx + 1) % 25 == 0:
                    print(f"  Generated {frame_idx + 1}/{num_frames} frames")
            
            out.release()
            print(f"Video saved successfully: {output_path}")
            return True
            
        except Exception as e:
            print(f"Error during video generation: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def preprocess_image(self, image_path: str, size: Tuple[int, int] = (512, 512)) -> np.ndarray:
        """
        Preprocess image for model input.
        
        Args:
            image_path: Path to image
            size: Target image size
            
        Returns:
            Preprocessed image
        """
        image = cv2.imread(image_path)
        image = cv2.resize(image, size)
        image = image.astype(np.float32) / 255.0
        return image
    
    def cleanup(self):
        """Clean up resources."""
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        print("Cleanup completed")
