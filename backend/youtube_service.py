"""YouTube API integration for fetching video metadata and transcripts."""

import re
import json
import subprocess
import tempfile
import os
from http.cookiejar import MozillaCookieJar
from typing import List, Optional, Dict, Any
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
from config import settings
from models import VideoMetadata, TranscriptSegment

# Try to import browser_cookie3 for cookie-based auth
try:
    import browser_cookie3
    COOKIES_AVAILABLE = True
except ImportError:
    COOKIES_AVAILABLE = False


class YouTubeService:
    """Service for interacting with YouTube API and transcripts."""
    
    def __init__(self):
        """Initialize YouTube service."""
        self.api_key = settings.youtube_api_key
        self.youtube = None
        if self.api_key:
            self.youtube = build('youtube', 'v3', developerKey=self.api_key)
        
        # Try to get cookies from browser and save to temp file
        self.cookie_file = None
        if COOKIES_AVAILABLE:
            try:
                # Try Chrome first, then Firefox, then other browsers
                cookies = None
                try:
                    cookies = browser_cookie3.chrome(domain_name='youtube.com')
                    print("✓ Using Chrome cookies for YouTube authentication")
                except:
                    try:
                        cookies = browser_cookie3.firefox(domain_name='youtube.com')
                        print("✓ Using Firefox cookies for YouTube authentication")
                    except:
                        try:
                            cookies = browser_cookie3.load(domain_name='youtube.com')
                            print("✓ Using browser cookies for YouTube authentication")
                        except:
                            print("⚠ Could not load browser cookies, using unauthenticated requests")
                
                # Save cookies to a temporary file in Netscape format
                if cookies:
                    self.cookie_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt')
                    cookie_jar = MozillaCookieJar(self.cookie_file.name)
                    
                    # Copy cookies from browser to MozillaCookieJar
                    for cookie in cookies:
                        cookie_jar.set_cookie(cookie)
                    
                    # Save in Netscape format
                    cookie_jar.save(ignore_discard=True, ignore_expires=True)
                    self.cookie_file.close()
                    print(f"✓ Cookies saved to temporary file: {self.cookie_file.name}")
            except Exception as e:
                print(f"⚠ Error setting up cookies: {e}")
                self.cookie_file = None
    
    def extract_video_id(self, url_or_id: str) -> str:
        """
        Extract video ID from YouTube URL or return ID if already provided.
        
        Supports formats:
        - https://www.youtube.com/watch?v=VIDEO_ID
        - https://youtu.be/VIDEO_ID
        - VIDEO_ID (direct)
        """
        # Pattern for YouTube URLs
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]{11})',
            r'^([a-zA-Z0-9_-]{11})$'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url_or_id)
            if match:
                return match.group(1)
        
        raise ValueError(f"Invalid YouTube URL or video ID: {url_or_id}")
    
    def get_video_metadata(self, video_id: str) -> VideoMetadata:
        """
        Fetch video metadata from YouTube API.
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            VideoMetadata object
        """
        if not self.youtube:
            raise ValueError("YouTube API key not configured")
        
        request = self.youtube.videos().list(
            part="snippet,contentDetails,statistics",
            id=video_id
        )
        response = request.execute()
        
        if not response['items']:
            raise ValueError(f"Video not found: {video_id}")
        
        item = response['items'][0]
        snippet = item['snippet']
        statistics = item.get('statistics', {})
        content_details = item['contentDetails']
        
        return VideoMetadata(
            video_id=video_id,
            title=snippet['title'],
            description=snippet['description'],
            channel_title=snippet['channelTitle'],
            published_at=snippet['publishedAt'],
            duration=content_details['duration'],
            view_count=int(statistics.get('viewCount', 0)),
            like_count=int(statistics.get('likeCount', 0)),
            thumbnail_url=snippet['thumbnails']['high']['url']
        )
    
    def get_transcript_ytdlp(self, video_id: str) -> List[TranscriptSegment]:
        """
        Fallback method to fetch transcript using yt-dlp.
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            List of TranscriptSegment objects
        """
        try:
            import tempfile
            import os
            
            # Create a temporary directory for subtitles
            with tempfile.TemporaryDirectory() as tmpdir:
                output_template = os.path.join(tmpdir, 'subtitle')
                
                # Use yt-dlp to download subtitles
                cmd = [
                    'yt-dlp',
                    '--skip-download',
                    '--write-auto-subs',
                    '--write-subs',
                    '--sub-lang', 'en',
                    '--sub-format', 'json3',
                    '--output', output_template,
                    f'https://www.youtube.com/watch?v={video_id}'
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                
                if result.returncode != 0:
                    raise ValueError(f"yt-dlp failed to download subtitles")
                
                # Find the subtitle file
                subtitle_file = None
                for file in os.listdir(tmpdir):
                    if file.endswith('.json3'):
                        subtitle_file = os.path.join(tmpdir, file)
                        break
                
                if not subtitle_file:
                    raise ValueError("No subtitle file found")
                
                # Parse the JSON3 subtitle format
                with open(subtitle_file, 'r', encoding='utf-8') as f:
                    subtitle_data = json.load(f)
                
                # Convert to TranscriptSegment format
                segments = []
                for event in subtitle_data.get('events', []):
                    if 'segs' in event:
                        text = ''.join(seg.get('utf8', '') for seg in event['segs'])
                        if text.strip():
                            segments.append(TranscriptSegment(
                                text=text.strip(),
                                start=event.get('tStartMs', 0) / 1000.0,
                                duration=event.get('dDurationMs', 0) / 1000.0
                            ))
                
                if not segments:
                    raise ValueError("No transcript segments found")
                
                return segments
            
        except subprocess.TimeoutExpired:
            raise ValueError("yt-dlp timed out. Please try again.")
        except Exception as e:
            raise ValueError(f"yt-dlp method failed: {str(e)}")
    
    def get_transcript(self, video_id: str) -> List[TranscriptSegment]:
        """
        Fetch video transcript/captions.
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            List of TranscriptSegment objects
        """
        # Try youtube-transcript-api first
        try:
            transcript_data = YouTubeTranscriptApi.get_transcript(
                video_id,
                languages=['en', 'en-US', 'en-GB'],
                cookies=self.cookie_file.name if self.cookie_file else None
            )
            
            if not transcript_data:
                raise ValueError(f"Transcript is empty for video: {video_id}")
            
            return [
                TranscriptSegment(
                    text=segment['text'],
                    start=segment['start'],
                    duration=segment['duration']
                )
                for segment in transcript_data
            ]
            
        except TranscriptsDisabled:
            raise ValueError(f"Transcripts/captions are disabled for this video. Please try a video with captions enabled (look for the CC icon on YouTube).")
        except NoTranscriptFound:
            raise ValueError(f"No transcript/captions found for this video. Please try a video with captions enabled (look for the CC icon on YouTube).")
        except ValueError as e:
            # Re-raise our custom error messages
            raise e
        except Exception as e:
            import traceback
            error_msg = str(e)
            print(f"youtube-transcript-api failed for {video_id}: {error_msg}")
            
            # If youtube-transcript-api fails with XML error, try yt-dlp as fallback
            if "no element found" in error_msg or "XML" in error_msg or "ParseError" in str(type(e)):
                print(f"Trying yt-dlp as fallback...")
                try:
                    return self.get_transcript_ytdlp(video_id)
                except Exception as ytdlp_error:
                    print(f"yt-dlp also failed: {ytdlp_error}")
                    raise ValueError(f"⚠️ Unable to fetch transcripts. YouTube is blocking requests.\n\n" +
                                   f"Both methods failed:\n" +
                                   f"1. youtube-transcript-api: {error_msg}\n" +
                                   f"2. yt-dlp: {str(ytdlp_error)}\n\n" +
                                   f"Solutions:\n" +
                                   f"• Wait 10-15 minutes and try again\n" +
                                   f"• Use a VPN to change your IP\n" +
                                   f"• Try from a different network")
            
            raise ValueError(f"Unable to fetch transcript: {error_msg}. Please try a different video with captions enabled.")
    
    def format_timestamp(self, seconds: float) -> str:
        """
        Format seconds into HH:MM:SS or MM:SS format.
        
        Args:
            seconds: Time in seconds
            
        Returns:
            Formatted timestamp string
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes}:{secs:02d}"
    
    def get_video_url_with_timestamp(self, video_id: str, timestamp: float) -> str:
        """
        Generate YouTube URL with timestamp.
        
        Args:
            video_id: YouTube video ID
            timestamp: Time in seconds
            
        Returns:
            YouTube URL with timestamp parameter
        """
        return f"https://www.youtube.com/watch?v={video_id}&t={int(timestamp)}s"
