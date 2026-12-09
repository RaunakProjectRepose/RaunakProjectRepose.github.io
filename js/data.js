/* =====================================================================
   PORTFOLIO DATA — edit this file to update the whole site.
   No build step: save, commit, push, and GitHub Pages updates.
   ===================================================================== */

/* Text in {braces} is filled in from the data: {games} = number of GAMES, {courseGames} = number of GAMES with a `course`.
   index.html keeps a plain-text copy of a few of these lines (tagline, hero line, contact lead) for visitors without JavaScript,
   and its <head> has the title, description and share-card text: the README lists what to update by hand. */
const PROFILE = {
  name: "Raunak",                       // ← your display name
  handle: "RaunakProjectRepose",        // (not shown on the page)
  role: "Gameplay Programmer (Unity C# · Unreal Engine 5 C++)",   // used in the browser tab title
  tagline: "Gameplay programmer building worlds in Unity (C#) and Unreal Engine 5 (C++), with a 3D art toolkit in Blender.",
  typer: ["games", "worlds", "game systems", "enemy AI", "in Unity", "in Unreal", "in Blender"],   // "I build …" in the hero; keep each short (two lines at most on a phone)
  typerSpoken: "I build games, worlds, game systems and enemy AI in Unity and Unreal, and also work in Blender.",   // what screen readers hear instead of the typing words: keep it in step with `typer`
  badge: "Open to gameplay programmer roles",   // hero badge, followed by "· <month year>" from `availability`
  location: "Gurugram, India · On-site in Delhi NCR or relocating (India & abroad)",
  locationShort: "Gurugram, India · open to Delhi NCR or relocation",   // hero logistics line
  education: "B.Tech CSE (Data Science), Amity University · graduating 2027",
  seeking: "Full-time",                  // shown in the hero logistics line, before the availability date
  available: true,                       // false hides the hero badge
  availability: "Available from June 2027", // shown in the hero badge and the contact section (keep the "Available from …" wording)
  contactLead: "Looking for a full-time junior gameplay programmer role (Unity or Unreal) from June 2027. Also up for game jams and collaborations.",
  email: "",                             // e.g. "you@example.com" (leave empty to hide)
  contactNote: "Email and phone are at the top of either CV.",   // shown in Contact and Résumé while email stays off the page
  links: {
    github: "https://github.com/RaunakProjectRepose",
    linkedin: "https://www.linkedin.com/in/raunak-80b45734a",
    itch: "",                            // e.g. "https://you.itch.io"
    artstation: "",                      // e.g. "https://www.artstation.com/you"
    youtube: ""
  },
  /* Résumés: one card per "build" in the Résumé section. `short` labels the CV buttons in the hero, contact and project modals.
     `size` (optional) is shown on the Résumé card's View button: update it by hand when the PDF changes. */
  resume: [
    { engine: "Unity", label: "Unity (C#) CV", short: "Unity CV", bestFor: "Best for Unity / C# roles", role: "Gameplay Programmer · Unity (C#)",
      lead: "Opens with Project Wanderer, my original Unity 6 survival-crafting game, then nine GameDev.tv course projects: five Unity and four Unreal Engine 5 C++ ({courseGames} of them are on this site).",
      file: "assets/resume/Raunak_Gameplay_Programmer_CV_Unity.pdf", size: "49 KB" },
    { engine: "Unreal", label: "Unreal Engine 5 (C++) CV", short: "Unreal C++ CV", bestFor: "Best for Unreal Engine / C++ roles", role: "Gameplay Programmer · Unreal Engine 5 (C++)",
      lead: "Opens with the Unreal Engine 5 C++ course projects, Battle Blaster and Shooter Sam (a pawn class hierarchy, GameMode and GameInstance flow, Behavior Tree AI), then Project Wanderer.",
      file: "assets/resume/Raunak_Gameplay_Programmer_CV_Unreal_CPP.pdf", size: "49 KB" }
  ],
  about: [
    "I’m a gameplay programmer working in Unity (C#) and Unreal Engine 5 (C++). This site shows Project Wanderer, my own Unity 6 survival-crafting game, and {courseGames} of the nine projects I built in GameDev.tv’s Unity and Unreal Engine 5 C++ courses. They range from 2D platformers and arcade shooters to a first-person arena shooter, a procedural endless runner and a third-person shooter with Behavior Tree AI.",
    "Wanderer is where I’ve gone deepest: a seeded world generator, ScriptableObject items, tools and recipes, and a JSON save system that rebuilds items by name, written up day by day in an 18-day dev log. In the Unreal course I wrote a C++ pawn hierarchy with a shared health component, and enemy AI with custom C++ Behavior Tree nodes. I also model and texture my own assets in Blender, so I can take an idea from blockout to playable.",
    "I study Computer Science & Engineering (Data Science) at Amity University Uttar Pradesh, graduating in 2027, and I have won 1st place at Construct-a-thon, a university game development competition, three years running."
  ]
};

