"""The script for ElevenLabs, as the user wants it: no blank after . , ? ! or a quote (every character costs credits), no line breaks. "Mr. Cobb" -> "Mr Cobb" (Mr.Cobb would be read strangely).
usage: python3 tools/voice_script.py <script.txt> <out.txt>      The story keeps its own script.txt with normal spaces (captions, word matching)."""
import re
import sys
t = ' '.join(open(sys.argv[1]).read().split()); n = len(t)
t = re.sub(r'\b(Mr|Mrs|Ms|Dr)\. ', r'\1 ', t)
t = re.sub(r'([.,!?;:"\u201d]) +', r'\1', t)
open(sys.argv[2], 'w').write(t); print(n, '->', len(t), 'characters'); print(t)
