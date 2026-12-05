# FHD_GalaxyZoom (v0.1.9 Universal)

Мод серии **FHD_MODS** для **Space Rangers HD: A War Apart (Build 2.1.2500)**.

## Описание
Плавное масштабирование и панорамирование карты галактики (FHDNative Dynamic + поддержка стандартной карты и AModGalaxyLite, динамическое обновление TfGalaxy2 при переключении модов без перезапуска Rangers.exe).

## Состав исходников
- `ModuleInfo.txt` — метаданные мода (`CP1251 + CRLF`).
- `CFG/Main.txt` — читаемые исходники BlockPar.
- Нативные исходники: `Native/build.sh`, `Native/elf_to_coff.py`, `Native/galaxy_zoom.c`, `Native/galaxy_zoom.def`
- `build.py` — скрипт сборки BlockPar `.dat` в одну команду.
- `.github/workflows/build.yml` — CI-проверка сборки на GitHub Actions.

## Нативные зависимости / WinAPI
WinAPI (kernel32.dll, user32.dll): VirtualProtect, GetModuleHandleA, GetCursorPos, ScreenToClient, GetAsyncKeyState. Компиляция DLL: `bash Native/build.sh` (Zig 0.17.1, target `x86-windows-msvc`).

## Сборка в одну команду
```bash
python3 build.py
```
Скомпилированные `.dat` и бинарные ассеты не хранятся в ветке исходного кода и публикуются отдельно в **GitHub Releases**.
