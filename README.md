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

## Third-party parts
three.js and meshoptimizer (MIT licence), Capacitor (MIT licence), Sofia Sans fonts (SIL Open Font License).
