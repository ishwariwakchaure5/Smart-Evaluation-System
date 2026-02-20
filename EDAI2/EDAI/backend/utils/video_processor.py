"""
Video processing utilities for chunk merging, frame extraction, etc.
"""
import cv2
import os
import numpy as np
from moviepy.editor import VideoFileClip, concatenate_videoclips
import logging

logger = logging.getLogger(__name__)

class VideoProcessor:
    def __init__(self, upload_folder: str):
        self.upload_folder = upload_folder
        os.makedirs(upload_folder, exist_ok=True)
    
    def merge_video_chunks(self, chunk_paths: list, output_path: str) -> str:
        """
        Merge video chunks into single video file
        Args:
            chunk_paths: List of paths to video chunks (sorted by timestamp)
            output_path: Output video path
        Returns:
            Path to merged video
        """
        try:
            if not chunk_paths:
                raise ValueError("No chunks to merge")
            
            # Load video clips
            clips = []
            for chunk_path in chunk_paths:
                if os.path.exists(chunk_path):
                    clip = VideoFileClip(chunk_path)
                    clips.append(clip)
            
            if not clips:
                raise ValueError("No valid video clips found")
            
            # Concatenate clips
            final_clip = concatenate_videoclips(clips, method="compose")
            final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
            
            # Clean up
            for clip in clips:
                clip.close()
            final_clip.close()
            
            logger.info(f"Successfully merged {len(clips)} chunks to {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Error merging video chunks: {str(e)}")
            raise
    
    def extract_frames(self, video_path: str, sample_rate: int = 2) -> list:
        """
        Extract frames from video at specified sample rate
        Args:
            video_path: Path to video file
            sample_rate: Extract every Nth frame
        Returns:
            List of (frame_number, timestamp, frame_array) tuples
        """
        try:
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            frames = []
            frame_number = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                if frame_number % sample_rate == 0:
                    timestamp = frame_number / fps if fps > 0 else 0
                    frames.append((frame_number, timestamp, frame))
                
                frame_number += 1
            
            cap.release()
            logger.info(f"Extracted {len(frames)} frames from {video_path}")
            return frames
        except Exception as e:
            logger.error(f"Error extracting frames: {str(e)}")
            return []
    
    def extract_audio(self, video_path: str, output_audio_path: str) -> str:
        """
        Extract audio from video file
        Args:
            video_path: Path to video file
            output_audio_path: Output audio path
        Returns:
            Path to extracted audio file
        """
        try:
            video = VideoFileClip(video_path)
            audio = video.audio
            if audio:
                audio.write_audiofile(output_audio_path, verbose=False, logger=None)
                audio.close()
            video.close()
            logger.info(f"Extracted audio to {output_audio_path}")
            return output_audio_path
        except Exception as e:
            logger.error(f"Error extracting audio: {str(e)}")
            raise