/* Games. Order = order of the cards in the grid; the first game with `featured: true` sits above it instead.
   Copy an existing entry to add a project. The README has the full field table.
   Required: id (also the share link …/#game/<id>, so don't rename it once shared), title, engine ("Unity" | "Unreal").
   Expected: dim ("2D" | "3D"), genre, blurb, repo (leave repo "" if the source isn't public: its Source links are hidden).
             engine and dim drive the filter buttons.
   Lists (leave out or [] if empty): features, tech, code, deepDive, screenshots.
   Optional:
   - featured / original: true for the big card on top / for your own (non-course) projects
   - course:    the exact COURSES title it was built in; the badge and the course's "Built:" line come from it
   - version:   exact engine version, from ProjectSettings/ProjectVersion.txt or the .uproject EngineAssociation;
                the card's engine tag ("UNITY 6 · C#", "UE 5.6 · C++") is built from it
   - accent:    the project window's colour (cards use the engine colours); cover: drawn SVG shown when there are no images
   - focus:     the part of the card image the featured project's wide banner keeps (CSS object-position, e.g. "50% 75%")
   - scope, deepDive [{ title, file, text }], devlog { href, days, arc }: extra depth in the modal
   - mediaKind: how the images were made, shown on the card image and in every image's alt text
   - screenshots: { src, alt } per image. `alt` says what the image shows (screen readers read it; keep it to what is really
                in the picture); the page adds "(<mediaKind>)" after it, so it always says how the image was made.
                An image made a different way adds its own kind: { src, alt, kind: "In-game capture" }. A plain path also works.
   - thumb:     a different image for the card (defaults to the first screenshot); shotsNote: caption above the images
   - code:      [label, path in the repo] key files, linked at github.com/<repo>/blob/main/<path>
   - codeNote:  one line about what in the repo is mine and what isn't
   - play / playKind ("web" | "download"), video (YouTube link or an .mp4/.webm path)
   - year:      not shown on the page */
