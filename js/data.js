/* =====================================================================
   PORTFOLIO DATA — edit this file to update the whole site.
   No build step: save, commit, push, and GitHub Pages updates.
   ===================================================================== */

const PROFILE = {
  name: "Raunak",                       // ← your display name
  handle: "RaunakProjectRepose",
  role: "Game Developer",
  tagline: "Gameplay programmer building worlds in Unity (C#) and Unreal Engine 5 (C++), with a 3D art toolkit in Blender.",
  location: "Gurugram, India · On-site in Delhi NCR or relocating (India & abroad)",
  available: true,                       // shows the "Open to opportunities" badge
  availability: "Available from June 2027", // shown in the hero badge and the contact section
  email: "",                             // e.g. "you@example.com" (leave empty to hide)
  links: {
    github: "https://github.com/RaunakProjectRepose",
    linkedin: "https://www.linkedin.com/in/raunak-80b45734a",
    itch: "",                            // e.g. "https://you.itch.io"
    artstation: "",                      // e.g. "https://www.artstation.com/you"
    youtube: ""
  },
  /* Résumés: one card per "build" in the Résumé section. */
  resume: [
    { engine: "Unity", label: "Unity build", role: "Gameplay Programmer · Unity (C#)",
      lead: "Opens with Project Wanderer, my original Unity 6 survival-crafting game, then five Unity and four Unreal Engine 5 C++ course projects.",
      file: "assets/resume/Raunak_Gameplay_Programmer_CV_Unity.pdf" },
    { engine: "Unreal", label: "Unreal build", role: "Gameplay Programmer · Unreal Engine 5 (C++)",
      lead: "Opens with the UE5 C++ work: a pawn class hierarchy, GameMode and GameInstance flow, and Behavior Tree AI, then Project Wanderer.",
      file: "assets/resume/Raunak_Gameplay_Programmer_CV_Unreal_CPP.pdf" }
  ],
  about: [
    "I'm a game developer who loves turning mechanics into moments. I've shipped nine projects across Unity and Unreal Engine 5, from 2D platformers and arcade shooters to a first-person arena shooter, a procedural endless runner and a systems-heavy survival game.",
    "My focus is gameplay programming: player controllers, enemy AI, combat, procedural generation, save systems and UI. I also model and texture my own assets in Blender, so I can take an idea from blockout to playable.",
    "I study Computer Science & Engineering (Data Science) at Amity University Uttar Pradesh, graduating in 2027, and I have won 1st place at Construct-a-thon, the university's game development competition, three years running."
  ]
};

