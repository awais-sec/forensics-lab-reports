# Digital Video Quality, Sampling, and Camera Categories

Third entry in my digital video forensics series. Episode 2 nailed down the vocabulary, pixels, sampling, frame rate. This one goes a level deeper into how color and tonal detail actually get digitized, how interlacing works (and breaks), and then pivots into something genuinely useful for casework: the different categories of video a forensic examiner is likely to encounter, from CCTV to bodycams to dashcams, and what makes each one behave differently as evidence.

## Quantization and Bit Resolution

Sampling tells you where to measure. Quantization tells you how finely to measure it. Once a frame is spatially sampled into a grid of pixels, each pixel's color or intensity still has to be represented as a specific numeric value, and quantization is the process of mapping the (effectively infinite) range of real-world intensity values down to a finite set of discrete levels.

Reduce the number of quantization levels and you lose detail. Reduce it enough and you start getting a specific, recognizable kind of artifact: false contours, visible banding where there should be a smooth gradient, because the image no longer has enough distinct levels to represent one.

![Big Bird stamp quantized at 256, 32, 16, 8, 4, and 2 levels, showing progressive loss of detail and the contouring effect](screenshots/fig-01-quantization-levels-bigbird.png)

Bit depth is what determines how many quantization levels are available. A frame with n bits per pixel can represent 2^n distinct values. A 1-bit frame is bitonal, strictly black or white, 2 possible values. An 8-bit frame is grayscale, 256 possible values. A 24-bit frame is full color, 16,777,216 possible values, which is the industry standard for RGB.

| Bit Depth | Type of Frame | Formula | Number of Colors |
|---|---|---|---|
| 1 | Bitonal | 2¹ | 2 |
| 8 | Grayscale | 2⁸ | 256 |
| 24 | Color | 2²⁴ | 16,777,216 |

![Bit depth table alongside a street scene shown as bitonal, grayscale, and full color versions](screenshots/fig-03-bit-depth-color-comparison.png)

The jump from bitonal to grayscale to color isn't subtle. At 1 bit the cottage-lined street is reduced to stark black and white shapes, barely recognizable. At 8 bits the grayscale version recovers the full tonal range but no color information. Only at 24 bits does the scene actually look like what a camera saw.

There's a useful analogy for why this matters even once you're past the point of visible banding: dynamic range versus bit depth is like a staircase. More steps (more bits) means a smoother, more gradual climb between the darkest and brightest points in a scene. Fewer steps means bigger, more visible jumps, even if the top and bottom of the staircase are in the same place.

## More About Color Frames

An RGB frame isn't really one image, it's three: a red channel, a green channel, and a blue channel, corresponding roughly to the three types of color receptors in the human eye. Split any color frame into its constituent channels and each one is its own grayscale image.

![A color street scene split into its red, green, and blue channel images](screenshots/fig-04-rgb-channel-decomposition.png)

If the frame is 24-bit, which has been the industry standard since roughly 2005, each of the three channels gets 8 bits, giving 256 brightness levels per channel. A 48-bit frame, a much higher color depth used in some professional and scientific applications, gives each channel a full 16 bits instead.

## Progressive and Interlaced Sampling: Frames and Fields

Temporal sampling isn't always a clean "one complete frame at a time" process. A video signal can be sampled progressively, as a series of complete frames, or it can be sampled as a sequence of interlaced fields. In interlaced video, only half the data in a frame, one field, is captured at each sampling interval. A field is either the odd-numbered or even-numbered horizontal lines of a complete frame, and an interlaced video is really a continuous alternating sequence of top fields and bottom fields.

![Sequence of alternating top field and bottom field strips making up an interlaced video signal](screenshots/fig-05-interlaced-fields-diagram.png)

The advantage of interlacing is data efficiency: it's possible to transmit twice as many fields per second as the number of frames in an equivalent progressive sequence running at the same data rate, which gives the appearance of smoother motion. A PAL video sequence, for instance, sends 50 fields per second, and played back that can look smoother than an equivalent 25 fps progressive sequence, despite using the same amount of data.

The disadvantage is the thing forensic examiners actually care about: motion artifacts. If an object in the scene moves fast enough to be in meaningfully different positions between one field and the next, you get a visible combing or interlacing artifact where the two half-resolution fields don't line up.

