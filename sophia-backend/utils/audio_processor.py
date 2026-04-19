import base64
import io
from pydub import AudioSegment

class AudioProcessor:
    @staticmethod
    def base64_to_wav(audio_base64: str) -> bytes:
        """Convert base64 audio to WAV bytes"""
        audio_bytes = base64.b64decode(audio_base64.split(",")[1])
        audio = AudioSegment.from_file(io.BytesIO(audio_bytes))
        output = io.BytesIO()
        audio.export(output, format="wav")
        return output.getvalue()