/* Engine/genre tags drive the filter buttons. */
const GAMES = [
  {
    id: "project-wanderer",
    title: "Project Wanderer",
    engine: "Unity",
    dim: "3D",
    genre: "Survival · Crafting",
    year: "2026",
    featured: true,
    original: true,
    cover: "assets/covers/project-wanderer.svg",
    accent: "#7dffb3",
    blurb: "A stylized survival sandbox with resource gathering, crafting, storage, a day/night cycle and seed-based procedural world generation.",
    features: [
      "Seed-based procedural resource spawning with ground alignment and spacing validation",
      "Recipe-driven crafting with ScriptableObject items, tools and placeables",
      "Inventory + hotbar with stacking, tool durability and break mechanics",
      "Placeable storage chests with shift-click transfers",
      "JSON save/load for inventory, durability, chests and world time",
      "Dynamic day/night cycle with moving sun, sunrise/sunset lighting and in-game clock"
    ],
    tech: ["Unity 6", "C#", "ScriptableObjects", "JSON Serialization", "Input System", "TextMesh Pro"],
    repo: "https://github.com/RaunakProjectRepose/Project-Wanderer",
    play: "", video: "", screenshots: ["assets/screenshots/wanderer/world.jpg", "assets/screenshots/wanderer/chest-ui.jpg", "assets/screenshots/wanderer/seeds.jpg"],
    shotsNote: "Renders made in Blender for this page, not in-game captures. The trees, rocks, iron veins and bushes stand exactly where the project's WorldGenerator places them (its code re-run with Unity's Random: seed 12345 in the first two images, three seeds side by side in the third), and the sun angle follows its DayNightController (07:00 in the first two, 10:00 in the third). The low-poly models, grass, camp and lighting are stylised. The inventory, chest and hotbar overlay is laid out from the UI prefabs and scripts (5-column slot grids, the \"7 / 20\" chest capacity, durability shown green, yellow or red); item names stand in for icons, which the project doesn't have yet."
  },
  {
    id: "royalrun",
    title: "Royal Run",
    engine: "Unity", dim: "3D",
    genre: "Endless Runner",
    year: "2026",
    cover: "assets/covers/royalrun.svg",
    accent: "#ffcf4d",
    blurb: "A 3D endless runner built on chunk-based procedural level generation, with timed survival, speed boosts and checkpoints.",
    features: [
      "Chunk-based procedural level generator that streams track ahead of the player",
      "Randomised obstacle spawning with cleanup to keep memory flat",
      "Checkpoints that extend the survival timer",
      "Apple pickups that boost speed; coins that feed the score",
      "Dynamic camera that reacts to speed changes"
    ],
    tech: ["Unity", "C#", "Procedural Generation", "Cinemachine"],
    repo: "https://github.com/RaunakProjectRepose/RoyalRun-ProceduralRunner",
    play: "", video: "", screenshots: ["assets/screenshots/royalrun/1.jpg", "assets/screenshots/royalrun/2.jpg", "assets/screenshots/royalrun/3.jpg"],
    shotsNote: "Rendered in Blender from the project's prefabs, materials, skybox and post-processing settings. The track is laid out by re-running the level generator's chunk and pickup rules; the King's run pose is set by hand."
  },
  {
    id: "sharpshooter",
    title: "SharpShooter",
    engine: "Unity", dim: "3D",
    genre: "FPS · Arena",
    year: "2026",
    cover: "assets/covers/sharpshooter.svg",
    accent: "#ff5a5a",
    blurb: "A first-person arena shooter: survive waves of self-destructing robots and tracking turrets with a pistol, machine gun and sniper.",
    features: [
      "Three weapons defined as ScriptableObjects (pistol, machine gun, zoomable sniper)",
      "Weapon & ammo pickups with active-weapon swapping",
      "Spawn gates that pour robot enemies into the arena",
      "Chasing robots that self-destruct near the player",
      "Turrets that continuously track and fire projectiles at the player",
      "Enemy counter, ammo HUD, win and game-over states"
    ],
    tech: ["Unity", "C#", "ScriptableObjects", "Starter Assets FPS", "Particle FX"],
    repo: "https://github.com/RaunakProjectRepose/SharpShooter-Prototype",
    play: "", video: "", screenshots: ["assets/screenshots/sharpshooter/1.jpg", "assets/screenshots/sharpshooter/2.jpg", "assets/screenshots/sharpshooter/3.jpg"],
    shotsNote: "Rendered in Blender from the project's own level, meshes, materials and lights. Robots and weapons placed from the project's prefabs."
  },
  {
    id: "galaxystrike",
    title: "Galaxy Strike",
    engine: "Unity", dim: "3D",
    genre: "Rail Shooter",
    year: "2026",
    cover: "assets/covers/galaxystrike.svg",
    accent: "#4dd8ff",
    blurb: "A cinematic on-rails space shooter where Unity Timeline choreographs the flight path, enemy encounters and dialogue.",
    features: [
      "Timeline-driven flight path and scripted enemy encounters",
      "Player ship movement with clamped screen bounds and roll/pitch feel",
      "Laser weapons, enemy hit points and explosions",
      "Timed dialogue lines delivered during the run",
      "Persistent music player and scoreboard",
      "Collision handling with crash and level reload"
    ],
    tech: ["Unity", "C#", "Timeline", "URP", "Particle Systems"],
    repo: "https://github.com/RaunakProjectRepose/GalaxyStrike-TimelineShooter",
    play: "", video: "", screenshots: ["assets/screenshots/galaxystrike/1.jpg", "assets/screenshots/galaxystrike/2.jpg", "assets/screenshots/galaxystrike/3.jpg"],
    shotsNote: "Rendered in Blender from the project's terrain data, painted trees, skybox and fog. Each camera sits on the player's recorded flight path from the Master Timeline; the ship is placed within its steering range."
  },
  {
    id: "starblaster",
    title: "Star Blaster",
    engine: "Unity", dim: "2D",
    genre: "Arcade Shooter",
    year: "2026",
    cover: "assets/covers/starblaster.svg",
    accent: "#c38bff",
    blurb: "A retro vertical space shooter with ScriptableObject wave configs, path-following enemies and full arcade loop.",
    features: [
      "Wave system authored with ScriptableObjects (path, enemy types, spawn timing)",
      "Path-following enemy AI along waypoint routes",
      "Player & AI shooters sharing a reusable firing component",
      "Health, damage dealer and camera shake on hit",
      "Scrolling parallax background",
      "Main menu, score keeper and game-over flow with audio manager"
    ],
    tech: ["Unity", "C#", "ScriptableObjects", "URP 2D", "Input System"],
    repo: "https://github.com/RaunakProjectRepose/StarBlaster-ArcadeShooter",
    play: "", video: "",
    screenshots: ["assets/screenshots/starblaster/card.jpg", "assets/screenshots/starblaster/1.jpg", "assets/screenshots/starblaster/2.jpg", "assets/screenshots/starblaster/3.jpg", "assets/screenshots/starblaster/vertical-1.jpg"],
    thumb: "assets/screenshots/starblaster/card.jpg",
    shotsNote: "Composed from the project's own sprites, enemy prefabs and wave path data. The first image is a landscape cover made from the same sprites; the others show the portrait game view."
  },
  {
    id: "tilevania",
    title: "TileVania Extended",
    engine: "Unity", dim: "2D",
    genre: "Platformer",
    year: "2026",
    cover: "assets/covers/tilevania.svg",
    accent: "#ff8ad8",
    blurb: "A 2D action platformer across three tilemap levels, with ladder climbing, shooting, two enemy types and coin scoring.",
    features: [
      "Responsive run, jump and ladder-climb controller",
      "Projectile combat against slow and fast enemy variants",
      "Standard (+100) and big (+250) coins with live score",
      "Three handcrafted tilemap levels with exit portals",
      "Scene persistence so collected items stay collected",
      "Cinemachine state-driven camera with zoom"
    ],
    tech: ["Unity", "C#", "Tilemap", "Cinemachine", "Animator"],
    repo: "https://github.com/RaunakProjectRepose/TileVania-Extended",
    play: "", video: "",
    screenshots: ["assets/screenshots/tilevania/1.jpg", "assets/screenshots/tilevania/2.jpg", "assets/screenshots/tilevania/3.jpg", "assets/screenshots/tilevania/4.jpg",
                  "assets/screenshots/tilevania/map-level1.jpg", "assets/screenshots/tilevania/map-level2.jpg", "assets/screenshots/tilevania/map-level3.jpg"],
    shotsNote: "Rendered directly from the project's scene and tilemap data. Last three images are full maps of Levels 1–3."
  },
  {
    id: "shooter-sam",
    title: "Shooter Sam",
    engine: "Unreal", dim: "3D",
    genre: "Third-Person Shooter",
    year: "2026",
    cover: "assets/covers/shooter-sam.svg",
    accent: "#ff9248",
    blurb: "A third-person shooter in Unreal Engine 5 with C++ weapons, AI-driven enemies and Animation Blueprints.",
    features: [
      "Third-person character, player controller and game mode written in C++",
      "Gun actor with line-trace (hitscan) firing, muzzle flash and impact effects",
      "Enemy AI controller driven by a Behavior Tree and Blackboard",
      "Custom C++ BT nodes: PlayerLocation / PlayerLocationIfSeen services, Shoot task, ClearBlackboardValue task",
      "Animation Blueprint for locomotion and aiming",
      "C++-backed HUD widget"
    ],
    tech: ["Unreal Engine 5", "C++", "Behavior Trees", "Animation Blueprints", "UMG"],
    repo: "https://github.com/RaunakProjectRepose/Shooter-Sam",
    play: "", video: "", screenshots: ["assets/screenshots/shooter-sam/keyart.jpg"],
    shotsNote: "Key art made in Blender for this page, not an in-game screenshot: the game's map and its marketplace character and rifle assets aren't in the repo. It is styled after how this course project usually looks (a sci-fi station, an armoured player firing a hitscan rifle at AI enemies), using original procedural models."
  },
  {
    id: "battle-blaster",
    title: "Battle Blaster",
    engine: "Unreal", dim: "3D",
    genre: "Tank Combat",
    year: "2026",
    cover: "assets/covers/battle-blaster.svg",
    accent: "#ffb347",
    blurb: "A tank combat game in Unreal Engine 5 / C++: drive, aim the turret and destroy enemy towers before they destroy you.",
    features: [
      "BasePawn C++ class shared by the player Tank and enemy Towers",
      "Tank movement and mouse-aimed turret rotation",
      "Projectile actors with hit events and damage",
      "Reusable Health component handling damage and death",
      "Towers that detect the tank in range and fire on a timer",
      "Game mode + GameInstance for win/lose flow and level progression, with on-screen message widget"
    ],
    tech: ["Unreal Engine 5", "C++", "Enhanced Input", "UMG"],
    repo: "https://github.com/RaunakProjectRepose/Battle-Blaster",
    play: "", video: "", screenshots: ["assets/screenshots/battle-blaster/1.jpg", "assets/screenshots/battle-blaster/2.jpg", "assets/screenshots/battle-blaster/3.jpg", "assets/screenshots/battle-blaster/4.jpg"],
    shotsNote: "Rendered in Blender from the project's own levels, Blueprints, meshes and textures, read out of the Unreal .umap/.uasset files. The tank sits at the level's PlayerStart (moved by hand in the close-up) with tower turrets aimed at it as in play. The gameplay view uses the tank's own spring-arm camera."
  },
  {
    id: "obstacle-assault",
    title: "Obstacle Assault",
    engine: "Unreal", dim: "3D",
    genre: "3D Platformer",
    year: "2026",
    cover: "assets/covers/obstacle-assault.svg",
    accent: "#6fe3ff",
    blurb: "My first Unreal Engine 5 C++ project: a 3D obstacle course of moving and rotating platforms.",
    features: [
      "Moving platforms driven by configurable C++ velocity and distance",
      "Rotating obstacles exposed to the editor via UPROPERTY",
      "Obstacle course level design and playtesting",
      "Foundations of Actors, Components and the UE C++ workflow"
    ],
    tech: ["Unreal Engine 5", "C++", "Level Design"],
    repo: "https://github.com/RaunakProjectRepose/Obstacle-Assault",
    play: "", video: "", screenshots: ["assets/screenshots/obstacle-assault/keyart.jpg"],
    shotsNote: "Key art made in Blender for this page, not an in-game screenshot: the repo holds the C++ source but no level. It is styled after how this course project usually looks (floating islands, glowing cube obstacles, spinning disks), and the cubes and disks move like the project's MovingPlatform code: a set velocity that reverses after MoveDistance, and a fixed RotationVelocity."
  }
];

