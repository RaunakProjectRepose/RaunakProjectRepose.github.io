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
  /* Résumés: one card per "build" in the Résumé section. `short` labels the CV buttons in the hero, contact and project modals. */
  resume: [
    { engine: "Unity", label: "Unity (C#) CV", short: "Unity CV", bestFor: "Best for Unity / C# roles", role: "Gameplay Programmer · Unity (C#)",
      lead: "Opens with Project Wanderer, my original Unity 6 survival-crafting game, then nine GameDev.tv course projects: five Unity and four Unreal Engine 5 C++ ({courseGames} of them are on this site).",
      file: "assets/resume/Raunak_Gameplay_Programmer_CV_Unity.pdf" },
    { engine: "Unreal", label: "Unreal Engine 5 (C++) CV", short: "Unreal C++ CV", bestFor: "Best for Unreal Engine / C++ roles", role: "Gameplay Programmer · Unreal Engine 5 (C++)",
      lead: "Opens with the Unreal Engine 5 C++ course projects, Battle Blaster and Shooter Sam (a pawn class hierarchy, GameMode and GameInstance flow, Behavior Tree AI), then Project Wanderer.",
      file: "assets/resume/Raunak_Gameplay_Programmer_CV_Unreal_CPP.pdf" }
  ],
  about: [
    "I'm a gameplay programmer working in Unity (C#) and Unreal Engine 5 (C++). This site shows {games} of my game projects: Project Wanderer, my own Unity 6 survival-crafting game, and {courseGames} of the nine projects I built in GameDev.tv's Unity and Unreal Engine 5 C++ courses, from 2D platformers and arcade shooters to a first-person arena shooter, a procedural endless runner and a third-person shooter with Behavior Tree AI.",
    "Wanderer is where I've gone deepest: a seeded world generator, ScriptableObject items, tools and recipes, and a JSON save system that rebuilds items by name, written up day by day in an 18-day dev log. In the Unreal course I wrote a C++ pawn hierarchy with a shared health component, and enemy AI with custom C++ Behavior Tree nodes. I also model and texture my own assets in Blender, so I can take an idea from blockout to playable.",
    "I study Computer Science & Engineering (Data Science) at Amity University Uttar Pradesh, graduating in 2027, and I have won 1st place at Construct-a-thon, the university's game development competition, three years running. I'm looking for a full-time junior gameplay programmer role from June 2027."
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
   - accent:    card colour; cover: drawn SVG shown when there are no images
   - scope, deepDive [{ title, file, text }], devlog { href, days, arc }: extra depth in the modal
   - mediaKind: how the images were made, shown on the card image and in every image's alt text
   - screenshots: image paths; an entry made a different way can be { src, kind: "In-game capture" }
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
    blurb: "A stylized survival sandbox with resource gathering, crafting, storage, a day/night cycle and seed-based procedural world generation.",
    scope: "18 logged days of development · 39 C# scripts (about 2,300 lines)",
    features: [
      "Seeded WorldGenerator: Random.InitState(seed), raycast ground placement with per-prefab offsets, minimum-distance rejection and random yaw",
      "Recipe-driven crafting on ScriptableObject items, tools and placeables, with Stone → Iron tool tiers",
      "JSON save/load (JsonUtility) for inventory, tool durability, chest contents and world time",
      "IInteractable raycast interaction: tool-type damage on resource nodes, which respawn on a coroutine timer",
      "Inventory + hotbar with stacking, tool durability and breakage",
      "Placeable storage chests with a placement preview and shift-click transfers",
      "Dynamic day/night cycle with moving sun, sunrise/sunset lighting and in-game clock",
      "Game feel: pitch-varied hit sounds through a singleton AudioManager, floating pickup text and notifications"
    ],
    /* "Under the hood": design notes taken from the code and the dev log. */
    deepDive: [
      { title: "Saving ScriptableObject items", file: "Assets/Scripts/SaveSystem/ItemDatabase.cs",
        text: "Items are saved by name, not by asset reference. SaveSystem writes item names, quantities, tool durabilities and the clock time to persistentDataPath with JsonUtility; Inventory.LoadInventory rebuilds each slot through ItemDatabase.GetItemByName (dev log, Day 11: \"Created ItemDatabase for item reconstruction\")." },
      { title: "Repeatable world generation", file: "Assets/Scripts/World/WorldGenerator.cs",
        text: "Random.InitState(seed) plus a fixed spawn order (trees, rocks, iron, bushes) gives the same world for the same seed. Each candidate spot is raycast down from 50 m onto the terrain, lifted by a per-prefab offset, and rejected if it lands within minimumDistance (7 m in the scene) of anything already placed (dev log, Day 17: \"Fixed spawning inside terrain\")." },
      { title: "Gathering without re-instantiating", file: "Assets/Scripts/World/ResourceNode.cs",
        text: "A camera-forward raycast finds an IInteractable. ResourceNode applies the tool's damage only when the tool type matches (axe on trees, pickaxe on rock and iron) and 1 damage otherwise; when a node is used up it hides its renderer and collider and restores itself after a coroutine wait instead of being destroyed." },
      { title: "Known limits (from the code)", file: "Assets/Scripts/SaveSystem/SaveSystem.cs",
        text: "Every chest shares one chest.json, and placed chests' positions aren't saved yet. Spots that fail the spacing check aren't retried, so the counts are upper bounds: seed 12345 keeps 61 of 135 attempts. The README's next steps include a weather system, character progression and expanded world generation." }
    ],
    devlog: { href: "https://github.com/RaunakProjectRepose/Project-Wanderer/blob/main/Assets/Doumentation/DevLog.txt", days: 18,
      arc: "Day 1 raycast interaction → 3 crafting → 5 tool durability → 9 chests → 11 save system → 14 day/night → 16–18 world generation and seeds" },
    code: [["WorldGenerator.cs", "Assets/Scripts/World/WorldGenerator.cs"], ["SaveSystem.cs", "Assets/Scripts/SaveSystem/SaveSystem.cs"],
           ["Inventory.cs", "Assets/Scripts/Inventory/Inventory.cs"], ["ItemDatabase.cs", "Assets/Scripts/SaveSystem/ItemDatabase.cs"],
           ["ResourceNode.cs", "Assets/Scripts/World/ResourceNode.cs"], ["CraftingManager.cs", "Assets/Scripts/Crafting/CraftingManager.cs"]],
    tech: ["Unity 6", "C#", "ScriptableObjects", "JSON Serialization", "Input System", "TextMesh Pro"],
    repo: "https://github.com/RaunakProjectRepose/Project-Wanderer",
    mediaKind: "Blender render · not in-game",
    play: "", video: "", screenshots: ["assets/screenshots/wanderer/world.jpg", "assets/screenshots/wanderer/chest-ui.jpg", "assets/screenshots/wanderer/seeds.jpg"],
    shotsNote: "Renders made in Blender for this page, not in-game captures. The trees, rocks, iron veins and bushes stand exactly where the project's WorldGenerator places them (its code re-run with Unity's Random: seed 12345 in the first two images, three seeds side by side in the third), and the sun angle follows its DayNightController (07:00 in the first two, 10:00 in the third). The low-poly models, grass, campfire and lighting were made in Blender for this page: in the project the trees, rocks, iron veins, bushes and chest are still placeholder cubes, and the campfire is a craftable item rather than a placed object. The inventory, chest and hotbar overlay is laid out from the UI prefabs and scripts (5-column slot grids, the \"7 / 20\" chest capacity, durability shown green, yellow or red); item names stand in for icons, which the project doesn't have yet."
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
    features: [
      "Three weapons defined as WeaponSO ScriptableObjects (pistol, machine gun, zoomable sniper)",
      "Weapon & ammo pickups with active-weapon swapping",
      "Spawn gates that pour robot enemies into the arena",
      "Robots that chase the player with a NavMeshAgent",
      "Turrets that track the player and fire projectiles on a coroutine timer",
      "Enemy counter, ammo HUD, win and game-over states"
    ],
    code: [["WeaponSO.cs", "Assets/Scripts/Player/WeaponSO.cs"], ["ActiveWeapon.cs", "Assets/Scripts/Player/ActiveWeapon.cs"], ["Turret.cs", "Assets/Scripts/Enemy/Turret.cs"]],
    tech: ["Unity 6", "C#", "ScriptableObjects", "NavMesh", "Starter Assets FPS", "Particle FX"],
    repo: "https://github.com/RaunakProjectRepose/SharpShooter-Prototype",
    mediaKind: "Blender render · not in-game",
    play: "", video: "", screenshots: ["assets/screenshots/sharpshooter/1.jpg", "assets/screenshots/sharpshooter/2.jpg", "assets/screenshots/sharpshooter/3.jpg"],
    shotsNote: "Rendered in Blender from the project's own level, meshes, materials and lights. Robots and weapons placed from the project's prefabs."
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
    features: [
      "ABasePawn C++ base class shared by the player ATank and enemy ATowers: turret aim eased with FMath::RInterpTo, projectile firing, destruction effects",
      "Tank driving through Enhanced Input (mapping context + Move/Turn/Fire bindings), with the turret aimed at GetHitResultUnderCursor",
      "AProjectile binds OnComponentHit and deals damage with UGameplayStatics::ApplyDamage, skipping its owner",
      "UHealth UActorComponent used by the tank and the towers: binds its owner's OnTakeAnyDamage and reports deaths to the GameMode",
      "Towers check their range on a looping FTimerHandle and fire at the tank",
      "GameMode: \"Get Ready!\" → countdown → \"Go!\" on a looping timer with tank input held until Go, a tower count for the win check, then the GameInstance loads the next level or restarts",
      "UMG message widget (UScreenMessage, meta = (BindWidget)); Niagara particles, sounds and camera shake on hits and deaths"
    ],
    codeNote: "No engine-template code: every class in Source/ was written in this project, and its Blueprint children carry no gameplay graph logic, so the gameplay lives in C++.",
    code: [["BasePawn.h", "Source/BattleBlaster/BasePawn.h"], ["BasePawn.cpp", "Source/BattleBlaster/BasePawn.cpp"], ["Health.cpp", "Source/BattleBlaster/Health.cpp"],
           ["Projectile.cpp", "Source/BattleBlaster/Projectile.cpp"], ["BattleBlasterGameMode.cpp", "Source/BattleBlaster/BattleBlasterGameMode.cpp"],
           ["BattleBlasterGameInstance.cpp", "Source/BattleBlaster/BattleBlasterGameInstance.cpp"]],
    tech: ["Unreal Engine 5", "C++", "Actor Components", "GameMode + GameInstance", "Enhanced Input", "Niagara", "UMG"],
    repo: "https://github.com/RaunakProjectRepose/Battle-Blaster",
    mediaKind: "Blender render · not in-game",
    play: "", video: "", screenshots: ["assets/screenshots/battle-blaster/1.jpg", "assets/screenshots/battle-blaster/2.jpg", "assets/screenshots/battle-blaster/3.jpg", "assets/screenshots/battle-blaster/4.jpg"],
    shotsNote: "Rendered in Blender from the project's own levels, Blueprints, meshes and textures, read out of the Unreal .umap/.uasset files. The tank sits at the level's PlayerStart (moved by hand in the close-up) with tower turrets aimed at it as in play. The gameplay view uses the tank's own spring-arm camera."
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
    blurb: "A retro vertical space shooter with ScriptableObject wave configs, path-following enemies and full arcade loop.",
    features: [
      "Wave system authored with WaveConfigSO ScriptableObjects (path, enemy types, spawn timing)",
      "Path-following enemy AI along waypoint routes",
      "Player & AI shooters sharing one reusable Shooter component (useAI flag)",
      "Health, damage dealer and camera shake on hit",
      "Scrolling parallax background",
      "Main menu, score keeper and game-over flow with audio manager"
    ],
    code: [["WaveConfigSO.cs", "Assets/Scripts/WaveConfigSO.cs"], ["EnemySpawner.cs", "Assets/Scripts/EnemySpawner.cs"], ["Shooter.cs", "Assets/Scripts/Shooter.cs"], ["PathFinding.cs", "Assets/Scripts/PathFinding.cs"]],
    tech: ["Unity 6", "C#", "ScriptableObjects", "URP 2D", "Input System"],
    repo: "https://github.com/RaunakProjectRepose/StarBlaster-ArcadeShooter",
    mediaKind: "Composed from game sprites",
    play: "", video: "",
    screenshots: ["assets/screenshots/starblaster/card.jpg", "assets/screenshots/starblaster/1.jpg", "assets/screenshots/starblaster/2.jpg", "assets/screenshots/starblaster/3.jpg", "assets/screenshots/starblaster/vertical-1.jpg"],
    thumb: "assets/screenshots/starblaster/card.jpg",
    shotsNote: "Composed from the project's own sprites, enemy prefabs and wave path data. The first image is a landscape cover made from the same sprites; the others show the portrait game view."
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
    features: [
      "Chunk-based level generator: chunks scroll toward the camera, and each one that passes behind it is destroyed and replaced by a new chunk ahead",
      "Every 8th chunk is a checkpoint that adds 5 s to the survival timer and shortens the obstacle spawn interval",
      "Per-chunk lane picking for fences, apples and coins",
      "Coroutine obstacle spawner with random positions and rotations",
      "Apple pickups that raise the scroll speed; coins that feed the score"
    ],
    code: [["LevelGenerator.cs", "Assets/Scripts/Proc Gen/LevelGenerator.cs"], ["Chunk.cs", "Assets/Scripts/Proc Gen/Chunk.cs"], ["ObstacleSpawner.cs", "Assets/Scripts/Proc Gen/ObstacleSpawner.cs"]],
    tech: ["Unity 6", "C#", "Procedural Generation", "Cinemachine", "Coroutines"],
    repo: "https://github.com/RaunakProjectRepose/RoyalRun-ProceduralRunner",
    mediaKind: "Blender render · not in-game",
    play: "", video: "", screenshots: ["assets/screenshots/royalrun/1.jpg", "assets/screenshots/royalrun/2.jpg", "assets/screenshots/royalrun/3.jpg"],
    shotsNote: "Rendered in Blender from the project's prefabs, materials, skybox and post-processing settings. The track is laid out by re-running the level generator's chunk and pickup rules; the King's run pose is set by hand."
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
    blurb: "A third-person shooter in Unreal Engine 5, built on Epic's Third Person C++ template: a C++ hitscan gun, health and death, and enemies run by a Behavior Tree with custom C++ nodes.",
    features: [
      "Extended the template's C++ character: health through an OnTakeAnyDamage handler, a death state that disables the capsule and calls DetachFromControllerPendingDestroy, and an AGun spawned at BeginPlay and attached to a WeaponSocket",
      "Hitscan AGun: a line trace from the owning controller's viewpoint on a custom \"Bullet\" trace channel, then UGameplayStatics::ApplyDamage, with Niagara muzzle and impact effects",
      "AShooterAI controller running a Behavior Tree; the GameMode finds every AShooterAI and starts its tree with the player reference",
      "Custom C++ BT nodes: PlayerLocation / PlayerLocationIfSeen services (LineOfSightTo, SetFocus), Shoot task, ClearBlackboardValue task",
      "One character class for the player and the enemies: the BT Shoot task calls the same Shoot() → AGun::PullTrigger() path",
      "HUD health bar: the PlayerController creates a C++ UHUDWidget that the character updates",
      "Animation Blueprint (not C++) for locomotion and aim offset"
    ],
    codeNote: "Built on Epic's UE5 Third Person C++ template: files headed \"Copyright Epic Games\" and the Variant_* folders are Epic's template code, not mine. The gun, AI controller, BT nodes and HUD widget classes, and the additions above, are the project's own.",
    code: [["Gun.cpp", "Source/ShooterSam/Gun.cpp"], ["ShooterAI.cpp", "Source/ShooterSam/ShooterAI.cpp"], ["BTTaskNode_Shoot.cpp", "Source/ShooterSam/BTTaskNode_Shoot.cpp"],
           ["BTService_PlayerLocation.cpp", "Source/ShooterSam/BTService_PlayerLocation.cpp"], ["ShooterSamGameMode.cpp", "Source/ShooterSam/ShooterSamGameMode.cpp"]],
    tech: ["Unreal Engine 5", "C++", "AIController", "Behavior Trees", "Niagara", "UMG", "Animation Blueprints"],
    repo: "https://github.com/RaunakProjectRepose/Shooter-Sam",
    mediaKind: "Key art · not in-game",
    play: "", video: "", screenshots: ["assets/screenshots/shooter-sam/keyart.jpg"],
    shotsNote: "Key art made in Blender for this page, not an in-game screenshot: the game's map and its marketplace character and rifle assets aren't in the repo. It is styled after how this course project usually looks (a sci-fi station, an armoured player firing a hitscan rifle at AI enemies), using original procedural models."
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
    play: "", video: "", screenshots: ["assets/screenshots/galaxystrike/1.jpg", "assets/screenshots/galaxystrike/2.jpg", "assets/screenshots/galaxystrike/3.jpg"],
    shotsNote: "Rendered in Blender from the project's terrain data, painted trees, skybox and fog. Each camera sits on the player's recorded flight path from the Master Timeline; the ship is placed within its steering range."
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
    screenshots: ["assets/screenshots/tilevania/1.jpg", "assets/screenshots/tilevania/2.jpg", "assets/screenshots/tilevania/3.jpg", "assets/screenshots/tilevania/4.jpg",
                  "assets/screenshots/tilevania/map-level1.jpg", "assets/screenshots/tilevania/map-level2.jpg", "assets/screenshots/tilevania/map-level3.jpg"],
    shotsNote: "Rendered directly from the project's scene and tilemap data. Last three images are full maps of Levels 1–3."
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
    blurb: "My first Unreal Engine 5 C++ project: a 3D obstacle course of moving and rotating platforms.",
    features: [
      "AMovingPlatform: PlatformVelocity and MoveDistance exposed through UPROPERTY; on reaching MoveDistance the platform snaps to the exact endpoint before reversing, so overshoot never builds up (logged with UE_LOG)",
      "Rotating obstacles driven by a RotationVelocity FRotator through AddActorLocalRotation"
    ],
    codeNote: "My code here is AMovingPlatform; the rest of Source/ is Epic's UE5 template. The repo holds the C++ source but not the level.",
    code: [["MovingPlatform.cpp", "Source/ObstacleAssault/MovingPlatform.cpp"], ["MovingPlatform.h", "Source/ObstacleAssault/MovingPlatform.h"]],
    tech: ["Unreal Engine 5", "C++", "UPROPERTY", "Actors"],
    repo: "https://github.com/RaunakProjectRepose/Obstacle-Assault",
    mediaKind: "Key art · not in-game",
    play: "", video: "", screenshots: ["assets/screenshots/obstacle-assault/keyart.jpg"],
    shotsNote: "Key art made in Blender for this page, not an in-game screenshot: the repo holds the C++ source but no level. It is styled after how this course project usually looks (floating islands, glowing cube obstacles, spinning disks), and the cubes and disks move like the project's MovingPlatform code: a set velocity that reverses after MoveDistance, and a fixed RotationVelocity."
  }
];