![Two interlaced fields of a moving scene showing combing artifacts, alongside the clean combined frame](screenshots/fig-06-interlacing-combing-artifact.png)

This isn't a minor rendering glitch, it's genuinely useful signal. A close crop on a moving vehicle wheel makes the combing pattern unmistakable, horizontal tearing that tracks directly with how fast the object was moving between fields.

![Close crop of a moving vehicle wheel showing visible combing artifacts from interlaced capture](screenshots/fig-07-combing-artifact-wheel-closeup.png)

Progressively scanned video doesn't have this problem. Because the entire frame is captured and displayed at once rather than split across two time-offset fields, progressive video looks sharper and better defined, especially in scenes with a lot of fast motion. That's a meaningful forensic distinction: combing artifacts are themselves evidence that a source was interlaced, and the degree and direction of the combing can say something about the motion that produced it.

### 1080p and 1080i

This is where terms like 1080i, 1080p, 720p, and 480i actually come from. The integer is the spatial resolution, specifically the height of the video frame in pixels. The suffix is the scanning method. 'p' means progressive: the entire frame is displayed on screen at once. 'i' means interlaced: half the frame appears first, and the other half appears 1/60th of a second later.

So a 1080p video is a progressively scanned video at 1920x1080. A 1080i video is also nominally 1920x1080, but it's interlaced, meaning each of the even and odd fields that make it up only actually carries 1920x540 worth of information at any given instant. Same headline resolution, meaningfully different actual information content per captured instant.

## Categorization of Digital Videos

From a forensics standpoint, the most useful ways to categorize digital video come down to two things: what kind of device recorded it, and what kind of scene it captured.

![Categories of video based on recording device type: security/surveillance, personal camera, dashcam/in-car, and sousveillance videos](screenshots/fig-08-video-categories-by-device.png)

![Categories of video based on characteristics of the captured scene: static/dynamic, indoor/outdoor, RGB/grayscale/infrared, and day-time/night-time](screenshots/fig-09-video-categories-by-scene.png)

Both matter for forensic work because each category comes with its own typical resolution, frame rate, compression behavior, and failure mode. Knowing which category you're dealing with tells you what to expect, and what to be suspicious of if the footage doesn't match that expectation.

## Security and Surveillance Camera Videos

Surveillance cameras are genuinely everywhere now: convenience stores, restaurants, malls, traffic intersections, transit systems, banks, ATMs, schools. The footage they generate often serves directly as proof that an event occurred, an evidence repository for post-incident analysis in both criminal and civil cases.

CCTV and IP (Internet Protocol) surveillance are the two dominant options. IP surveillance is essentially a digitized, networked version of CCTV: IP cameras, unlike analog CCTV cameras, can send and receive data over a computer network or the internet directly. That comes at a real cost difference, IP systems are considerably more expensive to deploy than analog CCTV setups.

CCTV footage shows up in a wide range of spatial resolutions, and the table below covers the ones that come up most often:

![Table of common CCTV and IP camera resolutions, from QCIF up through 4MP](screenshots/fig-10-cctv-ip-resolution-table.png)

An important distinction: the resolution at which a surveillance camera records footage isn't necessarily the resolution at which that footage ends up stored. Because most surveillance systems run 24/7, the footage typically undergoes heavy compression to manage storage, and that compression is usually the primary cause of visual quality loss in recovered footage, not the original camera resolution.

The storage medium itself has a history worth knowing. VCRs were the original recording method, fully analog. DVRs replaced them by the mid-1990s, converting analog CCTV to digital and enabling remote monitoring and faster search. DVRs eventually gained Ethernet connectivity, becoming network DVRs (NDVRs). Hybrid DVRs, which support both analog CCTV and IP cameras simultaneously, came after that. Magnetic hard disk drives are still the dominant storage technology today, though solid state storage (flash, SD, SSD) is gaining ground on affordability and capacity, while optical storage (CD, DVD, Blu-Ray) is fading out. For networked systems specifically, NAS, SAN, and DAS are all in active use as storage architectures.

Display resolution matters too, since the television specifications CCTV traditionally relies on come with their own ceiling. NTSC tops out at 720x486, PAL at 720x576.

