# AI Video Assistant: How It Works

This guide explains what happens after you enter a video URL, how the audio
becomes a transcript, how the analysis is produced, and how the chat answers
questions about the transcript.

## At a glance

```text
Video URL or local media file
        |
        v
process_input
        |
        +-- URL: download audio with yt-dlp
        |
        +-- File: convert media to WAV with pydub/FFmpeg
        |
        v
Split WAV into 10-minute chunks
        |
        v
Transcribe chunks (Whisper for English, Sarvam for Hinglish)
        |
        +--> Generate a title with Groq
        +--> Summarize the transcript with Groq
        +--> Extract action items, decisions, and questions with Groq
        |
        v
Build a local Chroma vector store from the transcript
        |
        v
Show results and enable transcript question-and-answer chat
```

The Streamlit interface is the normal user flow. `main.py` provides a separate
command-line flow that reuses most of the same functions.

## Using the Streamlit app

1. Start the app with `streamlit run app.py`.
2. In the sidebar, enter a video URL or a path to a local media file.
3. Choose `english` or `hinglish`.
4. Select **Analyse**.
5. When analysis finishes, review the title, summary, transcript, action items,
   decisions, and open questions. Use the chat area to ask questions about the
   transcript.

The app clears the previous result and chat when a new analysis starts. It
updates the sidebar pipeline status as each stage runs. Pipeline exceptions are
shown in the app as an error.

## What runs, in order

### 1. The app reads the input

In `app.py`, the sidebar text input collects the source and the language
selection defaults to `english`. When **Analyse** is clicked, the app checks
that the source is not blank, resets the previous session result, and calls:

```text
process_input(source)
```

`load_dotenv()` runs before the app imports the project modules so environment
variables are available when modules read them.

### 2. The source becomes WAV audio

`utils/audio_processor.py` contains the input/audio functions:

- `process_input(source)` checks whether the string starts with `http://` or
  `https://`.
- For a URL, it calls `download_youtube_audio(url)`. That function uses
  `yt-dlp` to download the best available audio and asks FFmpeg to output WAV
  into the `downloades` folder.
- Otherwise, it treats the source as a local file path and calls
  `convert_to_wav(input_path)`. This uses pydub/FFmpeg and converts audio to
  mono, 16 kHz WAV.
- Both paths then call `chunk_audio(wav_path)`. This splits the WAV into
  10-minute chunks and returns their file paths.

The URL check does not verify that a URL is from YouTube. All HTTP(S) URLs are
sent to `yt-dlp`, which may or may not support the particular site or video.
FFmpeg must be installed for media conversion and audio extraction.

### 3. Audio chunks become a transcript

`app.py` passes the chunk paths and selected language to
`core/transcriber.py`:

```text
transcribe_all(chunks, language)
```

`transcribe_all` processes the chunks one at a time and joins their text:

- **English:** `transcribe_chunk` calls `transcribe_chunk_whisper`, which loads
  the configured Whisper model the first time and reuses it afterward. The
  default model is `small`; `WHISPER_MODEL` can override it. Whisper runs
  locally.
- **Hinglish:** `transcribe_chunk` calls `transcribe_chunk_sarvam`. Each
  10-minute chunk is divided into smaller pieces (25 seconds by default) and
  uploaded to Sarvam's speech-to-text-translate API. The returned pieces are
  joined into transcript text. Temporary Sarvam piece files are removed after
  each request.

`SARVAM_API_KEY` is required for Hinglish transcription. The transcriber reads
this setting when it is imported, which is why both entry points load `.env`
before importing it.

### 4. A title is generated

`core/summarize.py` provides `generate_title(transcript)`. It sends up to the
first 2,000 transcript characters to the configured Groq chat model and asks
for a professional title of at most eight words.

### 5. The transcript is summarized

`summarize(transcript)` in `core/summarize.py` uses a two-stage process:

1. `split_transcript` divides the transcript into pieces of up to 3,000
   characters, with 200 characters of overlap.
2. The Groq model creates a short summary for each piece.
3. The partial summaries are combined and sent to Groq again to create the
   final bullet-point summary.