/* Blender / 3D art. Put renders in assets/art/: `image` is the card (<name>-card.jpg; tools/make-thumbs.py makes the
   smaller .webp copy the page shows), `full` the full-size render. The gallery adapts to any number of pieces. */
const ART = [
  { title: "Low-Poly Valley",   note: "Blender · Low-poly modelling & lighting", image: "assets/art/lowpoly-card.jpg", full: "assets/art/lowpoly.jpg" },
  { title: "Treasure Props",    note: "Blender · Procedural materials & wear",   image: "assets/art/props-card.jpg",   full: "assets/art/props.jpg" },
  { title: "Stone Golem",       note: "Blender · Character & shading",           image: "assets/art/golem-card.jpg",   full: "assets/art/golem.jpg" },
  { title: "Late-Night Dev Desk", note: "Blender · Cycles lighting & set dressing", image: "assets/art/desk-card.jpg",  full: "assets/art/desk.jpg" }
];

/* Achievements. icon: trophy | medal | pad | bolt | flag | tool.
   tier sets the colour and the small label: gold/silver → "Achievement unlocked", event → "Took part", lead → "Leadership"; `label` overrides it. */
const ACHIEVEMENTS = [
  { icon: "trophy", tier: "gold", times: 3, title: "1st Place · Construct-a-thon", detail: "University game development competition, won three years in a row.", when: "2024 · 2025 · 2026" },
  { icon: "medal", tier: "silver", title: "2nd Place · Script to Console", detail: "Team game development competition.", when: "Feb 2025" },
  { icon: "pad", tier: "event", title: "Techkriti 2026 · IIT Kanpur", detail: "Competed in the tech festival's game development event.", when: "2026" },
  { icon: "bolt", tier: "event", title: "Hackathons", detail: "Took part in Smart India Hackathon 2025, CyberCup 5.0 and Pixel Rush (Microsoft Tech Community).", when: "" },
  { icon: "flag", tier: "lead", title: "Leadership", detail: "Finance Head, AMIMUN 2026 (Model United Nations conference) · Student Advisor, AMIMUN 2027 · Class Representative for two years.", when: "" },
  { icon: "tool", tier: "event", label: "Attended", title: "Game Development Workshop · IIT Delhi", detail: "Attended the hands-on workshop.", when: "" }
];