/* Blender / 3D art. Put renders in assets/art/: `image` is the card, `full` the full-size render. */
const ART = [
  { title: "Low-Poly Valley",   note: "Blender · Low-poly modelling & lighting", image: "assets/art/lowpoly-card.jpg", full: "assets/art/lowpoly.jpg" },
  { title: "Treasure Props",    note: "Blender · Procedural materials & wear",   image: "assets/art/props-card.jpg",   full: "assets/art/props.jpg" },
  { title: "Stone Golem",       note: "Blender · Character & shading",           image: "assets/art/golem-card.jpg",   full: "assets/art/golem.jpg" },
  { title: "Late-Night Dev Desk", note: "Blender · Cycles lighting & set dressing", image: "assets/art/desk-card.jpg",  full: "assets/art/desk.jpg" }
];

/* Achievements, shown as "achievement unlocked" cards. icon: trophy | medal | pad | bolt | flag | tool */
const ACHIEVEMENTS = [
  { icon: "trophy", tier: "gold", times: 3, title: "1st Place · Construct-a-thon", detail: "University game development competition, won three years in a row.", when: "2024 · 2025 · 2026" },
  { icon: "medal", tier: "silver", title: "2nd Place · Script to Console", detail: "Team game development competition.", when: "Feb 2025" },
  { icon: "pad", tier: "event", title: "Techkriti 2026 · IIT Kanpur", detail: "Competed in the tech festival's game development event.", when: "2026" },
  { icon: "bolt", tier: "event", title: "Hackathons", detail: "Smart India Hackathon 2025, CyberCup 5.0 and Pixel Rush (Microsoft Tech Community).", when: "" },
  { icon: "flag", tier: "lead", title: "Leadership", detail: "Finance Head, AMIMUN 2026 · Student Advisor, AMIMUN 2027 · Class Representative for two years.", when: "" },
  { icon: "tool", tier: "event", title: "Game Development Workshop · IIT Delhi", detail: "Attended the hands-on workshop.", when: "" }
];

