# Тестовое 3D Technical Artist
## Print unused material to console

Blender-аддон для вывода в консоль всех материалов, в которых есть неподключённые ноды.

Для запуска:

1. Скачать аддон.

2. Установить аддон в Blender. Для этого перейти в
```
Edit -> Preferences -> Add-ons -> Install from Disk...
```
Выбрать скачанный `print_unuzed_nodes_in_materials.py` файл.

3. Открыть консоль для выводы

```
Window -> Toggle System Console
```

4. Во вьюпорте нажать `F3` и в поиске написать `Show Unused Nodes`

Должен получится примерно такой вывод:
```
=================================================
UNUSED NODE REPORT (Materials)
=================================================

=== MATERIALS WITH UNUSED NODES ===

Material: Material
  - Noise Texture - ShaderNodeTexNoise
No materials found.

Done
=================================================
``` 

## Реализация
Идея была в том, чтобы найти последнюю ноду, которая отвечает за рендер материала (`Material Output`). У неё есть входные сокеты (`Surface`, `Volume`, `Displacement`), нужно посмотреть ссылки, которые ведут в эти ноды. Если нода не ведёт в `Material Output`, значит она не используется.

Для групп аналогично, только будем смотреть на `Group Output`.