/* Skills. An item can be a plain string or [label, link]; "#game/<id>" links open that project's details. */
const SKILLS = [
  { group: "Engines", items: ["Unity 6", "Unreal Engine 5", "Blender 4"] },
  { group: "Languages", items: ["C#", "C++", "Python", "HTML / CSS / JS"] },
  { group: "Gameplay", items: [["Player controllers", "#game/tilevania"], ["Enemy AI", "#game/shooter-sam"], ["Combat & weapons", "#game/sharpshooter"],
                              ["Procedural generation", "#game/project-wanderer"], ["Save / load", "#game/project-wanderer"], ["Crafting & inventory", "#game/project-wanderer"]] },
  { group: "Unity (C#)", items: ["ScriptableObjects", "Coroutines", "Input System", "Physics raycasts", "NavMesh", "Timeline", "Cinemachine", "Animator", "TextMeshPro / uGUI", "Tilemaps"] },
  { group: "Unreal Engine 5 (C++)", items: ["Gameplay Framework (Pawn, GameMode, GameInstance)", "Actor Components", "Damage events & delegates", "Timers", "UPROPERTY / UFUNCTION", "AI Controllers", "Behavior Trees & Blackboard", "Enhanced Input", "UMG", "Blueprints & Anim Blueprints"] },
  { group: "Tools", items: ["Git & GitHub", "Visual Studio"] }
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
