# Screenshot capture plan (run on the Windows PC)

Paste the prompt below into a Claude Code session opened in `C:\GameDev`
(Claude desktop app → Code → choose folder `C:\GameDev`, or `cd C:\GameDev` then `claude` in a terminal).

---

**Prompt to paste:**

> Capture portfolio screenshots for my 9 game projects and add them to my portfolio site.
>
> 1. In `C:\GameDev`, clone (skip any already present):
>    - `https://github.com/RaunakProjectRepose/RaunakProjectRepose.github.io` (the site)
>    - Unity: `GalaxyStrike-TimelineShooter`, `SharpShooter-Prototype`, `RoyalRun-ProceduralRunner`, `Project-Wanderer`
>    - Unreal 5: `Battle-Blaster`, `Shooter-Sam`, `Obstacle-Assault`
>    (all under `https://github.com/RaunakProjectRepose/`). TileVania and StarBlaster are already done.
>    Shooter-Sam has `Collections.zip`, `__ExternalActors__.zip` and `__ExternalObjects__.zip` at its root. Read the repo's
>    README / folder layout and unzip them into the right place under `Content/` before opening it.
> 2. **Unity projects:** find the installed editor via Unity Hub (`C:\Program Files\Unity\Hub\Editor\<version>\Editor\Unity.exe`;
>    match each project's `ProjectSettings/ProjectVersion.txt`, or use the closest installed 6000.x).
>    Copy `RaunakProjectRepose.github.io/tools/unity/PortfolioCapture.cs` into each project's `Assets/Editor/`, then run e.g.
>    `Unity.exe -projectPath <proj> -executeMethod PortfolioCapture.RunFromCommandLine -captureScene "Assets/Scenes/<main>.unity" -captureCount 8 -captureInterval 2 -logFile <proj>\capture.log`
>    Main scenes: GalaxyStrike `Assets/Scenes/Main Level.unity`, SharpShooter `Assets/Scenes/MainLevel.unity`,
>    RoyalRun `Assets/Scenes/MainLevel.unity`, Project Wanderer `Assets/Scenes/SandBox.unity`.
>    PNGs land in `<proj>/PortfolioCaptures/`. The first import of a project can take a long time, so allow it.
>    If a capture is black or the camera is wrong, read `capture.log` and fix it (e.g. raise `-captureDelay`).
>    Don't commit the copied script or captures into the game repos.
> 3. **Unreal projects:** find `UnrealEditor.exe` (Epic Launcher install, e.g. `C:\Program Files\Epic Games\UE_5.x\Engine\Binaries\Win64`).
>    The C++ modules must be built first (`Engine\Build\BatchFiles\Build.bat <Name>Editor Win64 Development -Project=<uproject>`).
>    Capture the main map at 1920x1080. Use whatever works reliably: a Python editor script (Python Editor Script Plugin),
>    or `-game -ResX=1920 -ResY=1080` with a timed `HighResShot`. Get 5–8 shots per game from different viewpoints / moments.
> 4. Pick the 3–5 best shots per game (sharp, interesting, not loading screens), convert them to JPG (quality ~85, under 400 KB),
>    and save them as `RaunakProjectRepose.github.io/assets/screenshots/<game-id>/1.jpg, 2.jpg …`. Game ids are in `js/data.js`:
>    `galaxystrike`, `sharpshooter`, `royalrun`, `project-wanderer`, `battle-blaster`, `shooter-sam`, `obstacle-assault`.
> 5. In `js/data.js`, fill each game's `screenshots: [...]` with those paths. Show me the images before committing.
> 6. Commit in the site repo as `RaunakProjectRepose <289369313+RaunakProjectRepose@users.noreply.github.com>` and push to `main`.
>
> Ask me before anything that changes my installed software. Report which games worked and which failed, with the reason.

---

## Doing it by hand instead
- **Unity:** add `tools/unity/PortfolioCapture.cs` to `Assets/Editor/`, open the main scene, then **Tools → Portfolio Capture → Capture Play Session**.
  Images appear in `PortfolioCaptures/` next to `Assets/`. You can also press Play and move around while it captures.
- **Unreal:** press Play, then open the console with the `~` key and type `HighResShot 1920x1080`.
  Images go to `Saved/Screenshots/WindowsEditor/`.
