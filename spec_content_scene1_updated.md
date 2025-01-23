Playable ad specification template
---
Scene Title: Scene 2: Panning Comic Book
Version: 1.0
Author: Yolanda Wang
---

# Assets

- **bedside_lamp:** Initially invisible, when it appears, apply a yelloq glow effect.
  - Dimension: 75x119
  - Center Coordinate: (2964, 1108)
  - Scale: 3.02
  - Rotation: -1.71

- **closet_door:** Initially invisible.
  - Dimension: 156x554
  - Center Coordinate: (578, 872)
  - Scale: 1.9
  - Rotation: -40.39

- **nightstand:** Initially invisible.
  - Dimension: 313x343
  - Center Coordinate: (3470, 1794)
  - Scale: 1.93
  - Rotation: 0.29

- **nightstand_drawer:** Initially invisible.
  - Dimension: 146x126
  - Center Coordinate: (3380, 1804)
  - Scale: 104.32
  - Rotation: -152.04

- **scene_2_background:** Initially invisible.
  - Dimension: 1920x1080
  - Center Coordinate: (1928, 1086)
  - Scale: 1.92
  - Rotation: -0.0

- **pepper_spray:** Initially invisible.
  - Dimension: 560x602
  - Center Coordinate: (2342, 1169)
  - Scale: 1.9
  - Rotation: -0.39

- **pepper_spray_dialog:** Initially invisible.
  - Dimension: 669x293
  - Center Coordinate: (2527, 1762)
  - Scale: 1.71
  - Rotation: 0.56

- **use_button:** Initially invisible.
  - Dimension: 256x70
  - Center Coordinate: (2197, 1881)
  - Scale: 1.97
  - Rotation: 12.86

- **discard_button:** Initially invisible.
  - Dimension: 256x70
  - Center Coordinate: (2690, 1881)
  - Scale: 1.54
  - Rotation: -0.38


# Events and User Actions

## Event: Hero Jump
- **Trigger:** 
- **Preconditions:** 
  
  - User taps the screen
  
  - Hero is standing
  
  - Hero is not jumping
  
- **Responses:** 
  
  - Hero jumps
  
  - Play jump sound effect
  
  - Camera pans up
  


# Additional Notes
Make sure animations run smoothly at 60 FPS. The game should support both portrait and landscape orientations.