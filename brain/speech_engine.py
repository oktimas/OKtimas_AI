"""OKTIMAS Speech Engine — integrated ASR/TTS system.

Combines multiple speech recognition and synthesis engines.
"""

import os
import sys
import json
import logging
import tempfile
import subprocess
from pathlib import Path
from typing import Optional, Dict, List, Any

_logger = logging.getLogger(__name__)

# ---------- Internal safe logging ----------
def _sf_log(file, line, msg):
    try:
        with open("speech_engine_debug.log", "a", encoding="utf-8") as f:
            f.write(f"{file}:{line}: {msg}\n")
    except Exception:
        pass

# ---------- Config ----------
_WHISPER_MODELS = ["tiny", "base", "small", "medium", "large-v3"]
_DEFAULT_WHISPER_MODEL = "base"
_VAD_AGGRESSIVENESS = 3  # 0-3

# Data directory
_DATA_DIR = Path(os.getenv("OKTIMAS_DATA_DIR", Path.home() / ".oktimas" / "data"))
_DATA_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# Speech Recognition (ASR)
# ============================================================

class SpeechRecognizer:
    """Multi-engine speech recognition with automatic fallback."""
    
    def __init__(self, preferred_engine: str = "faster-whisper"):
        self.preferred_engine = preferred_engine
        self._whisper_model = None
        self._faster_whisper_model = None
        
    def _load_whisper(self, model_size: str = _DEFAULT_WHISPER_MODEL):
        """Load OpenAI Whisper model."""
        try:
            import whisper
            if self._whisper_model is None or getattr(self._whisper_model, '_model_size', None) != model_size:
                _logger.info(f"Loading Whisper model: {model_size}")
                self._whisper_model = whisper.load_model(model_size)
                self._whisper_model._model_size = model_size
            return self._whisper_model
        except ImportError:
            _logger.warning("openai-whisper not installed")
            return None
        except Exception as e:
            _logger.error(f"Failed to load Whisper: {e}")
            return None
    
    def _load_faster_whisper(self, model_size: str = _DEFAULT_WHISPER_MODEL):
        """Load faster-whisper model."""
        try:
            from faster_whisper import WhisperModel
            if self._faster_whisper_model is None or getattr(self._faster_whisper_model, '_model_size', None) != model_size:
                _logger.info(f"Loading faster-whisper model: {model_size}")
                self._faster_whisper_model = WhisperModel(model_size, device="cpu", compute_type="int8")
                self._faster_whisper_model._model_size = model_size
            return self._faster_whisper_model
        except ImportError:
            _logger.warning("faster-whisper not installed")
            return None
        except Exception as e:
            _logger.error(f"Failed to load faster-whisper: {e}")
            return None
    
    def transcribe(self, audio_path: str, language: Optional[str] = None, 
                   model: str = _DEFAULT_WHISPER_MODEL, engine: Optional[str] = None) -> Dict[str, Any]:
        """Transcribe audio file to text."""
        engine = engine or self.preferred_engine
        audio_path = str(audio_path)
        
        if not os.path.exists(audio_path):
            return {"text": "", "segments": [], "language": "", "error": "File not found"}
        
        # Try faster-whisper first (preferred)
        if engine in ("faster-whisper", "auto"):
            result = self._transcribe_faster_whisper(audio_path, language, model)
            if result.get("text"):
                return result
        
        # Fallback to openai-whisper
        if engine in ("whisper", "auto"):
            result = self._transcribe_whisper(audio_path, language, model)
            if result.get("text"):
                return result
        
        return {"text": "", "segments": [], "language": "", "error": "All engines failed"}
    
    def _transcribe_faster_whisper(self, audio_path: str, language: Optional[str], model: str) -> Dict[str, Any]:
        """Transcribe using faster-whisper."""
        fw = self._load_faster_whisper(model)
        if not fw:
            return {"text": "", "segments": [], "language": "", "error": "faster-whisper unavailable"}
        
        try:
            segments, info = fw.transcribe(audio_path, language=language, vad_filter=True)
            segments_list = []
            full_text = []
            for seg in segments:
                segments_list.append({
                    "start": seg.start,
                    "end": seg.end,
                    "text": seg.text.strip()
                })
                full_text.append(seg.text.strip())
            
            return {
                "text": " ".join(full_text),
                "segments": segments_list,
                "language": info.language,
                "language_probability": info.language_probability,
                "engine": "faster-whisper"
            }
        except Exception as e:
            _logger.error(f"faster-whisper transcription failed: {e}")
            return {"text": "", "segments": [], "language": "", "error": str(e)}
    
    def _transcribe_whisper(self, audio_path: str, language: Optional[str], model: str) -> Dict[str, Any]:
        """Transcribe using openai-whisper."""
        w = self._load_whisper(model)
        if not w:
            return {"text": "", "segments": [], "language": "", "error": "whisper unavailable"}
        
        try:
            result = w.transcribe(audio_path, language=language, fp16=False)
            segments_list = []
            for seg in result.get("segments", []):
                segments_list.append({
                    "start": seg["start"],
                    "end": seg["end"],
                    "text": seg["text"].strip()
                })
            
            return {
                "text": result.get("text", "").strip(),
                "segments": segments_list,
                "language": result.get("language", ""),
                "engine": "whisper"
            }
        except Exception as e:
            _logger.error(f"Whisper transcription failed: {e}")
            return {"text": "", "segments": [], "language": "", "error": str(e)}

