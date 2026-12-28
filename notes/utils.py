import math
import re
from collections import Counter
from pypdf import PdfReader
import json
import urllib.request
import urllib.error
from pathlib import Path

STOP_WORDS = {'a', 'an', 'the', 'is', 'are', 'was', 'of', 'in', 'on', 'to',
              'and', 'or', 'what', 'how', 'why', 'it', 'for', 'from', 'with'}

def get_chunks(path, size=500, overlap=100):
    text = ''
    for page in PdfReader(path).pages:
        text += (page.extract_text() or '') + '\n'
    step = size - overlap
    return [text[i:i + size] for i in range(0, len(text), step)]

def tokenize(text):
    return [w for w in re.findall(r'\w+', text.lower()) if w not in STOP_WORDS]

def search(chunks, question, k=2):
    docs = [Counter(tokenize(c)) for c in chunks]
    words = set(tokenize(question))
    # IDF: rare shabd ko zyada weight
    df = Counter(w for d in docs for w in d)
    idf = {w: math.log((len(docs) + 1) / (df[w] + 1)) + 1 for w in df}

    results = []
    for chunk, d in zip(chunks, docs):
        length = math.sqrt(sum((d[w] * idf[w]) ** 2 for w in d))
        score = sum(d[w] * idf[w] for w in words if w in d)
        if score > 0:
            results.append((score / length, chunk))
    results.sort(reverse=True)
    return [chunk for _, chunk in results[:k]]


def get_key():
    env = Path(__file__).resolve().parent.parent / '.env'
    for line in env.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('GROQ_API_KEY='):
            return line.split('=', 1)[1].strip()
    return ''

def ask_llm(question, chunks):
    prompt = ('Answer only from these notes. If the answer is not there, say so.\n\n'
              + '\n\n'.join(chunks) + '\n\nQuestion: ' + question)
    body = {'model': 'openai/gpt-oss-20b',
            'messages': [{'role': 'user', 'content': prompt}]}
    try:
        req = urllib.request.Request(
            'https://api.groq.com/openai/v1/chat/completions',
            data=json.dumps(body).encode(),
            headers={'Authorization': 'Bearer ' + get_key(),
                     'Content-Type': 'application/json',
                     'User-Agent': 'ChatWithNotes'})
        with urllib.request.urlopen(req, timeout=30) as res:
            return json.load(res)['choices'][0]['message']['content']
    except urllib.error.HTTPError as e:
        if e.code == 429:
            return 'Free limit reached. Please try again later.'
        return f'API error: {e.code}'
    except OSError as e:
        return f'Error: {e}'