Frame rate is a separate, deliberate choice, not a fixed property of "surveillance video" as a category. It typically ranges from 1 to 30 FPS depending on the characteristics of the monitored scene, and there's an inverse relationship between how fast objects in the scene move and how low a frame rate still looks acceptable. There are industry guidelines for this:

- Casino tables: 30 FPS
- Cash counting / bank tellers: 12-15 FPS
- Vehicular traffic: 15 FPS
- Pedestrian traffic: 5 FPS
- Parking lots, overview scenes: 1-3 FPS
- Low-activity settings: 1 FPS

And just like resolution, recording frame rate and playback frame rate aren't necessarily the same number. Playback is bound by the display system, standard being 29.97 FPS for NTSC and 25 FPS for PAL, regardless of what rate the footage was actually captured at.

## Personal Camera Videos

If a surveillance camera doesn't catch an event, there's a good chance somebody's phone did. Camera phones, camcorders, and standalone digital cameras make up another major source of digital video evidence, and they come with a much wider range of recording preferences and user-dependent settings than surveillance footage does, because an individual is actively choosing how to shoot.

Camera phones generally carry a smaller sensor and historically a lower typical frame rate than dedicated camcorders, though that gap has narrowed. Phones can now offer anything from VGA up through 720p, 1080p, and 4K (3840x2160), with frame rates as high as 120 or 240 FPS for slow-motion capture. Standalone camcorders typically record at 30 FPS by default, with an option to step up to 120 FPS or higher. Standard HD resolutions for camcorders are 720p, 1080i, and 1080p, while ultra HD camcorders record 4K at 24 or 30 FPS. Digital cameras cover a notably wide range, from as low as 256x256 (largely obsolete now) up to full 1080p HD, with typical frame rates spanning 5-7, 12, 24, 25, 30, 50, and 60 FPS.

Storage media varies by device type too: most standalone cameras use SD cards, a few use CompactFlash or Microdrives, and camcorders typically record onto Digital 8, Mini DV, DVD/Blu-ray discs, hard disk drives, or flash memory.

Lighting performance is a genuine forensic variable. Camera phones generally offer an inferior video light compared to camcorders or dedicated capture devices, which shows up directly as weaker low-light performance. Phones with a Xenon flash tend to outperform those with an LED flash, and high-end phones with back-illuminated sensors handle low light meaningfully better than older sensor designs.

User controls have also become increasingly granular across all three device types: focus, white balance/exposure, ISO, zoom, frame rate, storage resolution, compression type. That's a lot of user-adjustable variables standing between "what the scene actually looked like" and "what got recorded," which is worth keeping in mind when evaluating how representative a given clip is.

## Dashcam and In-Car Video

Police in-car video (ICV) systems are, functionally, CCTV: a dash-mounted camera paired with a wireless mic worn by the officer. Consumer dashcams work on the same principle, an onboard camera continuously recording either the view through the windscreen (exterior) or the cabin (interior), also known by names like dashboard camera, car DVR, or car black box.

Older analog ICV systems recorded to VHS tape. Modern digital systems record HD video (720p and 1080p) at 15, 24, or 30 FPS, storing compressed video with synchronized audio on hard disks or solid-state drives. And dashcams have moved well past law enforcement use, they're now a mainstream consumer electronic product in their own right.

## Sousveillance Videos

Sousveillance is the recording of an activity by a participant in that activity, typically through small wearable or portable personal technology. The term is a deliberate linguistic inversion: "surveillance" comes from the French sur (over) and veiller (watch), the eye-in-the-sky watching from above. "Sousveillance," coined by Canadian researcher and inventor Steve Mann, uses the contrasting French sous (below) instead, bringing the camera down to human level, either physically (mounted on a person rather than a building) or hierarchically (an ordinary participant doing the watching, rather than an authority or institution).

![Illustration contrasting a fixed surveillance camera mounted above a street with a handheld sousveillance camera at street level](screenshots/fig-11-surveillance-vs-sousveillance.png)

That distinction, above versus at human level, ends up mattering forensically. Sousveillance footage carries a first-person, participant perspective that fixed surveillance cameras structurally can't capture, but it also inherits all the user-dependent variability of personal camera video discussed above.