### 6. Meeting details are extracted

`core/extractor.py` makes three separate Groq model calls using the transcript:

- `extract_action_items` asks for tasks, owners, and mentioned deadlines.
- `extract_key_decisions` asks for decisions made in the meeting.
- `extract_questions` asks for unresolved questions or follow-up topics.

These are separate calls, so each output is generated independently.

### 7. A searchable transcript is prepared for chat

`build_rag_chain(transcript)` in `core/rag_engine.py` prepares question-and-answer
chat:

1. It calls `build_vector_store(transcript)` in `core/vector_store.py`.
2. The transcript is split into 500-character sections with 50 characters of
   overlap.
3. The sections are embedded locally on the CPU using
   `all-MiniLM-L6-v2` and saved in a Chroma collection under `vector_db`.
4. A retriever is configured to find the four most similar sections for each
   question.
5. The retrieved sections are joined into context and passed with the question
   to a Groq chat model. The prompt tells the model to answer only from the
   transcript context and to say when the answer is not found.

### 8. Results and chat are displayed

After all pipeline stages finish, `app.py` stores the title, transcript,
summary, extracted lists, and RAG chain in Streamlit session state. It reruns
the app to render the results.

When you ask a chat question, `app.py` calls `ask_question(rag_chain, question)`.
That function invokes the chain with the question text. The chain retrieves
relevant transcript sections, constructs the context, and returns the model's
answer. The question and answer are added to the current Streamlit session's
chat history.

## Command-line flow

Run `python main.py` to use the command-line entry point. It asks for a URL or
local file path and a language, then calls `run_pipeline(source, language)`.
That function uses the same audio, transcription, title, summary, extraction,
and RAG functions as the Streamlit app. It then prints the results and starts
an interactive question-and-answer loop.

`test.py` is a separate manual example script with a source and language
defined in the file; it is not the Streamlit app's entry point.

## Configuration and services

Put required credentials in a local `.env` file and do not commit that file:

| Setting | Used for | Notes |
| --- | --- | --- |
| `GROQ_API_KEY` | Title, summary, extraction, and chat | Required for the LLM calls. |
| `SARVAM_API_KEY` | Hinglish transcription | Not needed for the English/Whisper path. |
| `WHISPER_MODEL` | Local English transcription | Optional; defaults to `small`. |
| `SARVAM_STT_MODEL` | Sarvam transcription | Optional; defaults to `saaras:v2.5`. |
| `SARVAM_PIECE_SECONDS` | Sarvam audio piece length | Optional; defaults to 25 seconds. |

YouTube audio retrieval requires network access. Hinglish transcription sends
audio pieces to Sarvam. The title, summaries, extracted items, and chat
questions/context are sent to Groq. English transcription and the embedding
model run locally.

## Where to look in the code

| File | Responsibility |
| --- | --- |
| `app.py` | Streamlit screen, user input, pipeline orchestration, results, and chat. |
| `main.py` | Command-line orchestration using the same processing functions. |
| `utils/audio_processor.py` | URL/local-file handling, audio conversion, and chunking. |
| `core/transcriber.py` | Whisper/Sarvam transcription and transcript assembly. |
| `core/summarize.py` | Transcript splitting, title generation, and summarization. |
| `core/extractor.py` | Action-item, decision, and open-question extraction. |
| `core/vector_store.py` | Transcript chunking, embeddings, Chroma storage, and retrieval. |
| `core/rag_engine.py` | RAG chain construction, context formatting, and chat questions. |

## Current implementation notes

- The active app path builds a new RAG chain with `build_rag_chain` after each
  analysis. `load_rag_chain` exists but is not called by either main entry
  point.
- `main.py` currently stores the extracted open questions under the result key
  `questions`, while its output section reads `open_questions`. The CLI result
  display may therefore raise a `KeyError`; the Streamlit app uses its own
  result keys and does not use this CLI dictionary.
- Intermediate audio chunks and the Chroma database are written locally. The
  Chroma directory is relative to the process's current working directory.