const GAMES = [
  {
    id: "project-wanderer",
    title: "Project Wanderer",
    engine: "Unity",
    dim: "3D",
    genre: "Survival · Crafting",
    year: "2025 – 2026",
    featured: true,
    original: true,
    version: "Unity 6000.3.13f1",
    cover: "assets/covers/project-wanderer.svg",
    accent: "#7dffb3",
    focus: "50% 75%",                    // the wide featured banner keeps the campfire, chest and log in front
    blurb: "A stylized survival sandbox with resource gathering, crafting, storage, a day/night cycle and seed-based procedural world generation.",
    scope: "18 logged days of development · 39 C# scripts (about 2,300 lines)",
    features: [
      "Seeded WorldGenerator: Random.InitState(seed), raycast ground placement with per-prefab offsets, minimum-distance rejection and random yaw",
      "Recipe-driven crafting on ScriptableObject items, tools and placeables, with Stone → Iron tool tiers",
      "JSON save/load (JsonUtility) for inventory, tool durability, chest contents and world time",
      "IInteractable raycast interaction: tool-type damage on resource nodes, which respawn on a coroutine timer",
      "Inventory and hotbar with stacking, tool durability and breakage",
      "Placeable storage chests with a placement preview and shift-click transfers",
      "Dynamic day/night cycle with moving sun, sunrise/sunset lighting and in-game clock",
      "Game feel: pitch-varied hit sounds through a singleton AudioManager, floating pickup text and notifications"
    ],
    /* "Under the hood": design notes taken from the code and the dev log. */
    deepDive: [
      { title: "Saving ScriptableObject items", file: "Assets/Scripts/SaveSystem/ItemDatabase.cs",
        text: "Items are saved by name, not by asset reference. SaveSystem writes item names, quantities, tool durabilities and the clock time to persistentDataPath with JsonUtility; Inventory.LoadInventory rebuilds each slot through ItemDatabase.GetItemByName (dev log, Day 11: “Created ItemDatabase for item reconstruction”)." },
      { title: "Repeatable world generation", file: "Assets/Scripts/World/WorldGenerator.cs",
        text: "Random.InitState(seed) plus a fixed spawn order (trees, rocks, iron, bushes) gives the same world for the same seed. Each candidate spot is raycast down from 50 m onto the terrain, lifted by a per-prefab offset, and rejected if it lands within minimumDistance (7 m in the scene) of anything already placed (dev log, Day 17: “Fixed spawning inside terrain”)." },
      { title: "Gathering without re-instantiating", file: "Assets/Scripts/World/ResourceNode.cs",
        text: "A camera-forward raycast finds an IInteractable. ResourceNode applies the tool’s damage only when the tool type matches (axe on trees, pickaxe on rock and iron) and 1 damage otherwise; when a node is used up it hides its renderer and collider and restores itself after a coroutine wait instead of being destroyed." },
      { title: "Known limits (from the code)", file: "Assets/Scripts/SaveSystem/SaveSystem.cs",
        text: "Every chest shares one chest.json, and placed chests’ positions aren’t saved yet. Spots that fail the spacing check aren’t retried, so the counts are upper bounds: seed 12345 keeps 61 of 135 attempts. The README’s next steps include a weather system, character progression and expanded world generation." }
    ],
    devlog: { href: "https://github.com/RaunakProjectRepose/Project-Wanderer/blob/main/Assets/Doumentation/DevLog.txt", days: 18,
      arc: "Day 1 raycast interaction → 3 crafting → 5 tool durability → 9 chests → 11 save system → 14 day/night → 16–18 world generation and seeds" },
    code: [["WorldGenerator.cs", "Assets/Scripts/World/WorldGenerator.cs"], ["SaveSystem.cs", "Assets/Scripts/SaveSystem/SaveSystem.cs"],
           ["Inventory.cs", "Assets/Scripts/Inventory/Inventory.cs"], ["ItemDatabase.cs", "Assets/Scripts/SaveSystem/ItemDatabase.cs"],
           ["ResourceNode.cs", "Assets/Scripts/World/ResourceNode.cs"], ["CraftingManager.cs", "Assets/Scripts/Crafting/CraftingManager.cs"]],
    tech: ["Unity 6", "C#", "ScriptableObjects", "JSON Serialization", "Input System", "TextMesh Pro"],
    repo: "https://github.com/RaunakProjectRepose/Project-Wanderer",
    mediaKind: "Blender render · not in-game",
    play: "", video: "", screenshots: [
      { src: "assets/screenshots/wanderer/world.jpg", alt: "Seed 12345 at sunrise: low-poly trees, rocks and bushes on grassland below mountains, with a chest, a campfire and a log in front" },
      { src: "assets/screenshots/wanderer/chest-ui.jpg", alt: "The inventory, chest and hotbar overlay above an open chest by a campfire, filled with sample items. Inventory: Wood 23, Stone 14, Fiber 9, Iron Ore 4, Chest 1, Campfire 1. Chest, 7 / 20: Wood 99, Wood 61, Stone 99, Stone 37, Iron Ore 26, Fiber 48, Campfire 2. Hotbar durability: Hand 25/25, Stone Axe 9/25, Stone Pickaxe 4/25, Iron Axe 46/50 (selected), Iron Pickaxe 31/50" },
      { src: "assets/screenshots/wanderer/seeds.jpg", alt: "Chart, One world generator, three seeds: WorldGenerator.cs re-run with Unity’s Random tries 50 trees, 30 rocks, 15 iron veins and 40 bushes in a 100 × 100 m area and keeps a spot only if it is at least 7 m from everything placed before. Seed 12345 (scene default): 61 placed, 32 trees, 11 rocks, 5 iron, 13 bushes. Seed 2024: 67 placed, 35 trees, 13 rocks, 7 iron, 12 bushes. Seed 777: 69 placed, 41 trees, 12 rocks, 6 iron, 10 bushes. Same camera and 10:00 light for all three" }],
    shotsNote: "Renders made in Blender for this page, not in-game captures. The trees, rocks, iron veins and bushes stand exactly where the project’s WorldGenerator places them (its code re-run with Unity’s Random: seed 12345 in the first two images, three seeds side by side in the third), and the sun angle follows its DayNightController (07:00 in the first two, 10:00 in the third). The low-poly models, grass, campfire and lighting were made in Blender for this page: in the project the trees, rocks, iron veins, bushes and chest are still placeholder cubes, and the campfire is a craftable item rather than a placed object. The inventory, chest and hotbar overlay is laid out from the UI prefabs and scripts (5-column slot grids, the “7 / 20” chest capacity, durability shown green, yellow or red); item names stand in for icons, which the project doesn’t have yet. The item counts and durabilities are sample values chosen for the picture, not a saved game."
  },
  {
    id: "sharpshooter",
    title: "SharpShooter",
    engine: "Unity", dim: "3D",
    genre: "FPS · Arena",
    year: "2026",
    course: "Complete C# Unity 3D Game Development (Unity 6)",
    version: "Unity 6000.3.13f1",
    cover: "assets/covers/sharpshooter.svg",
    accent: "#ff5a5a",
    blurb: "A first-person arena shooter: survive robots that chase you down and turrets that track you, with a pistol, machine gun and sniper.",
    scope: "14 C# scripts (about 500 lines) · first-person controller from Unity’s Starter Assets",
    features: [
      "Three weapons defined as WeaponSO ScriptableObjects (pistol, machine gun, zoomable sniper)",
      "Weapon and ammo pickups with active-weapon swapping",
      "Spawn gates that pour robot enemies into the arena",
      "Robots that chase the player with a NavMeshAgent",
      "Turrets that track the player and fire projectiles on a coroutine timer",
      "Enemy counter, ammo HUD, win and game-over states"
    ],
    code: [["WeaponSO.cs", "Assets/Scripts/Player/WeaponSO.cs"], ["ActiveWeapon.cs", "Assets/Scripts/Player/ActiveWeapon.cs"], ["Turret.cs", "Assets/Scripts/Enemy/Turret.cs"]],
    tech: ["Unity 6", "C#", "ScriptableObjects", "NavMesh", "Starter Assets FPS", "Particle FX"],
    repo: "https://github.com/RaunakProjectRepose/SharpShooter-Prototype",
    mediaKind: "Blender render · not in-game",
    play: "", video: "", screenshots: [
      { src: "assets/screenshots/sharpshooter/1.jpg", alt: "First-person view, gun at the right edge: a glowing purple robot in a gray room lined with pipes and glowing green plants" },
      { src: "assets/screenshots/sharpshooter/2.jpg", alt: "A turret on top of a ramp in a dim room lit purple, with glowing green plants on the floor" },
      { src: "assets/screenshots/sharpshooter/3.jpg", alt: "A gray industrial hall: stacked pipes under a walkway, a turret on the walkway and white pipe arches above" }],
    shotsNote: "Rendered in Blender from the project’s own level, meshes, materials and lights. Robots and weapons placed from the project’s prefabs."
  },
  {
    id: "battle-blaster",
    title: "Battle Blaster",
    engine: "Unreal", dim: "3D",
    genre: "Tank Combat",
    year: "2026",
    course: "Unreal Engine 5 C++ Game Development (UE 5.6)",
    version: "Unreal Engine 5.6",
    cover: "assets/covers/battle-blaster.svg",
    accent: "#ffb347",
    blurb: "A tank combat game in Unreal Engine 5 C++: drive, aim the turret and destroy the enemy towers before they destroy you. Built on a pawn class hierarchy, a shared health component and GameMode/GameInstance level flow.",
    scope: "8 C++ classes (about 950 lines, headers included)",
    features: [
      "ABasePawn C++ base class shared by the player’s ATank and the enemy ATower pawns: turret aim eased with FMath::RInterpTo, projectile firing, destruction effects",
      "Tank driving through Enhanced Input (mapping context + Move/Turn/Fire bindings), with the turret aimed at GetHitResultUnderCursor",
      "AProjectile binds OnComponentHit and deals damage with UGameplayStatics::ApplyDamage, skipping its owner",
      "UHealth UActorComponent used by the tank and the towers: binds its owner’s OnTakeAnyDamage and reports deaths to the GameMode",
      "Towers check their range on a looping FTimerHandle and fire at the tank",
      "GameMode: “Get Ready!” → countdown → “Go!” on a looping timer with tank input held until Go, a tower count for the win check, then the GameInstance loads the next level or restarts",
      "UMG message widget (UScreenMessage, meta = (BindWidget)); Niagara particles, sounds and camera shake on hits and deaths"
    ],
    codeNote: "No engine-template code: every class in Source/ was written in this project, and its Blueprint children carry no gameplay graph logic, so the gameplay lives in C++.",
    code: [["BasePawn.h", "Source/BattleBlaster/BasePawn.h"], ["BasePawn.cpp", "Source/BattleBlaster/BasePawn.cpp"], ["Health.cpp", "Source/BattleBlaster/Health.cpp"],
           ["Projectile.cpp", "Source/BattleBlaster/Projectile.cpp"], ["BattleBlasterGameMode.cpp", "Source/BattleBlaster/BattleBlasterGameMode.cpp"],
           ["BattleBlasterGameInstance.cpp", "Source/BattleBlaster/BattleBlasterGameInstance.cpp"]],
    tech: ["Unreal Engine 5", "C++", "Actor Components", "GameMode + GameInstance", "Enhanced Input", "Niagara", "UMG"],
    repo: "https://github.com/RaunakProjectRepose/Battle-Blaster",
    mediaKind: "Blender render · not in-game",
    play: "", video: "", screenshots: [
      { src: "assets/screenshots/battle-blaster/1.jpg", alt: "Close-up of the orange tank on a gray grid floor, with blue enemy towers behind low walls" },
      { src: "assets/screenshots/battle-blaster/2.jpg", alt: "The tank seen from above and behind in an open corner of the walled arena" },
      { src: "assets/screenshots/battle-blaster/3.jpg", alt: "Angled overview of the level: a walled grid arena of low maze walls with blue towers spread across it" },
      { src: "assets/screenshots/battle-blaster/4.jpg", alt: "Top-down map of the level: maze walls, towers spread across the arena and the tank near the center" }],
    shotsNote: "Rendered in Blender from the project’s own levels, Blueprints, meshes and textures, read out of the Unreal .umap/.uasset files. The tank sits at the level’s PlayerStart (moved by hand in the close-up) with tower turrets aimed at it as in play. The gameplay view uses the tank’s own spring-arm camera."
  },
  {
    id: "starblaster",
    title: "Star Blaster",
    engine: "Unity", dim: "2D",
    genre: "Arcade Shooter",
    year: "2026",
    course: "Complete C# Unity 2D Game Development (Unity 6)",
    version: "Unity 6000.3.13f1",
    cover: "assets/covers/starblaster.svg",
    accent: "#c38bff",
    blurb: "A retro vertical space shooter with ScriptableObject wave configs, path-following enemies and a full arcade loop.",
    scope: "14 C# scripts (about 600 lines)",
    features: [
      "Wave system authored with WaveConfigSO ScriptableObjects (path, enemy types, spawn timing)",
      "Path-following enemy AI along waypoint routes",
      "Player and AI shooters sharing one reusable Shooter component (useAI flag)",
      "Health, damage dealer and camera shake on hit",
      "Scrolling parallax background",
      "Main menu, score keeper and game-over flow with audio manager"
    ],
    code: [["WaveConfigSO.cs", "Assets/Scripts/WaveConfigSO.cs"], ["EnemySpawner.cs", "Assets/Scripts/EnemySpawner.cs"], ["Shooter.cs", "Assets/Scripts/Shooter.cs"], ["PathFinding.cs", "Assets/Scripts/PathFinding.cs"]],
    tech: ["Unity 6", "C#", "ScriptableObjects", "URP 2D", "Input System"],
    repo: "https://github.com/RaunakProjectRepose/StarBlaster-ArcadeShooter",
    mediaKind: "Composed from game sprites",
    play: "", video: "",
    screenshots: [
      { src: "assets/screenshots/starblaster/card.jpg", alt: "Landscape cover: the blue player ship firing up at an arc of red, purple and gold enemy ships, one exploding, among asteroids" },
      { src: "assets/screenshots/starblaster/1.jpg", alt: "Portrait game view: the player ship firing at a tight cluster of red, gold and purple enemies" },
      { src: "assets/screenshots/starblaster/2.jpg", alt: "Portrait game view: two purple and two red enemies at the top, the player ship below" },
      { src: "assets/screenshots/starblaster/3.jpg", alt: "Portrait game view: an arc of gold enemy ships firing down at the player ship" },
      { src: "assets/screenshots/starblaster/vertical-1.jpg", alt: "Full portrait frame: the player ship below a cluster of red, gold and purple enemies" }],
    thumb: "assets/screenshots/starblaster/card.jpg",
    shotsNote: "Composed from the project’s own sprites, enemy prefabs and wave path data. The first image is a landscape cover made from the same sprites; the others show the portrait game view."
  },
  {
    id: "royalrun",
    title: "Royal Run",
    engine: "Unity", dim: "3D",
    genre: "Endless Runner",
    year: "2026",
    course: "Complete C# Unity 3D Game Development (Unity 6)",
    version: "Unity 6000.3.13f1",
    cover: "assets/covers/royalrun.svg",
    accent: "#ffcf4d",
    blurb: "A 3D endless runner built on chunk-based procedural level generation, with a survival timer, speed pickups and checkpoints.",
    scope: "14 C# scripts (about 600 lines)",
    features: [
      "Chunk-based level generator: chunks scroll toward the camera, and each one that passes behind it is destroyed and replaced by a new chunk ahead",
      "Every 8th chunk is a checkpoint that adds 5 seconds to the survival timer and shortens the obstacle spawn interval",
      "Per-chunk lane picking for fences, apples and coins",
      "Coroutine obstacle spawner with random positions and rotations",
      "Apple pickups that raise the scroll speed; coins that feed the score"
    ],
    code: [["LevelGenerator.cs", "Assets/Scripts/Proc Gen/LevelGenerator.cs"], ["Chunk.cs", "Assets/Scripts/Proc Gen/Chunk.cs"], ["ObstacleSpawner.cs", "Assets/Scripts/Proc Gen/ObstacleSpawner.cs"]],
    tech: ["Unity 6", "C#", "Procedural Generation", "Cinemachine", "Coroutines"],
    repo: "https://github.com/RaunakProjectRepose/RoyalRun-ProceduralRunner",
    mediaKind: "Blender render · not in-game",
    play: "", video: "", screenshots: [
      { src: "assets/screenshots/royalrun/1.jpg", alt: "The King running away from the camera down a white stone road lined with lanterns, a coin and an apple ahead" },
      { src: "assets/screenshots/royalrun/2.jpg", alt: "High view along the track: lantern posts, fences, coins and apples set out in lanes" },
      { src: "assets/screenshots/royalrun/3.jpg", alt: "Side view of the King mid-stride beside a row of gold coins and a large red apple" }],
    shotsNote: "Rendered in Blender from the project’s prefabs, materials, skybox and post-processing settings. The track is laid out by re-running the level generator’s chunk and pickup rules; the King’s run pose is set by hand."
  },
  {
    id: "shooter-sam",
    title: "Shooter Sam",
    engine: "Unreal", dim: "3D",
    genre: "Third-Person Shooter",
    year: "2026",
    course: "Unreal Engine 5 C++ Game Development (UE 5.6)",
    version: "Unreal Engine 5.6",
    cover: "assets/covers/shooter-sam.svg",
    accent: "#ff9248",
    blurb: "A third-person shooter in Unreal Engine 5, built on Epic’s Third Person C++ template: a C++ hitscan (instant-hit) gun, health and death, and enemies run by a Behavior Tree with custom C++ nodes.",
    scope: "7 C++ classes of its own (about 500 lines, headers included)",
    features: [
      "Extended the template’s C++ character: health through an OnTakeAnyDamage handler, a death state that disables the capsule and calls DetachFromControllerPendingDestroy, and an AGun spawned at BeginPlay and attached to a WeaponSocket",
      "Hitscan AGun: a line trace from the owning controller’s viewpoint on a custom “Bullet” trace channel, then UGameplayStatics::ApplyDamage, with Niagara muzzle and impact effects",
      "AShooterAI controller running a Behavior Tree; the GameMode finds every AShooterAI and starts its tree with the player reference",
      "Custom C++ BT nodes: PlayerLocation / PlayerLocationIfSeen services (LineOfSightTo, SetFocus), Shoot task, ClearBlackboardValue task",
      "One character class for the player and the enemies: the BT Shoot task calls the same Shoot() → AGun::PullTrigger() path",
      "HUD health bar: the PlayerController creates a C++ UHUDWidget that the character updates",
      "Animation Blueprint (not C++) for locomotion and aim offset"
    ],
    codeNote: "Built on Epic’s UE5 Third Person C++ template: files headed “Copyright Epic Games” and the Variant_* folders are Epic’s template code, not mine. The gun, AI controller, BT nodes and HUD widget classes, and the additions above, are the project’s own.",
    code: [["Gun.cpp", "Source/ShooterSam/Gun.cpp"], ["ShooterAI.cpp", "Source/ShooterSam/ShooterAI.cpp"], ["BTTaskNode_Shoot.cpp", "Source/ShooterSam/BTTaskNode_Shoot.cpp"],
           ["BTService_PlayerLocation.cpp", "Source/ShooterSam/BTService_PlayerLocation.cpp"], ["ShooterSamGameMode.cpp", "Source/ShooterSam/ShooterSamGameMode.cpp"]],
    tech: ["Unreal Engine 5", "C++", "AIController", "Behavior Trees", "Niagara", "UMG", "Animation Blueprints"],
    repo: "https://github.com/RaunakProjectRepose/Shooter-Sam",
    mediaKind: "Key art · not in-game",
    play: "", video: "", screenshots: [
      { src: "assets/screenshots/shooter-sam/keyart.jpg", alt: "An armored player seen from behind, firing a rifle down a lit sci-fi station corridor at two enemies by a door marked C-12" }],
    shotsNote: "Key art made in Blender for this page, not an in-game screenshot: the game’s map and its marketplace character and rifle assets aren’t in the repo. It is styled after how this course project usually looks (a sci-fi station, an armored player firing a hitscan rifle at AI enemies), using original procedural models."
  },
  {
    id: "galaxystrike",
    title: "Galaxy Strike",
    engine: "Unity", dim: "3D",
    genre: "Rail Shooter",
    year: "2026",
    course: "Complete C# Unity 3D Game Development (Unity 6)",
    version: "Unity 6000.3.13f1",
    cover: "assets/covers/galaxystrike.svg",
    accent: "#4dd8ff",
    blurb: "A cinematic on-rails space shooter where Unity Timeline choreographs the flight path, enemy encounters and dialogue.",
    scope: "8 C# scripts (about 250 lines)",
    features: [
      "Timeline-driven flight path and scripted enemy encounters",
      "Player ship movement with clamped screen bounds and roll/pitch feel",
      "Laser weapons, enemy hit points and explosions",
      "Timed dialogue lines delivered during the run",
      "Persistent music player and scoreboard",
      "Collision handling with crash and level reload"
    ],
    code: [["PlayerMovement.cs", "Assets/Srcipt/PlayerMovement.cs"], ["PlayerWeapon.cs", "Assets/Srcipt/PlayerWeapon.cs"], ["Enemy.cs", "Assets/Srcipt/Enemy.cs"]],
    tech: ["Unity 6", "C#", "Timeline", "URP", "Particle Systems"],
    repo: "https://github.com/RaunakProjectRepose/GalaxyStrike-TimelineShooter",
    mediaKind: "Blender render · not in-game",
    play: "", video: "", screenshots: [
      { src: "assets/screenshots/galaxystrike/1.jpg", alt: "The player ship from behind, flying low over forested hills between rocky cliffs under a dark blue sky" },
      { src: "assets/screenshots/galaxystrike/2.jpg", alt: "The ship banking past a tall cliff above the treetops" },
      { src: "assets/screenshots/galaxystrike/3.jpg", alt: "The ship deep in a dark canyon below tall peaks, small lights glowing among the trees" }],
    shotsNote: "Rendered in Blender from the project’s terrain data, painted trees, skybox and fog. Each camera sits on the player’s recorded flight path from the Master Timeline; the ship is placed within its steering range."
  },
  {
    id: "tilevania",
    title: "TileVania Extended",
    engine: "Unity", dim: "2D",
    genre: "Platformer",
    year: "2026",
    course: "Complete C# Unity 2D Game Development (Unity 6)",
    version: "Unity 6000.3.13f1",
    cover: "assets/covers/tilevania.svg",
    accent: "#ff8ad8",
    blurb: "A 2D action platformer across three tilemap levels, with ladder climbing, shooting, two enemy types and coin scoring.",
    scope: "7 C# scripts (about 300 lines)",
    features: [
      "Responsive run, jump and ladder-climb controller",
      "Projectile combat against slow and fast enemy variants",
      "Standard (+100) and big (+250) coins with live score",
      "Three handcrafted tilemap levels with exit portals",
      "Scene persistence so collected items stay collected",
      "Cinemachine state-driven camera with zoom"
    ],
    code: [["PlayerMovement.cs", "Assets/Scripts/PlayerMovement.cs"], ["ScenePersist.cs", "Assets/Scripts/ScenePersist.cs"], ["GameSession.cs", "Assets/Scripts/GameSession.cs"]],
    tech: ["Unity 6", "C#", "Tilemap", "Cinemachine", "Animator"],
    repo: "https://github.com/RaunakProjectRepose/TileVania-Extended",
    mediaKind: "Rendered from scene data",
    play: "", video: "",
    screenshots: [
      { src: "assets/screenshots/tilevania/1.jpg", alt: "The player on a mossy cave ledge beside a coin, with a big coin, a pink slime, a ladder and pools of water nearby" },
      { src: "assets/screenshots/tilevania/2.jpg", alt: "The exit door on a mossy ledge, with floor spikes nearby and water below" },
      { src: "assets/screenshots/tilevania/3.jpg", alt: "The player on a ledge, a pink slime below and a coin further along" },
      { src: "assets/screenshots/tilevania/4.jpg", alt: "The player alone on a ledge in a large dark cave section" },
      { src: "assets/screenshots/tilevania/map-level1.jpg", alt: "Full map of Level 1: a winding cave loop with water pools, a ladder and the exit door at the bottom right" },
      { src: "assets/screenshots/tilevania/map-level2.jpg", alt: "Full map of Level 2: two long cave passages joined on the left, with water pools, coins, slimes and the exit door on the left" },
      { src: "assets/screenshots/tilevania/map-level3.jpg", alt: "Full map of Level 3: an S-shaped cave with a ladder on the left and the exit door at the top right" }],
    shotsNote: "Rendered directly from the project’s scene and tilemap data. Last three images are full maps of Levels 1–3."
  },
  {
    id: "obstacle-assault",
    title: "Obstacle Assault",
    engine: "Unreal", dim: "3D",
    genre: "3D Platformer",
    year: "2026",
    course: "Unreal Engine 5 C++ Game Development (UE 5.6)",
    version: "Unreal Engine 5.6",
    cover: "assets/covers/obstacle-assault.svg",
    accent: "#6fe3ff",
    blurb: "A 3D obstacle course of moving and rotating platforms, focused on Unreal Engine 5 C++ fundamentals: an Actor class, UPROPERTY settings and frame-rate-independent movement in Tick.",
    scope: "1 C++ class of its own, AMovingPlatform (about 100 lines with its header)",
    features: [
      "AMovingPlatform: PlatformVelocity and MoveDistance exposed through UPROPERTY; on reaching MoveDistance the platform snaps to the exact endpoint before reversing, so overshoot never builds up (logged with UE_LOG)",
      "Rotating obstacles driven by a RotationVelocity FRotator through AddActorLocalRotation"
    ],
    codeNote: "My code here is AMovingPlatform; the rest of Source/ is Epic’s UE5 template. The repo holds the C++ source but not the level.",
    code: [["MovingPlatform.cpp", "Source/ObstacleAssault/MovingPlatform.cpp"], ["MovingPlatform.h", "Source/ObstacleAssault/MovingPlatform.h"]],
    tech: ["Unreal Engine 5", "C++", "UPROPERTY", "Actors"],
    repo: "https://github.com/RaunakProjectRepose/Obstacle-Assault",
    mediaKind: "Key art · not in-game",
    play: "", video: "", screenshots: [
      { src: "assets/screenshots/obstacle-assault/keyart.jpg", alt: "A runner on a path of floating islands above the clouds, heading for glowing purple cubes, spinning disks and a small building on the far island" }],
    shotsNote: "Key art made in Blender for this page, not an in-game screenshot: the repo holds the C++ source but no level. It is styled after how this course project usually looks (floating islands, glowing cube obstacles, spinning disks), and the cubes and disks move like the project’s MovingPlatform code: a set velocity that reverses after MoveDistance, and a fixed RotationVelocity."
  }
];