const SKILLS = [
  { group: "Engines", items: ["Unity 6", "Unreal Engine 5", "Blender 4"] },
  { group: "Languages", items: ["C#", "C++", "Python", "HTML / CSS / JS"] },
  { group: "Gameplay", items: ["Player controllers", "Enemy AI", "Combat & weapons", "Procedural generation", "Save / load", "Crafting & inventory"] },
  { group: "Tools & Pipeline", items: ["Timeline", "Cinemachine", "ScriptableObjects", "Behavior Trees", "Animation Blueprints", "Git & GitHub"] }
];

const COURSES = [
  { title: "Complete C# Unity 2D Game Development (Unity 6)", org: "GameDev.tv · Udemy", status: "Completed", projects: "TileVania, Star Blaster" },
  { title: "Complete C# Unity 3D Game Development (Unity 6)", org: "GameDev.tv · Udemy", status: "Completed", projects: "Galaxy Strike, SharpShooter, Royal Run" },
  { title: "Unreal Engine 5 C++ Game Development (UE 5.6)", org: "GameDev.tv · Udemy", status: "Completed", projects: "Obstacle Assault, Battle Blaster, Shooter Sam" },
  { title: "Complete Blender Creator: 3D Modelling (Blender 4.3)", org: "GameDev.tv · Udemy", status: "Completed", projects: "3D art & assets" },
  { title: "The AI Engineer Course 2026", org: "365 Careers · Udemy", status: "In progress", projects: "" }
];
