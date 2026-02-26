def chunk_text(text,chunk_size=300,over_lap=50):
    words=text.split()
    chunks=[]
    start=0
    while start<len(words):
        end=start+chunk_size
        chunk=" ".join(words[start:end])
        chunks.append(chunk)
        start+=chunk_size-over_lap
    return chunks