/* Blender / 3D art. Put renders in assets/art/: `image` is the card (<name>-card.jpg; tools/make-thumbs.py makes the
   smaller .webp copies the page shows), `full` the full-size render, `alt` what the picture shows (for screen readers).
   The gallery adapts to any number of pieces. */
const ART = [
  { title: "Stone Golem",       note: "Blender · Character & shading",           image: "assets/art/golem-card.jpg",   full: "assets/art/golem.jpg",
    alt: "A golem of mossy boulders with glowing orange cracks, glowing eyes and core, and amber crystals on its shoulders, standing on grass in a misty forest" },
  { title: "Treasure Props",    note: "Blender · Procedural materials & wear",   image: "assets/art/props-card.jpg",   full: "assets/art/props.jpg",
    alt: "An open treasure chest glowing with gold coins beside a wooden barrel topped by a lantern, with red and blue potion bottles and loose coins on wooden planks" },
  { title: "Late-Night Dev Desk", note: "Blender · Cycles lighting & set dressing", image: "assets/art/desk-card.jpg",  full: "assets/art/desk.jpg",
    alt: "A desk at night: a laptop showing this site’s Battle Blaster render (the orange tank on its grid floor), a desk lamp, an open notebook and pencil, a crumpled paper ball and a mug, with blurred city lights through the window" },
  { title: "Low-Poly Valley",   note: "Blender · Low-poly modeling & lighting", image: "assets/art/lowpoly-card.jpg", full: "assets/art/lowpoly.jpg",
    alt: "A low-poly mountain lake: a snowy peak above pine and autumn trees, a log cabin with a lit window and a smoking chimney, a small jetty, and rocks and flowers on the grass in front" }
];

