# Сборка и проверка сцены

Готовый файл `naruto_tournament_final.blend` открывается в Blender без расширений. Для самостоятельной пересборки работайте из корня **копии** полного проекта. Команды рассчитаны на Blender 5.3.1 с EEVEE и встроенным экспортом glTF. Добавьте `blender` в PATH или укажите полный путь к программе. Для внешних утилит использовался Python 3.12. Для видео потребуются также FFmpeg с libx264 и FFprobe.

## Повторить сборку

```sh
blender --background --factory-startup --offline-mode --python-exit-code 1 --python blender_scripts/rebuild.py -- --neutral --glb
```

Скрипт работает в отдельном процессе, проверяет пустое стартовое состояние и пишет в `.work/rebuilt/`. Без параметров получаются сцена и `poses.json`. Флаг `--neutral` сохраняет промежуточный `neutral.blend`, где 30 персонажей бегут в общей системе координат по одной линии, накладываясь друг на друга. Его назначение — замеры и подготовка экспорта. Флаг `--glb` создаёт каталог `.work/rebuilt/public/models`. Для обновления игры перенесите проверенные файлы в `public/models` и `src/poses.json` и пересоберите приложение. Перезапуск того же сценария обновляет результаты в рабочем каталоге.

При создании оригинала Blender MCP выполнял модули в общей области имён в отдельной сцене Canopy Cup. Геометрия причёсок передавалась из локального Blender с включённым HairMesh. Сцену и GLB сохраняли через MCP. Повторить порядок вызовов можно по `MODULES`, `create_course` и `build` в [rebuild.py](rebuild.py). Не запускайте весь драйвер внутри текущего сеанса Blender.

| Этап | Модули и данные |
|---|---|
| Референсы | `designs.py`, `references/roster_refs.json`, `public/prints`, `public/concepts` |
| Кривые, сечения и материалы | `geometry.py` и `ink.py` |
| Линии забега и декор | `route.py`, `forest.py`, `scenery.py`, `fest.py`, `village.py`, `canopy.py`, `finishline.py` |
| Комплекции и костюмы | `tailor.py`, `wardrobe.py`, `head.py`, `insignia.py`, `gear.py` |
| Пряди | `hair.py` и 30 пар `.hairmesh` и `.json` в `references/hairmesh` |
| Расчёт поз и опор | `motion.py`, `stand.py`, `finish.py` |
| Съёмка, экспорт и упаковка | `cameras.py`, `publish.py`, `delivery.py`, `studio.py` |
| Измерения и обзоры | `audit.py`, `fitcheck.py`, `trajectory.py`, `clearance.py`, `parity.py`, `plates.py` |

## Причёски

Для повторной сборки достаточно уже включённых данных. Для изменения генератора требуется [HairMesh](https://github.com/riel-gab/hairmesh) 1.2.0 в `bl_ext.user_default.hairmesh`. Включите расширение в настройках Blender. Следующая команда создаёт отсутствующие причёски для первых 30 записей, заново считывает файлы проектов и сохраняет вершины, грани, коэффициенты цвета и веса движения в JSON. Векторные координаты и коэффициенты умножены на 10 000. Добавление `--force` перед `30` перезапишет существующие пары, включая ручные изменения.

```sh
blender --background --offline-mode --python-exit-code 1 --python blender_scripts/hair.py -- 30
```

При ручной правке в редакторе HairMesh обновляйте и геометрию в JSON. Драйвер собирает пряди по JSON. За корнями следит кость головы, у подвижных кончиков вес вторичного движения увеличивается вдоль пряди. Длинные пряди и полы одежды движутся по заданным кривым. После изменения силуэта проверьте ворот, плечи, повязку и оружие во всех позах.

## Контрольные команды

Для `validate.py` нужен локальный [conceptual-smooth-rigging](https://github.com/gokayfem/conceptual-smooth-rigging) в `~/.codex/skills/` либо путь `--skill` к его корневому каталогу. Результаты замеров можно отделить от поставленных отчётов.

```sh
python tools/validate.py --out .work/recheck/film
python tools/validate.py --neutral --blend .work/rebuilt/neutral.blend --out .work/recheck/roster --checks trace motion skin summary
blender --background --offline-mode --disable-autoexec .work/rebuilt/neutral.blend --python-exit-code 1 --python blender_scripts/clearance.py -- .work/recheck/roster/clearance.json
blender --background --factory-startup --offline-mode --python-exit-code 1 --python blender_scripts/trajectory.py -- .work/recheck/roster/trajectory.json 1 840 4
blender --background --offline-mode --disable-autoexec naruto_tournament_final.blend --python-exit-code 1 --python blender_scripts/parity.py -- .work/recheck/native.json
blender --background --offline-mode --disable-autoexec .work/rebuilt/naruto_tournament_final.blend --python-exit-code 1 --python blender_scripts/parity.py -- .work/recheck/rebuilt.json --compare .work/recheck/native.json
```

## Повторный рендер

```sh
python tools/render.py --folder take1
```

Можно указать `--blender`, `--ffmpeg`, `--ffprobe`. Инструмент читает корневую сцену, продолжает незавершённый рендер в `.work/take1` и обновляет ролики и обложки в `public/videos`. Для изменённой сцены используйте новую папку. С параметром `--encode-only` выполняется только кодирование сохранённых кадров. С `--only full` или `--only side` можно выбрать один ролик. Проверьте декодирование и заново выполните `npm run build`, чтобы скопировать новые MP4 в `dist`.