## Bodycams

Bodycams, or body worn cameras, are small cameras worn on the body, predominantly by law enforcement, to record arrests and other public interactions or to gather evidence at crime scenes. What makes them notable forensically is placement: mounted on the front of a shirt or on the head or shoulder, a bodycam provides a genuine first-person perspective along with a relatively complete, continuous chain of evidence for an interaction.

Body worn video (BWV) is itself a form of closed-circuit television. The first generation of modern police bodycams was introduced around 2005 in the UK, and the current generation is substantially lighter and smaller than those early experiments. Modern bodycams offer 640x480, 848x480, 720p, and 1080p resolutions at 30 or 60 FPS.

## Hidden and Spy Cameras

A hidden or spy camera is a still or video camera used to record people without their knowledge, either because it's not visible to the subject or because it's disguised as another object entirely. Use cases range from household surveillance (nanny cams) to commercial or industrial security. Modern spy cameras record at 320x240, 720x480, 1280x720, 1280x960, or 1920x1080, at 25 or 30 FPS.

They can be wired or wireless. A wired hidden camera connects by cable directly to a viewing or recording device, a TV, VCR, DVR, memory card, or other storage medium. A wireless hidden camera transmits its signal to a receiver within a limited radius instead, where it can be viewed or recorded remotely.

One practical note that applies across handheld devices, wearables, and dashcams alike: footage from all of them is prone to jitter, a byproduct of the shaky physical movement of whoever (or whatever vehicle) is carrying the camera. That jitter doesn't show up in footage from cameras mounted on solid, motionless surfaces, which makes its presence or absence a quick, informal signal about how a piece of footage was likely captured.

## Categories Based on the Type of Captured Scene

The second axis of categorization doesn't care what recorded the video, it cares what the video shows.

**Static-scene versus dynamic-scene videos** depend on whether the recording device itself was moving. A stationary camera produces a static-scene video; a camera that pans or zooms produces a dynamic-scene video.

**Indoor-scene versus outdoor-scene videos** differ in the characteristics of their visual content: lighting conditions (natural versus artificial), illumination and exposure variation, and scene complexity, meaning how many objects are in motion and how much they're moving. A busy intersection and the inside of an ATM vestibule are about as different as "video" gets along this axis. Outdoor-scene videos in particular show the effects of environmental conditions in a way indoor-scene videos mostly don't: a sunny day, a rainy or foggy day, and a day with thunderstorms and lightning all produce visually distinct footage from the same outdoor camera, while an indoor camera stays largely unaffected by any of it. The position of the sun relative to an outdoor camera's placement adds another layer on top of that, through shadows, object occlusion, and exposure shifts.

**Day-time versus night-time videos** differ primarily because of lighting. Day-time footage is visually clearer thanks to better illumination; night-time footage loses visual information to insufficient ambient light.

**RGB, grayscale, and infrared videos** is where the category list gets genuinely interesting for low-light and night work specifically. For enhanced night vision, infrared cameras are an option alongside standard RGB or grayscale cameras. Rather than capturing visible light, an infrared camera detects infrared energy, heat, and converts it into an electronic signal that gets processed into a thermal image.

![Two infrared thermal camera examples: a roadside scene with a person at a vehicle wheel, and a van with two people standing beside it](screenshots/fig-12-infrared-thermal-examples.png)

The same scene captured with an RGB camera versus an infrared camera looks like two completely different pieces of evidence. The RGB version shows color, texture, identifiable clothing and detail under normal lighting. The infrared version strips all of that away and shows heat signatures instead, useful specifically because it doesn't depend on ambient light at all.

![The same indoor scene captured with an RGB camera versus an infrared camera, showing the same two people as color detail versus heat signatures](screenshots/fig-13-rgb-vs-infrared-comparison.png)

## Where This Series Goes From Here

With the vocabulary, the quality fundamentals, and now the camera/scene taxonomy all in place, the series has what it needs to move into the actual forensic techniques: source camera identification, tamper detection, and the artifacts specific to each of these video categories.

---

**Awais Ahmed**
[Website](https://awaisahmed.dev/) · [GitHub](https://github.com/awais-sec) · [LinkedIn](https://www.linkedin.com/in/awais-sec/)