/* Achievements. icon: trophy | medal | pad | bolt | flag | tool.
   tier sets the colour and the small label: gold/silver → "Achievement unlocked", event → "Took part", lead → "Leadership"; `label` overrides it. */
const ACHIEVEMENTS = [
  { icon: "trophy", tier: "gold", times: 3, title: "1st place · Construct-a-thon", detail: "University game development competition, won three years in a row.", when: "2024 · 2025 · 2026" },
  { icon: "medal", tier: "silver", title: "2nd place · Script to Console", detail: "Team game development competition.", when: "Feb 2025" },
  { icon: "pad", tier: "event", title: "Techkriti 2026 · IIT Kanpur", detail: "The tech festival’s game development event.", when: "2026" },
  { icon: "bolt", tier: "event", title: "Hackathons", detail: "Smart India Hackathon 2025, CyberCup 5.0 and Pixel Rush (Microsoft Tech Community).", when: "" },
  { icon: "flag", tier: "lead", title: "Leadership", detail: "Finance Head, AMIMUN 2026 (Model United Nations conference) · Student Advisor, AMIMUN 2027 · Class Representative for two years.", when: "" },
  { icon: "tool", tier: "event", label: "Attended", title: "Game Development Workshop · IIT Delhi", detail: "", when: "" }
];

