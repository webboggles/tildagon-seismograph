# Seismograph

A real-time seismograph app for the [Tildagon badge](https://tildagon.badge.emfcamp.org/) that turns the onboard BMI270 IMU into a vibration sensor with a scrolling waveform display.

## Features

- **Live waveform** &mdash; 100-sample scrolling plot from the accelerometer, updated at ~20 Hz
- **Auto-scaling** &mdash; Y-axis range smoothly tracks the signal so small tremors and heavy shakes both fill the screen
- **Richter readout** &mdash; approximate magnitude (R0.0&ndash;R9.9) derived from peak acceleration, colour-coded green/yellow/red
- **Axis cycling** &mdash; switch between X, Y, Z, and combined magnitude with UP/DOWN
- **3D wireframe** &mdash; spinning split-cuboid above the title, rendered in real time
- **Credits screen** &mdash; Web Order logo with IMU-driven parallax, accessible via CONFIRM or by cycling past MAG

## Controls

| Button | Action |
|--------|--------|
| UP / DOWN | Cycle views: X &rarr; Y &rarr; Z &rarr; MAG &rarr; Credits |
| CONFIRM | Jump to credits |
| CANCEL | Back from credits / exit app |

## Install

### From the app store

Search **Seismograph** in the Tildagon app store once it appears (~15 min after release).

### Manual install via mpremote

```
mpremote mkdir apps/seismograph
mpremote cp app.py :apps/seismograph/app.py
mpremote cp logo.png :apps/seismograph/logo.png
```

Hold the **reboop** button for 2 seconds to restart, then select Seismograph from the menu.

## How the Richter value works

The app tracks peak deviation from the running baseline and maps it logarithmically:

```
R = clamp(0, 9.9, 3 + log10(peak) * 2)
```

This is a toy approximation &mdash; not a calibrated instrument &mdash; but it gives satisfying numbers when you shake the badge.

## Licence

CC-BY-NC-4.0 &mdash; free to use and modify for non-commercial purposes with attribution.

Built by [weborder.uk](https://weborder.uk)
