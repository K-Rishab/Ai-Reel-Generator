# AI Reel Generator

A web app that turns your pictures and a short text into a vertical video reel (1080×1920, 30 fps). The reel has a voice, and it can have captions, camera motion and transitions.

You run it on your own computer. The voice, the video and the face detection run on your computer. Only the optional script writer and the voice service use the internet.

---

## Contents

1. [Features](#1-features)
2. [Reel types: which page to use](#2-reel-types-which-page-to-use)
3. [How to get the best reel](#3-how-to-get-the-best-reel)
4. [Where to find or make images](#4-where-to-find-or-make-images)
5. [Tech stack and why we chose it](#5-tech-stack-and-why-we-chose-it)
6. [Install](#6-install)
7. [Settings (.env file)](#7-settings-env-file)
8. [Run the app](#8-run-the-app)
9. [How to use the app, step by step](#9-how-to-use-the-app-step-by-step)
10. [How it works inside](#10-how-it-works-inside)
11. [Project structure](#11-project-structure)
12. [Limits and rules](#12-limits-and-rules)
13. [Troubleshooting](#13-troubleshooting)
14. [Privacy, cost and licences](#14-privacy-cost-and-licences)
15. [Known limits and ideas for later](#15-known-limits-and-ideas-for-later)
16. [How to add a feature without breaking the code](#16-how-to-add-a-feature-without-breaking-the-code)

---

## 1. Features

| Feature | Basic page | AI page |
|---|---|---|
| Upload many PNG or JPG pictures | Yes | Yes |
| Picture preview and remove button | Yes | Yes |
| Voice from your text | Yes | Yes |
| Free voices (no account, no key) | Yes | Yes |
| ElevenLabs voices (only if you set a key) | Yes | Yes |
| AI script writer (Gemini) | No | Yes |
| 6 script tones | No | Yes |
| 7 transitions | No | Yes |
| 5 camera motions | No | Yes |
| Captions that follow the spoken words | No | Yes |
| Match pictures to the story (story sync) | No | Yes |
| Zoom toward faces | No | Yes |
| Blurred background for pictures that are not portrait | No (black bars) | Yes |
| Progress bar and "done" pop-up | Yes | Yes |
| Gallery of finished reels | Yes | Yes |

**Voices.** There are 9 free voices: US, British and Indian English, and Hindi. There are 10 ElevenLabs voices. They appear in the list only when `ELEVENLABS_API_KEY` is set.

**Transitions.** Fade, Dissolve, Slide, Wipe, Circle open, Dip to black, None (hard cut).

**Motions.** Slow zoom in, Slow zoom out, Slow pan, Mixed (changes for each picture), None (still pictures).

**Script tones.** Friendly, Funny, Motivational, Dramatic, Professional, Calm.

---

## 2. Reel types: which page to use

The app makes two kinds of reel.

### Type 1: Basic reel (`/create`)

- Every picture shows for the same time. The time is the length of the voice divided by the number of pictures.
- Each picture is fitted inside the portrait frame. A picture that is not portrait gets black bars.
- No motion, no transitions and no captions.
- Use it when you want a fast, plain slideshow with a voice.

### Type 2: AI reel (`/ai-create`)

The AI reel has all the options of the basic reel. It adds these options:

| Option | What it does | When to use it |
|---|---|---|
| **Write script with AI** | Gemini looks at up to 10 of your pictures and writes the text. You can edit the text. | You have pictures but no text. |
| **Transition** | A visual change between two pictures. | Almost always. Use Fade or Dissolve if you are not sure. |
| **Animation** | Slow camera motion on each picture. | Almost always. Use Slow zoom in or Mixed. |
| **Add captions** | White words with a black outline at the bottom. About 4 words show at a time. | Always, for people who watch with no sound. |
| **Match pictures to the story** (story sync) | Each picture changes when its part of the text is spoken. | When each picture shows a different part of the story. |
| **Zoom toward faces** | The motion aims at a face in the picture. | Pictures of people. |

### Storyline reel (AI page with story sync on)

A storyline reel is an AI reel with **Match pictures to the story** switched on. The order of the pictures is the order of the story. The app changes to the next picture at a pause between spoken words. It prefers a pause at a full stop or a comma.

If you switch story sync off, every picture gets an equal time, like the basic reel.

### Quick choice

| You want | Use |
|---|---|
| A fast slideshow with a voice | Basic page |
| A short story told with pictures | AI page, story sync **on** |
| A relaxed photo reel with soft motion | AI page, story sync off, Slow zoom in, Fade |
| A reel with a script written for you | AI page, press **Write script with AI** first |
| A reel in Hindi | AI page or basic page, choose Swara or Madhur (check the captions: see Troubleshooting) |

---

## 3. How to get the best reel

### Pictures

1. **Use portrait pictures (9:16).** The best size is 1080×1920 or larger. Phone photos in portrait mode work well.
2. **Other shapes work.** On the AI page, the app fills the empty space with a blurred copy of the picture. On the basic page, the empty space is black.
3. **Use PNG or JPG only.** Other types are ignored.
4. **Put the pictures in story order.** The number on each preview shows its place in the reel. New pictures go to the end of the list. The app cannot reorder pictures. To change the order, remove the pictures that are in the wrong place and add them again. A tip: name the files `01`, `02`, `03` and so on. When you select many files at once, the order usually follows the file names. Check the numbers on the previews. The app skips a picture that you add twice.
5. **Use one clear idea for each picture.** The viewer has only a few seconds to look at it.
6. **Keep the total upload under 50 MB.**

### Text

1. **Plan about 12 words for each picture.** This is the same number the script writer uses. A person speaks about 2.5 words each second, so 12 words is about 5 seconds.
2. **Write one short sentence for each picture.** Story sync cuts at punctuation first. A full stop or a comma at the end of each picture's part gives the cleanest cut.
3. **Write for the ear.** Use short, simple sentences. Spell out numbers and symbols that the voice might read in a strange way.
4. **Do not give a picture less than 1.5 seconds.** That is the shortest time the app allows for one picture. For very short voices the app lowers this limit.
5. **The reel is as long as the voice.** Count your words to control the length.

### Options (a good starting point)

These are suggestions from our own testing. They are not rules.

| Goal | Voice | Transition | Animation | Options |
|---|---|---|---|---|
| Story | Free Aria or Jenny | Fade | Mixed | Captions on, story sync on |
| Travel or nature | Free Sonia or Ryan | Dissolve | Slow pan | Captions on, story sync on |
| People and events | Free Jenny or Guy | Fade | Slow zoom in | Captions on, zoom toward faces on |
| Calm or poetry | Free Aria, tone **Calm** | Dissolve | Slow zoom out | Captions on |
| Fast, energetic | Free Guy, tone **Motivational** | Slide or Wipe | Slow zoom in | Captions on, story sync on |
| Indian audience | Neerja or Prabhat (English), Swara or Madhur (Hindi) | Fade | Mixed | Captions on |

Transitions are short. The app uses at most 0.6 seconds for each one, and never more than 40% of the shortest picture.

### The best result, in 6 steps

1. Pick 5 to 8 portrait pictures that tell a story.
2. Put them in order.
3. Press **Write script with AI**, or write about 12 words for each picture.
4. Read the text aloud. Cut anything that is hard to say.
5. Switch on captions and story sync.
6. Make the reel. If you do not like it, change one option and make it again.

---

## 4. Where to find or make images

### Free photo sites

| Site | Licence summary (checked on 10 Dec 2026) |
|---|---|
| [Pexels](https://www.pexels.com/license/) | Free for commercial use. No credit needed. You must not show identifiable people in a bad light. You must not imply that a person or brand endorses your content. |
| [Unsplash](https://unsplash.com/license) | Free for commercial and non-commercial use. No credit needed (credit is welcome). |
| [Pixabay](https://pixabay.com/service/license-summary/) | Free to use. No credit needed. Pictures that show a logo or brand have limits for commercial use. Some pictures may have extra rights. Check each picture. |

Licences can change. Read the licence page of a site before you publish a reel in public.

### Your own pictures

Your own phone photos are the best choice. You own them. They are also the pictures that show real faces, so the face zoom works well.

### AI-made pictures

You can make pictures with an AI image tool and upload them. Free plans, limits, picture sizes and licence terms are different for each tool and they change often. Check these points before you use a tool:

- Does the free plan add a logo to the picture?
- What size is the picture? Choose 1080×1920 (or the nearest portrait size).
- Does the licence allow your use?

As an example, the documentation of the Pollinations free service said (when we read it) that it made 768×768 pictures with a logo and allowed one picture each 45 seconds. Pictures of that size are small for a 1080×1920 reel. We did not build Pollinations into the app.

### Demo pictures

You can use the 5 demo pictures and the demo text from the demo kit to test the app. The text is: "The sun rises slowly over the quiet hills. The little town wakes up, and the windows begin to glow. Pine trees stand tall and watch the morning pass. At noon, the lake shines like a mirror. Night comes softly, and the stars take over the sky."

---

## 5. Tech stack and why we chose it

| Part | Tool | What it does | Why we chose it |
|---|---|---|---|
| Language | Python | All the logic. | Easy to read. It has a library for every part of this project. |
| Web framework | Flask | Routes, upload, status. | Small and simple. This app needs no more than a few routes. |
| Templates | Jinja2 (comes with Flask) | HTML pages and shared parts. | No extra tool needed. |
| Look | Bootstrap 5 and Font Awesome (from CDN) | Layout and icons. | A good look with little CSS. |
| Browser code | Plain JavaScript in small files | Preview, remove button, progress bar. | No build step and no framework to learn. |
| Video | ffmpeg | Motion, transitions, captions, sound, the final MP4. | The standard tool for video. It is free and runs on your computer. |
| Free voice | edge-tts | Speech and the time of each spoken word. | Free, no account, no key. The word times let us make captions and story sync. |
| Extra voice (optional) | ElevenLabs | More voices. | Kept as an optional engine. It loads only when you set a key. |
| Script writer | Google Gemini (`google-genai`) | Writes the text from your pictures. | It reads pictures, and it has a free tier. |
| Face detection | OpenCV (Haar cascade) | Finds faces so the motion can aim at them. | Free and runs on your computer. No picture leaves your computer. It is classic computer vision, not deep learning. |
| Settings | python-dotenv | Reads the `.env` file. | Keeps keys out of the code. |
| Storage | Plain files in folders | Jobs, status, finished reels. | No database to install. |

### Why two programs?

The **web app** (`main.py`) and the **worker** (`generate_process.py`) are two separate programs. They share only files in a job folder. A long video render cannot freeze the web page, and a crash in the worker cannot stop the web app.

### Why this code layout?

The rule for this project is **low coupling and high cohesion**. In plain words: each file does one job, and files know as little as possible about each other.

- `core/` has the app rules.
- `services/` has one file for each outside tool (ffmpeg, edge-tts, Gemini, OpenCV).
- A service file never imports from `core/`.
- A route file has routes only.

---

## 6. Install

These steps are for Windows with `uv`. On Mac or Linux, use the same steps with the right activate command.

### 1. Install ffmpeg

The app needs `ffmpeg` and `ffprobe` on your PATH. On Windows you can run:

```
winget install Gyan.FFmpeg
```

If `winget` cannot find it, download a Windows build from the ffmpeg download page and add its `bin` folder to your PATH. Close the terminal and open a new one. Then check:

```
ffmpeg -version
ffmpeg -filters | findstr "xfade subtitles"
```

The second command must show both `xfade` and `subtitles`. If one is missing, install a newer or "full" build of ffmpeg. The AI page needs both filters.

### 2. Make an environment and install the packages

In the project folder:

```
uv venv
.venv\Scripts\activate
uv pip install flask python-dotenv edge-tts google-genai "opencv-python-headless<5"
```

Optional, only if you want ElevenLabs voices:

```
uv pip install elevenlabs
```

Keep the `<5` in the OpenCV line. OpenCV 5.0.0 does not include the face detection file that this project needs. OpenCV 4.x does.

---

## 7. Settings (.env file)

Make a file named `.env` in the project folder (next to `main.py`). Never share this file and never upload it to GitHub.

```
GEMINI_API_KEY=your_google_ai_studio_key
# Optional
ELEVENLABS_API_KEY=your_elevenlabs_key
GEMINI_MODEL=gemini-3.1-flash-lite
```

| Name | Needed? | What it does |
|---|---|---|
| `GEMINI_API_KEY` | Only for **Write script with AI** | Get a key in [Google AI Studio](https://aistudio.google.com/apikey). Without it, the script button shows a message. All other features work. |
| `ELEVENLABS_API_KEY` | No | Adds the 10 ElevenLabs voices to the voice list. |
| `GEMINI_MODEL` | No | Changes the Gemini model. The default is `gemini-3.1-flash-lite`. If Google renames the model, set a new name here. |

You can run the app with **no keys at all**. You then get the free voices and every feature except the script writer.

---

## 8. Run the app

You must run **two programs**, each in its own terminal. Both need the environment active.

**Terminal 1 (web app):**

```
.venv\Scripts\activate
python main.py
```

**Terminal 2 (worker):**

```
.venv\Scripts\activate
python generate_process.py
```

Open <http://127.0.0.1:5000> in your browser.

If you start only the web app, the progress bar stays at "Waiting in the queue..." because no worker takes the job.

After you install or change a package, restart **both** programs.

---

## 9. How to use the app, step by step

### Basic reel

1. Open **Create Reel** in the menu.
2. Click **Choose Files** and select your pictures (PNG or JPG). You can click again to add more. New pictures go to the end.
3. Check the small previews and their numbers. The numbers show the order in the reel. Click the red **×** on a picture to remove it.
4. Type your text in the text box.
5. Choose a voice.
6. Click **Create Reel**.
7. Watch the progress bar. When it is done, a pop-up shows your reel.
8. Open **Gallery** at any time to see all finished reels.

### AI reel

1. Open **AI Reel** in the menu.
2. Add and check your pictures, as above.
3. Write your text, **or** use the script writer:
   1. Choose a tone.
   2. Optional: type a topic (up to 200 characters).
   3. Click **Write script with AI**.
   4. Read the text. Edit it as you like.
4. Choose a voice.
5. Under **Reel style**, choose a transition and an animation.
6. Switch these options on or off:
   - **Add captions**
   - **Match pictures to the story**
   - **Zoom toward faces**
7. Click **Create AI Reel**.
8. Wait for the pop-up. The reel is also in the **Gallery**.

### Where the files are

| What | Where |
|---|---|
| Finished reels | `static/reels/<job-id>.mp4` |
| Job folders (pictures, text, status) | `user_uploads/<job-id>/` |
| List of finished and failed jobs | `done.txt` and `failed.txt` |

You can delete old job folders and old reels to free disk space.

---

## 10. How it works inside

### The steps of one AI reel

1. **Submit.** The web app checks the text and the pictures, then saves a job folder. It writes the file `READY` last. This way the worker never sees a half-saved job.
2. **Queue.** The worker looks for jobs with a `READY` file every 4 seconds.
3. **Voice** (35% of the progress bar). The worker sends your text to the voice engine. It saves the audio and the time of each spoken word.
4. **Captions** (5%, only if captions are on). The worker makes a caption file from the word times.
5. **Story sync** (part of the render step). The worker decides how long each picture shows. It cuts at gaps between words, and it prefers punctuation.
6. **Face points** (part of the render step, only if face zoom is on). OpenCV finds a face in each picture. The motion aims at that point.
7. **Render** (60%). ffmpeg adds motion, transitions, the blurred background and the captions. It adds the audio. The reel is exactly as long as the voice.
8. **Done.** The worker writes the job ID in `done.txt` (or `failed.txt`). The browser asks `/status/<id>` and shows the pop-up.

The basic reel has two steps only: voice (40%) and video (60%).

### Web routes

| Route | Job |
|---|---|
| `/` | Home page |
| `/create` | Basic reel page and upload |
| `/ai-create` | AI reel page and upload |
| `/script` | The AI script writer (it never makes a job) |
| `/status/<id>` | Progress of a job |
| `/gallery` | List of finished reels |

### Job files

Only `core/jobs.py` knows these file names.

| File | Meaning |
|---|---|
| `READY` | The job is complete and waits for the worker. |
| `status.json` | State and progress for the browser. |
| `options.json` | Choices from the form: transition, motion, captions, sync, focus, kind. |
| `timings.json` | Word times from the voice engine. |
| `captions.ass` | The caption file. |

---

## 11. Project structure

```
main.py                 Web app (routes only)
generate_process.py     Worker (processes the queue)
config.py               Every setting and path
check_free_voices.py    Tests every free voice on your computer

core/                   App rules
  jobs.py               The job folder and its file names
  submission.py         Rules for a basic upload
  ai_submission.py      Rules for an AI upload
  scriptwriting.py      Rules for the script writer request
  jobqueue.py           Which jobs are waiting
  progress.py           Status and progress
  pipeline.py           Steps of a basic reel
  ai_pipeline.py        Steps of an AI reel
  pipelines.py          Picks the pipeline for a job

services/               One file for each outside tool
  video.py              ffmpeg (basic render)
  video_fx.py           ffmpeg (motion, transitions, captions)
  effects.py            List of transitions and motions
  captions.py           Words to caption file
  storysync.py          Decides the time of each picture
  focus.py              OpenCV face detection
  speech.py             Chooses the voice engine
  free_voice.py         edge-tts (free voices)
  tts.py                ElevenLabs (optional voices)
  voices.py             List of voices
  script.py             Gemini script writer

templates/              HTML pages and shared parts
static/js/              Small JavaScript files
static/css/             Style files
static/reels/           Finished reels
user_uploads/           Job folders
```

---

## 12. Limits and rules

| Rule | Value |
|---|---|
| Picture types | PNG, JPG, JPEG |
| Total upload size | 50 MB for one submit |
| Text | Required. There is no text-length limit in the code. |
| Shortest time for one picture (story sync) | 1.5 seconds (lower for very short voices) |
| Longest transition | 0.6 seconds |
| Pictures the script writer reads | Up to 10, each up to 2 MB (the browser makes them smaller before it sends them) |
| Script topic | Up to 200 characters |
| Script length | About 12 words for each picture, from 30 to 120 words |
| Output | MP4, 1080×1920, 30 fps, H.264 video, AAC audio |

---

## 13. Troubleshooting

| Problem | What to do |
|---|---|
| The progress bar stays at "Waiting in the queue..." | The worker is not running. Start `python generate_process.py`. |
| "Something went wrong while creating your reel" | Look at the worker terminal. It prints the real error. |
| Error about `xfade` or `subtitles` | Your ffmpeg is too old or has no caption support. Install a newer build. See step 6.1. |
| `ffmpeg` is not recognized | ffmpeg is not on your PATH. Install it and open a new terminal. |
| The voice step fails | The free voices need an internet connection. Run `python check_free_voices.py` to test every voice. |
| "Zoom toward faces" is switched off and cannot be selected | OpenCV is missing. Run `uv pip install "opencv-python-headless<5"`, then restart both programs. |
| The script button says the AI is not set up | Add `GEMINI_API_KEY` to `.env` and restart the web app. |
| The script button says the AI is busy | You reached the free-tier limit. Wait and try again. |
| ElevenLabs voices are missing | This is normal with no `ELEVENLABS_API_KEY`. |
| Hindi captions show empty boxes or wrong letters | The caption font is Arial. It may not have Hindi letters on every computer. We have not tested this. Switch captions off for Hindi, or ask for a font change. |
| Port 5000 is in use | Close the other program that uses it, or change the port in `main.py`. |

---

## 14. Privacy, cost and licences

- **Cost.** Every feature can run for free. The free voices need no account. The Gemini free tier has limits.
- **Gemini and your pictures.** The script writer sends your pictures to Google. Google states that content on the free tier may be used to improve its products. Do not use private pictures with the script writer. Use the paid tier if this matters to you.
- **Free voices.** The `edge-tts` library is unofficial. It uses an online Microsoft speech service. It needs internet. We did not check the terms of use for commercial work. Check them before you publish reels for money.
- **Face zoom.** Face detection runs on your computer. No picture leaves it.
- **Picture rights.** You are responsible for the pictures you use. Read the licence of each source (see section 4).
- **AI content.** Some platforms ask you to label AI-made content. Check the rules of the platform where you post.
- **Your keys.** Keep `.env` private.

---

## 15. Known limits and ideas for later

**Not proven yet**

- A full reel with a voice on every computer. Check ffmpeg first (step 6.1).
- A real Gemini call with a live key.
- Hindi caption letters.

**Not built**

- **An AI video model.** The "animation" is camera motion that ffmpeg makes from still pictures. It is not an AI video model.
- **Age change or face change.** We found no free service for it.
- **Background music.**
- **Picture reorder.** You must add the pictures in the right order (see section 3).

**Before you put the app online**

Do not publish this app on the internet as it is. First fix these points:

1. The gallery shows the reels of **all** visitors. Make it private for each visitor.
2. There is no login and no rate limit. Add them.
3. `python main.py` uses the Flask development server. Use a production server such as `gunicorn`.
4. Many free hosts delete files when they restart. Use storage that keeps files.
5. The free voice service may refuse requests from some cloud servers.
6. Run the web app and the worker as two processes.

---

## 16. How to add a feature without breaking the code

| You want to add | Change |
|---|---|
| A transition | One line in `TRANSITIONS` in `services/effects.py` |
| A motion | One line in `MOTIONS` in `services/effects.py`, and the motion code in `services/video_fx.py` |
| A free voice | One line in `FREE_VOICES` in `services/voices.py` |
| A script tone | One line in `TONES` in `services/script.py` |
| A step in the reel | A function and one `Step` in `core/ai_pipeline.py` (or `core/pipeline.py`). The progress bar adjusts by itself. |
| A new outside tool | A new file in `services/` that imports nothing from `core/` |
| A new kind of reel | A new pipeline in `core/`, one line in `core/pipelines.py`, a new page and a new route |

Keep each file to one job. Keep the services free of app rules. Keep the routes free of logic.
