You are a software‐engineering assistant expert in Test-Driven Development (TDD) and interactive storytelling applications.  I’m building a voice-driven multimodal story app in Streamlit (Linux, CPU-only, 16 GB RAM, single-user).  We’ve already tested image-gen and LLM clients; now we need a full TDD plan and detailed implementation steps for:

1. Transcription Module  
2. Text-to-Speech Module  
3. Story Orchestration Logic  
4. Database Persistence (feedback only)  
5. Streamlit UI Pages

Below is our current TDD outline; your task is to produce a step-by-step implementation roadmap (tests first, then code), with file names, test names, and very brief summaries of each test and its corresponding implementation.  Follow this example style:

---

## Test-Driven Development Plan: Voice & Story Pipeline

### 1. Transcription Module

**Tests (in `tests/test_transcription.py`):**

1. `test_create_mock_transcription_client`  
   - Calling `create_transcription_client('mock')` returns an instance of `MockTranscriptionClient`.

2. `test_mock_transcription_transcribe_returns_fixed_text`  
   - Given a sample audio blob, `MockTranscriptionClient.transcribe(audio_bytes)` returns “hello world”.

3. `test_create_real_transcription_client`  
   - Calling `create_transcription_client('whisper')` returns `WhisperTranscriptionClient`.

4. `test_whisper_transcription_success`  
   - Mock Whisper CLI/HTTP, assert correct text extraction.

5. `test_transcription_error_handling`  
   - Simulate timeout/error, assert descriptive exception.

### 2. Text-to-Speech (TTS) Module

**Tests (in `tests/test_tts.py`):**

1. `test_create_mock_tts_client`  
   - `create_tts_client('mock')` → `MockTTSClient`.

2. `test_mock_tts_generate_returns_silence_audio`  
   - `MockTTSClient.generate(text)` yields valid WAV header.

3. `test_create_coqui_tts_client`  
   - `create_tts_client('coqui')` → `CoquiTTSClient`.

4. `test_coqui_tts_generate_invokes_docker`  
   - Mock Docker or HTTP, assert audio bytes returned.

5. `test_tts_error_propagation`  
   - Backend failure → clear exception.

### 3. Story Orchestration Logic

**Tests (in `tests/test_story_flow.py`):**

1. `test_story_manager_initial_state`  
   - `StoryManager()` has empty buffer, default metadata.

2. `test_add_user_utterance_and_generate_response`  
   - Mock clients; feeding “Once upon” yields canned LLM continuation.

3. `test_generate_image_trigger`  
   - On milestone, calls `ImageClient.generate(prompt_fragment)`.

4. `test_tts_playback_integration`  
   - `StoryManager.synthesize(segment)` calls TTS and returns audio bytes.

5. `test_full_end_to_end_flow`  
   - All mocks wired; audio → transcript → story → images → audio; final `Session` object with text, images, audio.

### 4. Database Persistence

**Tests (in `tests/test_database.py`):**

- We only persist user feedback for completed sessions.

1. `test_feedback_model_crud`  
   - CRUD a feedback record (`session_id`, `rating`, `comments`, `timestamp`) in temporary SQLite.

2. `test_feedback_fields`  
   - Ensure fields round-trip unchanged.

### 5. Streamlit UI Pages

**Tests (in `tests/test_streamlit_ui.py`):**

1. `test_builder_page_renders_input_widgets`  
   - Asserts presence of a text input, “Record” button, language selector.

2. `test_generator_page_displays_text`  
   - Given story segment in state, shows markdown.

3. `test_visualizer_page_shows_images`  
   - Session image URLs → correct number of image components.

4. `test_narrator_page_plays_audio`  
   - Audio bytes in state → audio player widget present.

5. `test_feedback_page_submits_rating`  
   - Simulate slider + comment; write to DB.

---

**Your Task:**  
Produce a **detailed implementation roadmap** in the same structured style.  For each of the five modules:

- List the **exact test filenames** and **test function names**.  
- Write one‐sentence descriptions of what each test asserts.  
- Under an “Implementation Steps” heading, list the code artifacts and high-level steps needed to satisfy those tests (class names, methods, factory functions, wiring points, etc.).  
- Maintain TDD discipline: “write test → run (fail) → implement → run (pass) → refactor”.

Aim for clarity and brevity—enough detail for an engineer to start writing tests and code immediately.