/* Skills. An item can be a plain string or [label, link]; "#game/<id>" links open that project's details. */
const SKILLS = [
  { group: "Engines", items: ["Unity 6", "Unreal Engine 5"] },
  { group: "Languages", items: ["C#", "C++", "Python", "HTML / CSS / JS"] },
  { group: "Tools", items: ["Git & GitHub", "Visual Studio", "Blender 4"] },
  { group: "Gameplay", items: [["Player controllers", "#game/tilevania"], ["Enemy AI", "#game/shooter-sam"], ["Combat & weapons", "#game/sharpshooter"],
                              ["Procedural generation", "#game/project-wanderer"], ["Save / load", "#game/project-wanderer"], ["Crafting & inventory", "#game/project-wanderer"]] },
  { group: "Unity (C#)", items: ["ScriptableObjects", "Coroutines", "Input System", "Physics raycasts", "NavMesh", "Timeline", "Cinemachine", "Animator", "TextMeshPro / uGUI", "Tilemaps"] },
  { group: "Unreal Engine 5 (C++)", items: ["Gameplay Framework (Pawn, GameMode, GameInstance)", "Actor Components", "Damage events & delegates", "Timers", "UPROPERTY / UFUNCTION", "AI Controllers", "Behavior Trees & Blackboard", "Enhanced Input", "UMG", "Blueprints & Anim Blueprints"] }
];

/* Courses. "Built:" lists every game whose `course` is this title (linked to its details), then `alsoBuilt`.
   The part of `org` before "·" names the provider on course badges ("GameDev.tv course"). */
const COURSES = [
  { title: "Complete C# Unity 2D Game Development (Unity 6)", org: "GameDev.tv · Udemy", status: "Completed", alsoBuilt: "" },
  { title: "Complete C# Unity 3D Game Development (Unity 6)", org: "GameDev.tv · Udemy", status: "Completed", alsoBuilt: "" },
  { title: "Unreal Engine 5 C++ Game Development (UE 5.6)", org: "GameDev.tv · Udemy", status: "Completed", alsoBuilt: "Dungeon Escape (on the CV, not shown here)" },
  { title: "Complete Blender Creator: 3D Modelling (Blender 4.3)", org: "GameDev.tv · Udemy", status: "Completed", alsoBuilt: "3D art & assets" },
  { title: "The AI Engineer Course 2026", org: "365 Careers · Udemy", status: "In progress", alsoBuilt: "" }
];