# ============================================================
# Text-to-Speech (TTS)
# ============================================================

class SpeechSynthesizer:
    """Multi-engine text-to-speech synthesis."""
    
    def __init__(self):
        self._edge_tts_voices = None
        
    def _get_edge_tts_voices(self) -> List[Dict[str, str]]:
        """Get available Edge TTS voices."""
        if self._edge_tts_voices is not None:
            return self._edge_tts_voices
        try:
            import edge_tts
            # This would be async, so we'll do it synchronously for now
            # In production, use async properly
            self._edge_tts_voices = []  # Placeholder
        except ImportError:
            pass
        return self._edge_tts_voices or []
    
    def synthesize(self, text: str, output_path: str, voice: str = "en-US-AriaNeural",
                   engine: str = "edge-tts", **kwargs) -> Dict[str, Any]:
        """Synthesize text to speech."""
        if engine == "edge-tts":
            return self._synthesize_edge_tts(text, output_path, voice, **kwargs)
        elif engine == "gtts":
            return self._synthesize_gtts(text, output_path, **kwargs)
        elif engine == "pyttsx3":
            return self._synthesize_pyttsx3(text, output_path, **kwargs)
        
        return {"success": False, "error": f"Unknown engine: {engine}"}
    
    def _synthesize_edge_tts(self, text: str, output_path: str, voice: str, **kwargs) -> Dict[str, Any]:
        """Synthesize using Edge TTS."""
        try:
            import edge_tts
            import asyncio
            
            async def _synthesize():
                communicate = edge_tts.Communicate(text, voice)
                await communicate.save(output_path)
            
            asyncio.run(_synthesize())
            return {"success": True, "output": output_path, "engine": "edge-tts"}
        except ImportError:
            return {"success": False, "error": "edge-tts not installed"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _synthesize_gtts(self, text: str, output_path: str, **kwargs) -> Dict[str, Any]:
        """Synthesize using gTTS."""
        try:
            from gtts import gTTS
            lang = kwargs.get("lang", "en")
            tts = gTTS(text=text, lang=lang)
            tts.save(output_path)
            return {"success": True, "output": output_path, "engine": "gtts"}
        except ImportError:
            return {"success": False, "error": "gtts not installed"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _synthesize_pyttsx3(self, text: str, output_path: str, **kwargs) -> Dict[str, Any]:
        """Synthesize using pyttsx3."""
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.save_to_file(text, output_path)
            engine.runAndWait()
            return {"success": True, "output": output_path, "engine": "pyttsx3"}
        except ImportError:
            return {"success": False, "error": "pyttsx3 not installed"}
        except Exception as e:
            return {"success": False, "error": str(e)}

# ============================================================
# Speaker Diarization
# ============================================================

class SpeakerDiarizer:
    """Speaker diarization using pyannote.audio or simple VAD-based approach."""
    
    def __init__(self):
        self._pipeline = None
    
    def _load_pipeline(self):
        """Load pyannote.audio pipeline."""
        if self._pipeline is not None:
            return self._pipeline
        try:
            from pyannote.audio import Pipeline
            # This requires a HuggingFace token for the pretrained model
            # For now, return None to use fallback
            _logger.warning("pyannote.audio requires HF token for pretrained models")
            return None
        except ImportError:
            _logger.warning("pyannote.audio not installed")
            return None
        except Exception as e:
            _logger.error(f"Failed to load pyannote pipeline: {e}")
            return None
    
    def diarize(self, audio_path: str, num_speakers: Optional[int] = None) -> List[Dict[str, Any]]:
        """Diarize audio file into speaker segments."""
        pipeline = self._load_pipeline()
        if pipeline:
            try:
                # This requires proper setup with HF token
                pass
            except Exception as e:
                _logger.error(f"pyannote diarization failed: {e}")
        
        # Fallback: simple VAD-based segmentation
        return self._simple_vad_diarize(audio_path)
    
    def _simple_vad_diarize(self, audio_path: str) -> List[Dict[str, Any]]:
        """Simple VAD-based diarization (single speaker assumption)."""
        try:
            import webrtcvad
            import wave
            
            vad = webrtcvad.Vad(_VAD_AGGRESSIVENESS)
            
            with wave.open(audio_path, 'rb') as wf:
                sample_rate = wf.getframerate()
                n_channels = wf.getnchannels()
                sample_width = wf.getsampwidth()
                n_frames = wf.getnframes()
                
                # Read all frames
                frames = wf.readframes(n_frames)
                
                # Convert to mono if stereo
                if n_channels > 1:
                    import audioop
                    frames = audioop.tomono(frames, sample_width, 1.0, 1.0)
                
                # VAD requires 16kHz, 16-bit, mono
                if sample_rate != 16000 or sample_width != 2:
                    # Would need resampling here
                    pass
                
                frame_duration = 30  # ms
                frame_size = int(sample_rate * frame_duration / 1000) * sample_width
                
                segments = []
                current_segment = None
                
                for i in range(0, len(frames), frame_size):
                    frame = frames[i:i+frame_size]
                    if len(frame) < frame_size:
                        break
                    
                    is_speech = vad.is_speech(frame, sample_rate)
                    timestamp = i / (sample_rate * sample_width)
                    
                    if is_speech:
                        if current_segment is None:
                            current_segment = {"start": timestamp, "end": timestamp, "speaker": "SPEAKER_00"}
                        current_segment["end"] = timestamp + frame_duration / 1000
                    else:
                        if current_segment is not None:
                            segments.append(current_segment)
                            current_segment = None
                
                if current_segment is not None:
                    segments.append(current_segment)
                
                return segments
        except ImportError:
            _logger.warning("webrtcvad not installed")
        except Exception as e:
            _logger.error(f"VAD diarization failed: {e}")
        
        # Ultimate fallback: single segment
        return [{"start": 0.0, "end": 0.0, "speaker": "SPEAKER_00", "note": "fallback"}]

# ============================================================
# Unified Speech Engine
# ============================================================

class SpeechEngine:
    """Unified speech engine combining ASR, TTS, and diarization."""
    
    def __init__(self):
        self.recognizer = SpeechRecognizer()
        self.synthesizer = SpeechSynthesizer()
        self.diarizer = SpeakerDiarizer()
    
    def stt(self, audio_path: str, language: Optional[str] = None, 
            model: str = _DEFAULT_WHISPER_MODEL, engine: str = "auto") -> Dict[str, Any]:
        """Speech-to-text transcription."""
        return self.recognizer.transcribe(audio_path, language, model, engine)
    
    def tts(self, text: str, output_path: str, voice: str = "en-US-AriaNeural",
            engine: str = "edge-tts", **kwargs) -> Dict[str, Any]:
        """Text-to-speech synthesis."""
        return self.synthesizer.synthesize(text, output_path, voice, engine, **kwargs)
    
    def diarize(self, audio_path: str, num_speakers: Optional[int] = None) -> List[Dict[str, Any]]:
        """Speaker diarization."""
        return self.diarizer.diarize(audio_path, num_speakers)
    
    def transcribe_and_diarize(self, audio_path: str, language: Optional[str] = None,
                                model: str = _DEFAULT_WHISPER_MODEL) -> Dict[str, Any]:
        """Combined transcription and diarization."""
        # Get transcription
        transcription = self.stt(audio_path, language, model)
        
        # Get diarization
        diarization = self.diarize(audio_path)
        
        # Combine: assign speaker labels to transcription segments
        if transcription.get("segments") and diarization:
            for seg in transcription["segments"]:
                seg_start = seg.get("start", 0)
                seg_end = seg.get("end", 0)
                seg_mid = (seg_start + seg_end) / 2
                
                # Find overlapping diarization segment
                for dia in diarization:
                    if dia["start"] <= seg_mid <= dia["end"]:
                        seg["speaker"] = dia["speaker"]
                        break
        
        return {
            "transcription": transcription,
            "diarization": diarization,
            "combined_segments": transcription.get("segments", [])
        }
    
    @staticmethod
    def _ms_to_srt_time(ms: int) -> str:
        """Convert milliseconds to SRT time format HH:MM:SS,mmm."""
        h = ms // 3_600_000
        ms %= 3_600_000
        m = ms // 60_000
        ms %= 60_000
        s = ms // 1_000
        ms %= 1_000
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    
    def to_srt(self, segments: List[Dict[str, Any]], output_path: str) -> bool:
        """Export segments to SRT subtitle format."""
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                for i, seg in enumerate(segments, 1):
                    start_ms = int(seg.get("start", 0) * 1000)
                    end_ms = int(seg.get("end", 0) * 1000)
                    text = seg.get("text", "").strip()
                    speaker = seg.get("speaker", "")
                    
                    if speaker:
                        text = f"[{speaker}] {text}"
                    
                    f.write(f"{i}\n")
                    f.write(f"{self._ms_to_srt_time(start_ms)} --> {self._ms_to_srt_time(end_ms)}\n")
                    f.write(f"{text}\n\n")
            return True
        except Exception as e:
            _logger.error(f"SRT export failed: {e}")
            return False

# ============================================================
# Module-level functions for backward compatibility
# ============================================================

_engine = SpeechEngine()

def stt(audio_path: str, language: Optional[str] = None, 
        model: str = _DEFAULT_WHISPER_MODEL, engine: str = "auto") -> Dict[str, Any]:
    """Module-level STT function."""
    return _engine.stt(audio_path, language, model, engine)

def tts(text: str, output_path: str, voice: str = "en-US-AriaNeural",
        engine: str = "edge-tts", **kwargs) -> Dict[str, Any]:
    """Module-level TTS function."""
    return _engine.tts(text, output_path, voice, engine, **kwargs)

def diarize(audio_path: str, num_speakers: Optional[int] = None) -> List[Dict[str, Any]]:
    """Module-level diarization function."""
    return _engine.diarize(audio_path, num_speakers)

# ============================================================
# Main
# ============================================================

if __name__ == "__main__":
    # Quick test
    engine = SpeechEngine()
    print("SpeechEngine initialized successfully")
    print(f"Data dir: {_DATA_DIR}")

try:
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception as _e:
    _sf_log(__file__, 0, _e)