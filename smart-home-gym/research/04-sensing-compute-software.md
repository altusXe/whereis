# 04 - Smart layer: sensing, compute, UI, software, connectivity

Date: 2026-11-26. Prices are approximate USD; items marked (est.) come from general knowledge, not a fetched source. Original design.

## 1. Force sensing
- **Motor-current estimate** (F = Kt*Iq*gear/r_spool): free, 1 kHz, no extra wiring. Errors come from friction, cogging, gearbox/cable losses (typically 3-10% of load, direction-dependent), and rotor-flux/temperature drift of Kt. Good for control and rep metrics; weak for absolute calibration. Mitigate with a friction map built per direction and speed, and a one-time calibration against known weights. (est.)
- **Inline S-type load cell (200 kg), 1 per station:** direct truth, catches cable/pulley friction. Prices: SparkFun TAS501 200 kg ~$97 ([SparkFun](https://www.sparkfun.com/load-cell-200kg-s-type-tas501.html)); Phidgets 200 kg ~$71 incl. tariffs ([RobotShop](https://www.robotshop.com/products/phidgets-steel-s-type-load-cell-200kg-c3)); Tedea 615 ~GBP150 ex-VAT ([RS](https://uk.rs-online.com/web/p/strain-gauges/4140859)). Mounting adds series height and one more failure point in the load path. It must be rated far above the cable limit, because a dropped load or a motor torque spike gives a dynamic overload. Use a 300 kg cell or add an overload stop (est.).
- **ADC:** HX711 is cheap but noisy and fixed at 10/80 SPS; users report 100-200 mg jitter at 10 Hz ([Arduino forum](https://forum.arduino.cc/t/24-bit-adc-recommendations-for-3-wire-sensor/1300682)). The ADS1232 offers 10/80 SPS with better specs but needs good analog filtering and layout ([TI datasheet](https://www.ti.com/lit/gpn/ADS1232), [E2E thread](https://e2e.ti.com/support/data-converters-group/data-converters/f/data-converters-forum/836296/ads1232-ads1232)). For >=500 SPS use ADS1256 or ADS131M02/ADS124S08 over SPI (est.). The load cell is trimming/safety truth, so 80-1000 SPS is enough.
- **Accuracy expectations (est.):** load cell ~0.1-0.3% FS (~0.2-0.6 kg of 200 kg) after calibration; current-only ~±1-2 kg after a friction map. Recommendation: current-based torque loop, plus load cell as an independent cross-check (|F_cell - F_motor| above a limit sends the unit to a safe state) and for calibration.

## 2. Position, velocity, rep detection
- **Primary:** the BLDC motor's own encoder, which is already required for FOC. AS5047P (14-bit, SPI, ~$5) or a motor-integrated encoder, ~1 kHz+ reads; cable position = counts x spool circumference / gear ratio. Add a spool-layer correction (diameter changes by wrap) or use a grooved spool. AS5600 (12-bit I2C, ~$2, slow) is too coarse for FOC. (est.)
- **Rate:** control loop 1-10 kHz for FOC current, 1 kHz position/velocity outer loop, and >=100 Hz logging. This resolves peak and mean concentric velocity.
- **Validity:** linear position transducers (cable-based, as here) are the common reference for bar velocity; mean velocity agrees better than peak, and IMUs were worse ([PMC7404723](https://pmc.ncbi.nlm.nih.gov/articles/PMC7404723), [PMC12015919](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12015919/)). Cable stations measure handle/cable velocity, not free-barbell path. Expected barbell VBT feature set is therefore cable-only, and a barbell IMU (e.g. WitMotion BLE ~$25 (est.)) or camera is optional.
- **Barbell tracking for rack lifts:** a separate cable-to-barbell LPT (~$150-300 commercial) or IMU on bar. Out of MVP scope.

## 3. Camera/AI form feedback
- **Pi 5 + Hailo-8L (AI HAT+ 13 TOPS):** YOLOv8-pose ~27 FPS at 640x640 vs ~0.5 FPS CPU-only ([Seeed](https://wiki.seeedstudio.com/yolov8_pose_estimation_on_recomputer_r1000_with_hailo_8l/)); ~30 FPS in a fall-detection build ([Elektor](https://www.elektormagazine.com/labs/pi-5hailo8l-ai-powered-fall-identification-recording-project)). End-to-end app FPS is lower than NPU-only numbers. MediaPipe/MoveNet-Lightning CPU on Pi 5 reaches roughly 15-30 FPS (est.).
- **Jetson Orin Nano Super dev kit:** $249 ([NVIDIA](https://blogs.nvidia.com/blog/jetson-generative-ai-supercomputer)); TensorRT YOLO ~200 FPS detection-only ([Ultralytics](https://www.ultralytics.com/blog/ultralytics-yolo11-on-nvidia-jetson-orin-nano-super-fast-and-efficient)); pose FPS not verified, likely >60. Overkill but headroom for 2 cameras.
- **Phone offload:** modern phones run MediaPipe BlazePose at 30 FPS on-device; zero BOM, but needs a stable mount and the app open (est.).
- **Pricing risk:** Pi 5 16GB went $120 -> $205 -> $220 -> ~$385 across Dec 2025-Nov 2026 on DRAM costs; sources disagree on the latest figure ([Tom's Hardware](https://www.tomshardware.com/raspberry-pi/raspberry-pi-5-price-increases-drastically-as-ai-shortage-bites-16gb-version-now-usd205-second-price-increase-in-three-months-over-70-percent-more-expensive-than-original-msrp), [GamingOnLinux](https://www.gamingonlinux.com/2026/11/raspberry-pi-has-another-price-increase-thanks-to-ai-data-centres/)). Use the 4 GB or 8 GB Pi 5 (still cheapest tier), or the Orin Nano. Pose needs <2 GB RAM.
- **Privacy:** all inference on-device; no frames leave the LAN; camera has a physical shutter or a hardware power switch, and defaults off. Store joint keypoints, not video, unless the user saves a clip.
- Pose is advisory only; never in the safety path (camera lag is 50-150 ms).

## 4. Real-time architecture
- **Per-station motor controller MCU** (STM32G4/H5 or ready-made ODrive/moteus/VESC-class board): FOC + torque/velocity/position loops 10-20 kHz current, 1 kHz outer. Safety logic independent of Linux: over-current, cable-speed limit, torque slew limit, encoder/phase fault, E-stop input, load-cell cross-check, watchdog to a hardware brake/driver-disable. Teensy 4.1 (~$32) or ESP32-S3 ($8-15) are fine as a supervisor but lack FOC peripherals (est.).
- **Supervisor MCU** (one per rack, STM32 or ESP32-S3): aggregates both stations, owns E-stop chain, load-cell ADCs, LEDs/buzzer; runs 1 kHz exchange with motor drivers.
- **Link:** CAN-FD (1-5 Mbit/s, differential, robust to motor noise) between MCUs; Pi connects via a CAN HAT (MCP2518FD, ~$30-45 (est.)) or USB-CAN. UART/USB-CDC acceptable for MVP. Linux sends high-level setpoints (mode, weight, limits) at 50-100 Hz; MCU executes the loop and streams state at 200-1000 Hz.
- **Watchdogs:** (a) MCU requires a heartbeat from Linux every 100-200 ms; loss makes it ramp to a lighter fixed load and then free-spool/brake as the default mode; (b) independent hardware watchdog (IWDG) on each MCU; (c) hardware E-stop cuts motor power via contactor/STO regardless of firmware. The safety path should not rely on Wi-Fi or the app.

## 5. Display / UI / connectivity
- **Built-in touchscreen:** 15.6" 1080p IPS HDMI touch ~$100-180 (est.), 21-24" ~$150-300; needs sweat/chalk resistance, matte or glass front, VESA mount. Gym-grade 21.5" Android panel $200-350 (est.).
- **Tablet/phone app:** zero hardware cost; BLE for pairing and Wi-Fi/WebSocket for data. Risk is OS support and users' devices. Recommended hybrid: Pi serves a local web UI (kiosk on a screen; same URL on a phone/tablet).
- **HR straps:** standard BLE Heart Rate Service 0x180D (Polar H10 ~$90, Garmin HRM-Dual ~$70 (est.)); handle RR interval batching in the notification parser ([Garmin forum](https://forums.garmin.com/developer/fit-sdk/f/discussion/440360/accidental-duplicate-post-please-delete-this-discussion-copy-and-retain-the-question-version)). Pi 5 BLE is adequate (1-2 straps).
- **Export:** CSV (per set and per rep, plus raw 100 Hz stream) always; FIT activity file for Garmin/Strava ([Garmin FIT](https://developer.garmin.com/fit/articles/file-types/activity.html), strength sets via set messages); Health Connect (Android) needs a companion app writing `ExerciseSessionRecord` + heart-rate samples ([Android docs](https://developer.android.com/health-and-fitness/health-connect/experiences/workouts)). Apple HealthKit also requires a native iOS app (HKWorkout), so deprioritize; the web UI cannot write either.

## 6. Software stack
- **Firmware:** Zephyr (CAN-FD, watchdog, OTA via MCUboot) or STM32 HAL + FreeRTOS; keep FOC in a bare-metal ISR. Arduino only for the prototype. Alternatively use an existing open-source motor controller (ODrive/moteus/VESC) and write only the supervisor.
- **Linux:** Python/Rust service (asyncio) + SQLite; FastAPI/WebSocket; React/Svelte PWA served locally, Chromium kiosk. Flutter/React Native only if native HealthKit/Health Connect/BLE are needed.
- **Training modes (control setpoints):**
  - Constant: F = W (torque mode), with friction compensation and a rate-limited start.
  - Eccentric overload: F = W_con on concentric, k x W_con (1.2-1.5x) when v < 0; limit the ramp on the turnaround.
  - Chains / variable resistance: F = W0 + k*x (position-based) or velocity-based (damping).
  - Spotter assist: if concentric velocity falls below a threshold (e.g. <0.1-0.15 m/s) after the sticking region and force requested is unmet, ramp load down by 10-30% and signal; adjustable and defaults conservative.
  - Isokinetic: velocity loop at v_set with force limit F_max; passes through zero cleanly.
  - Rep counting: smooth position (Savitzky-Golay or 2nd-order LPF at ~10 Hz), detect peaks/valleys with hysteresis (min ROM, min duration, e.g. ROM >= 25% of calibrated range); phase state machine IDLE -> CON -> ISO -> ECC; per-rep metrics: MCV, PV, ROM, TUT, power = F*v.
- **Data model:** User -> Session -> Exercise -> Set -> Rep, with a raw stream blob per set (100-1000 Hz). Export-friendly (CSV/FIT).
- **OTA:** signed images (MCUboot/Ed25519), A/B slots with rollback; Pi via apt/rauc/mender-style with signed bundles; MCU firmware updates only while idle and with zero load. Show versions in the UI.
- **Security (LAN device):** no cloud by default; mDNS name; HTTPS (self-signed/local CA) with pairing PIN shown on the screen; per-user tokens; rate limit; separate VLAN/guest-network guidance; no remote-command path that can change safety limits; safety parameters are readable only in the MCU and require a physical key/jumper or on-device confirmation to change; no default credentials; encrypted storage optional.

## Recommended baseline + alternatives
- Baseline: motor-current force + 1 inline 200-300 kg load cell per station (ADS1232 or ADS131M02), motor encoder AS5047P, STM32G4 FOC board per station, STM32/ESP32-S3 supervisor, CAN-FD to Pi 5, 15.6-21" touchscreen kiosk, local web UI, BLE HR, USB camera with on-Pi pose via Hailo-8L.
- Alternatives: (a) skip the load cell (current-only) for ~$200 savings, with calibration; (b) Orin Nano $249 instead of Pi+Hailo; (c) phone-based pose and UI only; (d) commercial ODrive/moteus to avoid custom FOC firmware.

## Design requirements derived
- REQ-01: Safety (E-stop, overspeed, overcurrent, loss-of-link) shall run on MCUs with hardware watchdogs and independent of the Linux/app layer.
- REQ-02: Motor torque/velocity loop >=10 kHz current, >=1 kHz outer loop; state stream to logger >=200 Hz (>=100 Hz minimum).
- REQ-03: Each station shall have an independent load measurement (load cell or second estimate) and trip if it deviates from the commanded force by more than a calibrated limit for >50 ms.
- REQ-04: Linux heartbeat timeout 100-200 ms shall move the station to a safe reduced load and then brake/free state; never hold full load.
- REQ-05: Load cell rating >= 1.5x maximum cable tension with mechanical overload stop; calibrated by a known-weight procedure in the UI.
- REQ-06: Encoder resolution gives <=0.1 mm cable position resolution at the handle; velocity filtered with documented latency (<20 ms).
- REQ-07: Rep counter uses hysteresis and min ROM; per-rep MCV/PV/power/TUT reported; >=98% rep-count accuracy target on test sets (est. target).
- REQ-08: Spotter-assist and eccentric overload must be opt-in, with a configurable ceiling and an immediate user cancel (release handle or button).
- REQ-09: Pose/AI on-device only; camera off by default with hardware shutter; store keypoints, not video, unless the user saves a clip.
- REQ-10: UI served locally (PWA), works offline; no mandatory cloud account.
- REQ-11: BLE HR via GATT 0x180D with RR parsing; CSV and FIT export at launch; Health Connect via companion app later.
- REQ-12: Signed OTA with rollback for Pi and MCUs, applied only when both stations are idle and unloaded.
- REQ-13: Local-network security: pairing PIN, HTTPS, per-user tokens, safety limits not changeable over the network.
- REQ-14: CAN-FD bus with termination, 120-ohm, shielded twisted pair, 1-5 Mbit/s; bus-off/timeout handled as a safety fault.
- REQ-15: Design the compute module to be swappable (Pi 5, Orin Nano, or phone) given DRAM-driven price volatility in 2026.

## Cost (approx., baseline) 
Pi 5 4-8 GB $90-160 (volatile); AI HAT+ 13 TOPS ~$70-110 (est., price unverified); camera $30-60; CAN HAT $35-45; 2x STM32 FOC drivers $60-150 each or ODrive/moteus $100-200; supervisor MCU $15-30; 2x load cell+ADC $110-150 each; 2x AS5047P $10; 15.6-21" touch $100-250; BLE HR strap $70-90; wiring/E-stop/contactor $60-120. Total electronics ~$900-1,500.

Sources: links inline. Unverified items: pose FPS on Orin Nano, current AI HAT+ price, Pi 5 latest price (sources conflict).
