# Changelog

All notable changes to TubeAssistant are documented here.

---

## [1.2.0] — 2026-12-17

### Added
- `tube-assistant media` (also in the start menu and in the setup wizard): voice, original audio
  and thumbnail settings without repeating the onboarding
- `VIDEO_AUDIO=auto|native|tts`: keep the native audio of AI-generated clips instead of
  covering it with a second voiceover; `auto` keeps it only when the clip has audible sound
- Voice providers `TTS_PROVIDER=edge|gtts|local|openai|compatible`, including local servers
  exposing `/audio/speech`
- Thumbnail providers `frame` (a frame of the video), `local` (Stable Diffusion WebUI) and
  `compatible` (any `/images/generations` endpoint), next to Pollinations, Hugging Face and OpenRouter

### Changed
- New logo and a new 42-second demo (GIF in the README, MP4 in the repo): install, setup,
  Telegram control, the automatic pipeline and the published video

### Fixed
- Broken accented letters in the README media section

## [1.1.1] — 2026-11-27
### Security
- `tube-assistant update`, the setup wizard and the vedit module now install from the repository's current address (`github.com/metiutek/tube-assistant`). They still used the old account name `metiu1`, which only worked through GitHub's rename redirect: if that name were registered by someone else, an update would have installed their code. Docs and README links moved too.

## [1.1.0] — 2026-09-12

### Added
- AI video generation as clip source (`VIDEO_SOURCE=pexels|ibrido|ai`): Replicate, fal.ai, Luma,
  OpenRouter (image + local Ken Burns move), with a per-video spend cap and a separate cache
- Clip-source settings screen shared by the wizard (step 5/7) and the TUI (`tube-assistant clips`)
- Shared scheduling module (`moduli/scheduling.py`): one source of truth for production and
  publish hours used by the daemon, Telegram and the uploader
- SRT subtitles, on-screen key captions, delivery loudness normalisation (-14 LUFS)
- Render progress and explained errors on Telegram, live `/status`
- Disk guard with automatic cache cleanup, PID lockfile against double start
- `tube-assistant dry-run` and `tube-assistant preflight`
- Regression test suite (`tests/`) run by GitHub Actions

### Fixed
- `uv tool install` deployments shipped without background music and without the `.env`
  template: `assets/` and `.env.example` are now bundled in the wheel
- Launch scripts (`start.sh`, `installa.bat`, `avvia_agente.bat`) still called the old
  `youtube-ai-agent` command
- Stale duplicate of the wizard (`_wizard_standalone.py`) removed; one wizard for every install
- Model reasoning no longer leaks into video titles; random seed + temperature for varied content
- Telegram `Conflict` handled with retry/backoff; PID lock prevents double start

---

## [1.0.0] — 2026-05-16

### Added
- Full autonomous YouTube pipeline: analytics → script → TTS → footage → montage → thumbnail → upload
- 15 AI providers: OpenRouter, OpenAI, Anthropic, Gemini, Mistral, Groq, DeepSeek, xAI, Cohere, Together, Perplexity, Fireworks, Azure OpenAI, Ollama Cloud, Local Ollama
- Interactive TUI menu (`tube-assistant` with arrow-key navigation)
- Telegram bot for live control: force run, queue topics, skip, analytics, status
- Guided onboarding wizard via Telegram (4-step TUI)
- Pipeline checkpoint recovery — resumes from last completed step after crash
- `uv tool install` support — fast installation via uv
- Cross-platform: Windows, Linux, macOS
- All models overridable via env vars (`OPENAI_MODEL`, `GROQ_MODEL`, etc.)
- Background music support (chill, epic, mysterious, upbeat, tense)
- Analytics-driven topic and tone adaptation
- Long-term memory (`memoria_lungo_termine.json`)
- `CONTRIBUTING.md` and `LICENSE` (MIT)
