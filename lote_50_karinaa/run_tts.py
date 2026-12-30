"""Use the established Antonio Neural pipeline without changing VD3 outputs."""
from pathlib import Path
import asyncio
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / 'vd3_build'))
import tts_batch  # type: ignore[import-not-found]

tts_batch.HERE = root
sys.argv = [sys.argv[0], str(root / 'tts_final_01_10.json'), '--jobs', '4',
            '--target-voice-sec', '68.5', '--rate=-8%'] + sys.argv[1:]
asyncio.run(tts_batch.main())
