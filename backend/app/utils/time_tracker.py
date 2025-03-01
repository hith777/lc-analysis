"""Time Tracker Utility - Tracks time spent on problems"""
from datetime import datetime, timedelta
from typing import Optional, Dict
import time


class TimeTracker:
    """Utility class for tracking time spent on problems"""
    
    def __init__(self):
        self._start_times: Dict[int, float] = {}  # problem_id -> start timestamp
    
    def start(self, problem_id: int) -> None:
        """
        Start tracking time for a problem
        
        Args:
            problem_id: ID of the problem being worked on
        """
        self._start_times[problem_id] = time.time()
    
    def stop(self, problem_id: int) -> Optional[float]:
        """
        Stop tracking time for a problem and return elapsed time
        
        Args:
            problem_id: ID of the problem
            
        Returns:
            Elapsed time in seconds, or None if not started
        """
        if problem_id not in self._start_times:
            return None
        
        start_time = self._start_times.pop(problem_id)
        elapsed = time.time() - start_time
        return round(elapsed, 2)
    
    def get_elapsed(self, problem_id: int) -> Optional[float]:
        """
        Get elapsed time without stopping the timer
        
        Args:
            problem_id: ID of the problem
            
        Returns:
            Elapsed time in seconds, or None if not started
        """
        if problem_id not in self._start_times:
            return None
        
        start_time = self._start_times[problem_id]
        elapsed = time.time() - start_time
        return round(elapsed, 2)
    
    def is_tracking(self, problem_id: int) -> bool:
        """
        Check if time is being tracked for a problem
        
        Args:
            problem_id: ID of the problem
            
        Returns:
            True if tracking, False otherwise
        """
        return problem_id in self._start_times
    
    def reset(self, problem_id: int) -> None:
        """
        Reset/stop tracking for a problem without returning time
        
        Args:
            problem_id: ID of the problem
        """
        self._start_times.pop(problem_id, None)
    
    def reset_all(self) -> None:
        """Reset all active timers"""
        self._start_times.clear()
    
    def get_all_active(self) -> Dict[int, float]:
        """
        Get all currently tracked problems with their elapsed times
        
        Returns:
            Dictionary mapping problem_id to elapsed seconds
        """
        active = {}
        current_time = time.time()
        for problem_id, start_time in self._start_times.items():
            active[problem_id] = round(current_time - start_time, 2)
        return active


class SessionTimeTracker:
    """Time tracker that persists across sessions (for frontend use)"""
    
    @staticmethod
    def format_time(seconds: float) -> str:
        """
        Format seconds into human-readable string
        
        Args:
            seconds: Time in seconds
            
        Returns:
            Formatted string (e.g., "1h 23m 45s" or "45s")
        """
        if seconds < 60:
            return f"{int(seconds)}s"
        
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        parts = []
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        if secs > 0:
            parts.append(f"{secs}s")
        
        return " ".join(parts) if parts else "0s"
    
    @staticmethod
    def parse_time(time_string: str) -> Optional[float]:
        """
        Parse human-readable time string to seconds
        
        Args:
            time_string: Formatted time (e.g., "1h 23m 45s")
            
        Returns:
            Time in seconds, or None if invalid
        """
        try:
            total_seconds = 0
            parts = time_string.split()
            
            for part in parts:
                if part.endswith('h'):
                    total_seconds += int(part[:-1]) * 3600
                elif part.endswith('m'):
                    total_seconds += int(part[:-1]) * 60
                elif part.endswith('s'):
                    total_seconds += int(part[:-1])
            
            return total_seconds
        except (ValueError, AttributeError):
            return None

