# Project 941

A Typhoon-class submarine simulator for iPhone, Android and the browser. Walk six compartments, run the reactor, sonar, torpedoes and missiles, and play seven missions plus free patrol. The procedures are simplified for play and the missile ranges are fictional.

- `www`: the game itself, a static site with no build step
- `android`, `ios`: the phone app projects
- `blender`: editable Blender models and the scripts that build them
- `render.yaml`: settings to host the game on Render

The whole game is in `www`. It runs offline, with no accounts, ads or tracking.

## Android, on your computer
1. Install Node 22 and Android Studio.
2. In this folder run `npm install`, then `npm run android`.
3. In Android Studio, plug in the phone and press Run.

## iPhone (needs a Mac)
1. Install Node 22 and Xcode.
2. In this folder run `npm install`, then `npm run ios`.
3. Choose your Apple ID team under Signing, plug in the iPhone and press Run.

## Android without a computer setup
Every push builds an `.apk`. Open the Actions tab, choose the latest run and download `project-941-android-apk`.

## Before you publish
- Change `io.github.carlos1980s.project941` to your own app ID: in `capacitor.config.json`, `android/app/build.gradle`, the Java folder and package line, `strings.xml`, and the Xcode project.
- You need a Google Play account and an Apple Developer account.
- Expect an age rating for simulated violence, and a declaration of the missile content.

## Changing the game
- `www/js/main.js`: missions, cameras and controls
- `www/js/sub.js`: how the boat handles
- `www/js/systems.js`: reactor, air, damage and noise
- `www/js/weapons.js`: torpedoes, missiles and effects
- `www/js/env.js`: sea, sky, ice and seabed
- `www/js/interior.js`, `panels.js`, `screens.js`: compartments and stations

## How the boat was matched
Shape, colours, hatches, consoles and uniforms follow published photographs of TK-208 Dmitry Donskoy and her sisters. The photographs were used only as reference. None of them, and no part of them, is included in the game. The layout is condensed to play well on a phone and is not an engineering drawing.

## Third-party parts
- three.js and meshoptimizer: MIT licence. Capacitor: MIT licence. Sofia Sans fonts: SIL Open Font License.
- Crew bodies start from the MakeHuman base mesh and rig: CC0.
- Crew skin textures, hair, eyebrows and eyelashes: MakeHuman system assets (CC0), taken from the CC0 asset set in github.com/abdulrehman043/humanforge. The coveralls are our own, draped with Blender's cloth simulation (`blender/scripts/cloth.py`).
- Dive scene (`www/film/dive.mp4`): our own models, rendered with Blender Cycles (`blender/scripts/film.py`).
- Smoke, fire and rock textures come from the BabylonJS Assets library: CC BY 4.0, https://github.com/BabylonJS/Assets. The rock colour was changed.
- Crew voices were made offline with Kokoro through sherpa-onnx: Apache 2.0.
- Sound effects, models, other textures and code were made for this project.

## Releasing to the stores
Every push builds a test APK signed with the shared test key in `android/app/test.keystore`. That key is public, so never use it for a store release. For Google Play, create your own key and add it as the repository secrets `STORE_KEYSTORE_BASE64`, `STORE_PASSWORD` and `STORE_ALIAS`. The build then also makes a signed store bundle. An iPhone release needs an Apple Developer account and a Mac with Xcode.
