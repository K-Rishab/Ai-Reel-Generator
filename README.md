# AI Reel Generator

Turn your pictures and a short text into a vertical reel with a voice, captions, camera motion and transitions. It runs on your own computer, and every feature has a free option.

<p align="center">
  <img src="docs/images/ai-page.png" alt="The AI Reel page: image picker, script writer, voice list and reel style options" width="340">
  &nbsp;&nbsp;
  <img src="docs/images/reel-frames.png" alt="Five frames of a reel made with the app: sunrise, town, forest, lake and night, each with a caption" width="620">
</p>

## Overview

AI Reel Generator is for people who have pictures and an idea but no video editor. You upload pictures and write a short text, or let an AI write it. The app speaks the text, shows the pictures in order and adds captions, motion and transitions. It replaces manual editing in a video app for simple story reels.

## Quick start

You need [uv](https://docs.astral.sh/uv/) and [ffmpeg](https://ffmpeg.org/download.html) first (see [Prerequisites](#prerequisites)).

```bash
git clone https://github.com/K-Rishab/Ai-Reel-Generator.git
cd Ai-Reel-Generator
uv sync
uv run python main.py
```

Open a second terminal in the same folder and start the worker:

```bash
uv run python generate_process.py
```

Open <http://127.0.0.1:5000> in your browser. You should see the home page. Go to **Create Reel** or **AI Reel**.

<p align="center">
  <img src="docs/images/home-page.png" alt="The home page: a purple header with the title and a start button, then three cards named AI Script Writer, Story Sync and Free Voices" width="620">
</p>

You need no API key. Free voices work at once. A key is needed only for the AI script writer (see [Configuration](#configuration)).

## Contents

- [Key features](#key-features)
- [Reel types](#reel-types)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Examples](#examples)
- [Tips for a better reel](#tips-for-a-better-reel)
- [Where to find images](#where-to-find-images)
- [Tech stack](#tech-stack)
- [How it works](#how-it-works)
- [Project structure](#project-structure)
- [Limits](#limits)
- [Troubleshooting](#troubleshooting)
- [Privacy, cost and licences](#privacy-cost-and-licences)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Credits](#credits)

## Key features

- **Many pictures in one reel.** Preview each picture and remove any of them.
- **Free voices.** 9 voices (US, British and Indian English, and Hindi). No account and no key.
- **More voices (optional).** 10 ElevenLabs voices appear when you set a key.
- **AI script writer.** Gemini reads your pictures and writes the text. You can edit it.
- **7 transitions.** Fade, Dissolve, Slide, Wipe, Circle open, Dip to black, None.
- **5 camera motions.** Zoom in, Zoom out, Pan, Mixed, None.
- **Captions.** The spoken words show on the video.
- **Story sync.** Each picture changes when its part of the text is spoken.
- **Face zoom.** The motion aims at a face in the picture.
- **Progress bar and gallery.** See the job progress and play your finished reels.

## Reel types

The app makes two kinds of reel.

| | Basic reel | AI reel |
|---|---|---|
| Page | `/create` | `/ai-create` |
| Time for each picture | Equal | Equal, or matched to the story |
| Picture that is not portrait | Black bars | Blurred copy of the picture fills the space |
| Motion, transitions, captions | No | Yes |
| AI script writer | No | Yes |
| Best for | A fast slideshow with a voice | A story, a travel reel, a photo reel |

**Storyline reel.** This is the AI reel with **Match pictures to the story** switched on. Your pictures are the scenes and your text is the story. The app changes to the next picture at a pause in the speech. It prefers a full stop or a comma.

**Which one should I pick?**

| You want | Use |
|---|---|
| A quick slideshow with a voice | Basic reel |
| A short story told with pictures | AI reel, story sync **on** |
| A calm photo reel | AI reel, story sync off, Slow zoom in, Fade |
| A reel with a script written for you | AI reel, press **Write script with AI** first |
| A reel with a Hindi voice | Basic or AI reel, voice Swara or Madhur (see [Troubleshooting](#troubleshooting) for captions) |

## Prerequisites

| Tool | Version | Check |
|---|---|---|
| [uv](https://docs.astral.sh/uv/) | any current version | `uv --version` |
| Python | 3.14 (uv installs it for you if it is missing) | `uv python list --only-installed` |
| [ffmpeg](https://ffmpeg.org/download.html) | A build with the `xfade` and `subtitles` filters | `ffmpeg -version` |
| Internet | For free voices and the script writer | - |
| [cloudflared](https://github.com/cloudflare/cloudflared/releases/latest) | Optional. Only for a demo on another network (see [Show it on a phone or at a demo](#show-it-on-a-phone-or-at-a-demo)) | `cloudflared --version` |

**Install ffmpeg on Windows:**

```bash
winget install Gyan.FFmpeg
```

If `winget` cannot find it, download a Windows build from the ffmpeg site and add its `bin` folder to your PATH. Then open a new terminal and check the filters:

```bash
ffmpeg -filters | findstr "xfade subtitles"
```

Both names must show. On Mac or Linux, use `grep` instead of `findstr`. The AI page needs both filters.

## Installation

1. Get the code:

   ```bash
   git clone https://github.com/K-Rishab/Ai-Reel-Generator.git
   cd Ai-Reel-Generator
   ```

2. Install the packages. They are listed in `pyproject.toml`:

   ```bash
   uv sync
   ```

3. Check that it worked:

   ```bash
   uv run python -c "import flask, edge_tts, cv2; print('OK')"
   ```

   It prints `OK`.

**Packages in `pyproject.toml`:** `flask`, `jinja2`, `python-dotenv`, `edge-tts`, `google-genai`, `opencv-python-headless<5`, `elevenlabs` and `qrcode[png]`.

Keep the `<5` on OpenCV. OpenCV 5.0.0 does not ship the face-detection file that this project uses. OpenCV 4.x does.

**If you add a package by hand,** use `uv add <package>` and not `uv pip install`. `uv sync` removes any package that is not listed in `pyproject.toml`.

## Configuration

Make a file named `.env` in the project folder, next to `main.py`. It is in `.gitignore`. Never share it.

```
GEMINI_API_KEY=paste-your-key-here
```

| Name | Required | Default | What it changes |
|---|---|---|---|
| `GEMINI_API_KEY` | Only for the script writer | none | Switches on **Write script with AI**. Get a key in [Google AI Studio](https://aistudio.google.com/apikey). |
| `GEMINI_MODEL` | No | `gemini-3.1-flash-lite` | The Gemini model name. Change it if Google renames the model. |
| `ELEVENLABS_API_KEY` | No | none | Adds the 10 ElevenLabs voices to the voice list. |

Without any key, the app still works. You get the free voices and every feature except the script writer.

Other settings are in `config.py`: the upload size limit, the allowed picture types and the worker check time.

## Usage

Start the two programs (see [Quick start](#quick-start)). The web app and the worker must both run. If only the web app runs, the progress bar stays at "Waiting in the queue...".

### Make a basic reel

1. Open **Create Reel**.
2. Click **Choose Files** and select your PNG or JPG pictures. Click again to add more. New pictures go to the end.
3. Check the numbers on the previews. They show the order in the reel. Click **×** to remove a picture.
4. Type your text.
5. Choose a voice.
6. Click **Create Reel**. Wait for the pop-up.

### Make an AI reel

1. Open **AI Reel**.
2. Add your pictures, as above.
3. Write your text. Or let the AI write it:
   1. Choose a tone: Friendly, Funny, Motivational, Dramatic, Professional or Calm.
   2. Optional: type a topic.
   3. Click **Write script with AI**, then edit the text.
4. Choose a voice.
5. Choose a transition and an animation.
6. Switch on or off: **Add captions**, **Match pictures to the story**, **Zoom toward faces**.
7. Click **Create AI Reel**. Wait for the pop-up.

### Find your reels

| What | Where |
|---|---|
| Finished reels | **Gallery** page, or `static/reels/<job-id>.mp4` |
| Pictures and status of each job | `user_uploads/<job-id>/` |
| List of finished and failed jobs | `done.txt` and `failed.txt` |

You can delete old job folders and old reels to free disk space.

### Show it on a phone or at a demo

`run_demo.py` starts the web app and shows a QR code in the terminal. It also saves the code as `demo_qr.png`, so you can put it on a slide. While it runs, the home page shows the same code in a **Try this on your device** section. Start the worker first (see [Quick start](#quick-start)). **Do not run `main.py` at the same time.** `run_demo.py` starts the web app by itself, so you need only two programs: the worker and `run_demo.py`.

| Mode | Command | Who can open it |
|---|---|---|
| Public link | `uv run python run_demo.py` | Anyone who has the link, on any network |
| Same Wi-Fi | `uv run python run_demo.py --wifi` | Phones on the same Wi-Fi as your computer |

**Set up the public link (one time):**

1. Download `cloudflared` from the [releases page](https://github.com/cloudflare/cloudflared/releases/latest). On Windows, get `cloudflared-windows-amd64.exe`.
2. Put the file in the project folder, next to `main.py`. It is in `.gitignore`.
3. Run `uv add "qrcode[png]"`. Keep the `[png]`. Without it, QR pictures fail with an error.

The public link comes from a free Cloudflare Quick Tunnel. It needs no account. The link is random and changes each time you start the script. It works only while your computer and the script run. Cloudflare says that Quick Tunnels are for testing and development, and that they have no uptime guarantee.

**Before you share the link:**

- The app has no login. Everyone who has the link can make reels and see the whole gallery.
- If `ELEVENLABS_API_KEY` is in `.env`, visitors can use your ElevenLabs credits. The script prints a warning when it finds the key.
- Each visitor who uses the script writer uses your Gemini free-tier limit.
- The worker makes one reel at a time (we did not measure how long this takes). Many visitors at once wait in the queue.
- Delete `static/reels/` after the event.

`run_demo.py` keeps Flask debug mode off. Do not turn it on for a public link, because the debugger can run code on your computer.

## Examples

Example files are in `examples/demo/`: five pictures and a text file.

### Example 1: a story reel

1. Open **AI Reel**.
2. Add the five pictures from `examples/demo/`.
3. Paste the text from `examples/demo/story.txt`:

   > The sun rises slowly over the quiet hills. The little town wakes up, and the windows begin to glow. Pine trees stand tall and watch the morning pass. At noon, the lake shines like a mirror. Night comes softly, and the stars take over the sky.

4. Choose these options: voice **Aria (free)**, transition **Fade**, animation **Mixed**, captions **on**, story sync **on**.
5. Click **Create AI Reel**.

The text has five sentences for five pictures. Each picture changes when its sentence is spoken.

### Example 2: a reel with a script from the AI

1. Open **AI Reel** and add 4 to 6 of your own pictures.
2. Choose the tone **Calm**. Type the topic `A weekend by the lake`.
3. Click **Write script with AI**. Read the text and edit any line.
4. Choose voice **Sonia (free)**, transition **Dissolve**, animation **Slow zoom out**.
5. Switch on captions and story sync. Click **Create AI Reel**.

This example needs `GEMINI_API_KEY`.

## Tips for a better reel

### Pictures

1. **Use portrait pictures (9:16).** A size of 1080×1920 or more is best. Phone photos in portrait mode work well.
2. **Other shapes work.** The AI page fills the empty space with a blurred copy of the picture. The basic page adds black bars.
3. **Use PNG or JPG.** The app ignores other types.
4. **Put the pictures in story order.** The app cannot reorder pictures. To change the order, remove the pictures that are in the wrong place and add them again. Name your files `01`, `02`, `03` and so on. When you select many files at once, the order usually follows the file names.
5. **Show one clear idea in each picture.**

### Text

1. **Plan about 12 words for each picture.** A person speaks about 2.5 words each second. So 12 words is about 5 seconds.
2. **Write one short sentence for each picture.** Story sync cuts at punctuation first. A full stop or a comma at the end of each part gives the cleanest cut.
3. **Write for the ear.** Use short, simple sentences. Spell out numbers and symbols.
4. **The reel is as long as the voice.** Count your words to control the length.
5. **Do not give a picture less than 1.5 seconds.** That is the shortest time that story sync allows.

### Options to start with

These are suggestions, not tested rules.

| Goal | Voice | Transition | Animation | Options |
|---|---|---|---|---|
| Story | Aria or Jenny | Fade | Mixed | Captions on, story sync on |
| Travel or nature | Sonia or Ryan | Dissolve | Slow pan | Captions on, story sync on |
| People and events | Jenny or Guy | Fade | Slow zoom in | Captions on, face zoom on |
| Calm or poetry | Aria, tone **Calm** | Dissolve | Slow zoom out | Captions on |
| Fast and energetic | Guy, tone **Motivational** | Slide or Wipe | Slow zoom in | Captions on, story sync on |

## Where to find images

| Source | Licence (checked 10 Dec 2026) |
|---|---|
| Your own photos | You own them. Face zoom works well with them. |
| [Pexels](https://www.pexels.com/license/) | Free for commercial use. No credit needed. Do not show identifiable people in a bad light. Do not imply that a person or brand endorses your content. |
| [Unsplash](https://unsplash.com/license) | Free for commercial and non-commercial use. No credit needed. |
| [Pixabay](https://pixabay.com/service/license-summary/) | Free to use. No credit needed. Pictures with a logo or brand have limits for commercial use. Some pictures may carry extra rights. |
| AI image tools | Free plans, picture sizes and licence terms differ and change. Check each tool before you use it. |

Licences can change. Read the licence of a site before you publish a reel.

When you use an AI image tool, ask for a portrait picture (1080×1920 if the tool allows it). Check that the free plan does not add a logo. For example, the documentation of the Pollinations free service said (when we read it) that its pictures were 768×768 with a logo. That is small for a reel. We did not build Pollinations into the app.

## Tech stack

| Part | Tool | What it does | Why we chose it |
|---|---|---|---|
| Language | Python 3.14 | All the logic. | Easy to read, and it has a library for each part. |
| Web framework | Flask | Routes, upload, status. | Small. This app needs only a few routes. |
| Pages | Jinja2, Bootstrap 5, Font Awesome | HTML pages, layout and icons. | A good look with little CSS. |
| Browser code | Plain JavaScript | Preview, remove button, progress bar. | No build step and no framework. |
| Video | ffmpeg | Motion, transitions, captions, sound, MP4. | The standard video tool. It is free and runs on your computer. |
| Free voice | edge-tts | Speech, and the time of each word. | No account and no key. The word times make captions and story sync possible. |
| Extra voice | ElevenLabs (optional) | More voices. | It loads only when you set a key. |
| Script writer | Google Gemini (`google-genai`) | Writes text from your pictures. | It reads pictures and has a free tier. |
| Face detection | OpenCV (Haar cascade) | Finds faces for the motion. | Free, and it runs on your computer. It is classic computer vision, not deep learning. |
| Settings | python-dotenv | Reads `.env`. | Keeps keys out of the code. |
| Demo link (optional) | cloudflared, qrcode (`qrcode[png]`) | A public link and a QR code for a demo. | Free, and `cloudflared` needs no account. |
| Storage | Plain files | Jobs, status, reels. | No database to install. |
| Packages | uv | Python versions and packages. | Fast, and one tool does both. |

**Why two programs?** The web app (`main.py`) and the worker (`generate_process.py`) share only files in a job folder. A long render cannot freeze the web page. A crash in the worker cannot stop the web app.

**Why this code layout?** The rule is low coupling and high cohesion. Each file does one job. `core/` holds the app rules. `services/` holds one file for each outside tool. A service never imports from `core/`.

## How it works

The steps of one AI reel:

1. **Submit.** The web app checks the text and pictures and saves a job folder. It writes the file `READY` last, so the worker never sees a half-saved job.
2. **Queue.** The worker looks for new jobs every 4 seconds.
3. **Voice.** The worker makes the audio and the time of each spoken word.
4. **Captions.** If captions are on, it writes a caption file from the word times.
5. **Story sync.** If it is on, the worker decides how long each picture shows. It cuts at gaps between words.
6. **Face points.** If face zoom is on, OpenCV finds a face in each picture.
7. **Render.** ffmpeg adds motion, transitions, the blurred background, captions and audio. The video is as long as the voice.
8. **Done.** The worker writes the job ID in `done.txt`. The browser sees it and shows the pop-up.

A basic reel has two steps: voice, then video.

**Routes:** `/` (home), `/create`, `/ai-create`, `/script` (script writer), `/status/<id>` (progress) and `/gallery` and `/qr.png` (the demo QR code, only in demo mode).

## Project structure

```
main.py                 Web app (routes only)
generate_process.py     Worker (processes the queue)
run_demo.py             Demo launcher (shows a QR code for phones)
config.py               Settings and paths
check_free_voices.py    Tests every free voice on your computer
pyproject.toml          Packages (used by uv)

core/                   App rules
  jobs.py               The job folder and its file names
  submission.py         Rules for a basic upload
  ai_submission.py      Rules for an AI upload
  scriptwriting.py      Rules for the script writer request
  jobqueue.py           Which jobs are waiting
  demo_link.py          The demo address (set by run_demo.py)
  progress.py           Status and progress
  pipeline.py           Steps of a basic reel
  ai_pipeline.py        Steps of an AI reel
  pipelines.py          Picks the pipeline for a job

services/               One file for each outside tool
  video.py, video_fx.py ffmpeg
  effects.py            List of transitions and motions
  captions.py           Words to caption file
  storysync.py          How long each picture shows
  focus.py              OpenCV face detection
  speech.py             Chooses the voice engine
  free_voice.py         edge-tts
  tts.py                ElevenLabs
  voices.py             List of voices
  qrcode_png.py         QR code pictures
  script.py             Gemini script writer

templates/              HTML pages and shared parts
static/js/, static/css/ Browser code and styles
static/reels/           Finished reels
user_uploads/           Job folders
examples/demo/          Demo pictures and text
docs/images/            Pictures used in this README
```

## Limits

| Rule | Value |
|---|---|
| Picture types | PNG, JPG, JPEG |
| Upload size | 50 MB for one submit |
| Text | Required. No length limit in the code. |
| Shortest time for one picture (story sync) | 1.5 seconds (lower for a very short voice) |
| Longest transition | 0.6 seconds |
| Pictures the script writer reads | Up to 10, each up to 2 MB (the browser makes them smaller first) |
| Script topic | Up to 200 characters |
| Script length | About 12 words for each picture (30 to 120 words) |
| Output | MP4, 1080×1920, 30 fps, H.264 video, AAC audio |

## Troubleshooting

| Problem | What to do |
|---|---|
| The progress bar stays at "Waiting in the queue..." | The worker is not running. Start `uv run python generate_process.py`. |
| "Something went wrong while creating your reel" | Read the worker terminal. It prints the real error. |
| Error about `xfade` or `subtitles` | Your ffmpeg is too old or has no caption support. Install a newer build. |
| `ffmpeg` is not recognized | ffmpeg is not on your PATH. Install it and open a new terminal. |
| The voice step fails | Free voices need internet. Run `uv run python check_free_voices.py` to test each voice. |
| "Zoom toward faces" is off and cannot be selected | OpenCV is missing. Run `uv sync`, then restart both programs. |
| The script button says the AI is not set up | Add `GEMINI_API_KEY` to `.env` and restart the web app. |
| The script button says the AI is busy | You reached the free-tier limit. Wait and try again. |
| ElevenLabs voices are missing | This is normal when `ELEVENLABS_API_KEY` is not set. |
| Hindi captions show empty boxes | The caption font is Arial. It may lack Hindi letters. We have not tested this. Switch captions off for Hindi. |
| `run_demo.py` says `cloudflared` was not found | Put `cloudflared.exe` in the project folder, or install it so it is on your PATH. Or use `--wifi`. |
| A phone cannot open the `--wifi` link | The phone must use the same Wi-Fi. Allow Python on **Private networks** in the Windows firewall. Some Wi-Fi networks block phone-to-computer traffic. |
| The home page has no **Try this on your device** section | You opened an app that `main.py` started. The section shows only when `run_demo.py` starts the app. Close `main.py` and run only the worker and `run_demo.py`. |
| Port 5000 is in use | Close the other program, or change the port in `main.py`. |
| A package disappeared after `uv sync` | It was not in `pyproject.toml`. Add it with `uv add <package>`. |

## Privacy, cost and licences

- **Cost.** Every feature can run for free. The Gemini free tier has limits.
- **Gemini and your pictures.** The script writer sends your pictures to Google. Google states that free-tier content may be used to improve its products. Do not use private pictures with the script writer.
- **Free voices.** `edge-tts` is an unofficial library that uses an online Microsoft speech service. It needs internet. We did not check its terms for commercial use. Check them before you earn money from reels.
- **Face zoom.** It runs on your computer. No picture leaves it.
- **Picture rights.** You are responsible for the pictures you use.
- **Your keys.** Keep `.env` private.
- **Demo link.** A public link lets anyone use your computer, your free-tier limits and your gallery. Share it only for the time of the demo.

## Roadmap

**Not proven yet**

- A full reel with a voice on every computer.
- A real Gemini call with a live key.
- The public demo link (`run_demo.py`) with a real Cloudflare tunnel.
- Hindi caption letters.

**Not built**

- An AI video model. The animation is camera motion that ffmpeg makes from still pictures.
- Age change or face change. We found no free service for it.
- Background music.
- Picture reorder.

**Before you put the app online**

Do not publish this app on the internet as it is. First fix these points:

1. The gallery shows the reels of all visitors. Make it private for each visitor.
2. There is no login and no rate limit. Add both.
3. `main.py` runs the Flask development server. Use a production server such as `gunicorn`.
4. Many free hosts delete files when they restart. Use storage that keeps files.
5. The free voice service may refuse requests from some cloud servers.
6. Run the web app and the worker as two processes.

`run_demo.py` is for short demos on your own computer. It is not a way to host the app.

## Contributing

Keep the code modular. Each file does one job.

| To add | Change |
|---|---|
| A transition | One line in `TRANSITIONS` in `services/effects.py` |
| A motion | One line in `MOTIONS` in `services/effects.py`, and its code in `services/video_fx.py` |
| A free voice | One line in `FREE_VOICES` in `services/voices.py` |
| A script tone | One line in `TONES` in `services/script.py` |
| A step in the reel | A function and one `Step` in `core/ai_pipeline.py` |
| An outside tool | A new file in `services/`. It must not import from `core/`. |
| A new kind of reel | A new pipeline in `core/`, one line in `core/pipelines.py`, a new page and a new route |

To send a change: fork the repository, make a branch, and open a pull request. Describe what you changed and how you tested it.

## License

No license file exists yet. Until the owner adds one, all rights are reserved. To allow others to use the code, add a `LICENSE` file.

## Credits

This project uses [Flask](https://flask.palletsprojects.com/), [ffmpeg](https://ffmpeg.org/), [edge-tts](https://github.com/rany2/edge-tts), [Google Gemini](https://ai.google.dev/), [OpenCV](https://opencv.org/), [ElevenLabs](https://elevenlabs.io/), [Bootstrap](https://getbootstrap.com/) and [Font Awesome](https://fontawesome.com/).
