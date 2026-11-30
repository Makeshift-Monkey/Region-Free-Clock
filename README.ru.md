<p align="center">
  <img src="docs/hero-ru.png" alt="Region-Free Clock" width="820">
</p>

<h1 align="center">Region-Free Clock</h1>

<p align="center">
  <b>Показывает время любого часового пояса прямо в панели задач Windows —<br>не меняя системные часы.</b>
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Русский</b>
</p>

<p align="center">
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/releases/latest"><img src="https://img.shields.io/github/v/release/Makeshift-Monkey/Region-Free-Clock?sort=semver&label=release" alt="Release"></a>
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/releases"><img src="https://img.shields.io/github/downloads/Makeshift-Monkey/Region-Free-Clock/total" alt="Downloads"></a>
  <img src="https://img.shields.io/badge/platform-Windows%2010-0078D6" alt="Windows 10">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT"></a>
</p>

<p align="center">
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/releases/latest"><b>⬇ Скачать для Windows</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/releases">Portable ZIP</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/issues">Сообщить о баге</a>
</p>

---

## Зачем

Windows жёстко привязывает часы в панели задач к системному часовому поясу. Нужно
время Новосибирска, а машина живёт в Цюрихе? Обычный совет — «смени часовой пояс»,
но тогда ломаются все метки времени, календарь и логи.

**Region-Free Clock рисует собственные часы поверх часов в панели задач.** Windows
остаётся в своём поясе, а вы видите нужное время. Как region-free DVD-плеер, только
про время.

## Что внутри

<table>
  <tr>
    <td width="46%"><img src="docs/ru/custom.png" alt="Цвета и шрифты" width="420"></td>
    <td>
      <h3>🎨 Полная кастомизация</h3>
      Любой цвет фона, размер, прозрачность и шрифт — включая <b>отдельный шрифт
      для каждого доп. поля</b>. Живой предпросмотр при выборе шрифта.
    </td>
  </tr>
  <tr>
    <td><img src="docs/ru/modular.png" alt="Доп. поля" width="380"></td>
    <td>
      <h3>🧩 Модульность</h3>
      Добавьте любые поля вокруг времени: день недели сверху, дату, секунды, смещение
      UTC или свой текст снизу. У каждого — свой размер, цвет, выравнивание и сторона.
    </td>
  </tr>
  <tr>
    <td><img src="docs/ru/profiles.png" alt="Профили" width="420"></td>
    <td>
      <h3>💾 Профили</h3>
      Несколько настроек — <i>Работа</i>, <i>Поездка</i>, <i>Игры</i> — переключаются
      в один клик. <b>Загрузка, сохранение и передача</b> профиля файлом JSON.
    </td>
  </tr>
  <tr>
    <td><img src="docs/ru/zones.png" alt="Часовые пояса" width="420"></td>
    <td>
      <h3>🌍 Независимость</h3>
      <b>400+ часовых поясов</b> IANA с поиском. Регион и часовой пояс Windows
      не трогаются — часы просто показывают время другого города.
    </td>
  </tr>
  <tr>
    <td><img src="docs/ru/bar.png" alt="Панель задач" width="420"></td>
    <td>
      <h3>⚡ Оптимизация</h3>
      <b>~0 % ЦП в покое</b>, даже на слабых машинах. Часы следуют за
      автоскрываемой панелью и не перерисовываются, пока текст не изменился.
    </td>
  </tr>
</table>

## Установка

1. Скачайте **`Region-Free-Clock-Setup-x.y.z.exe`** из
   [Releases](https://github.com/Makeshift-Monkey/Region-Free-Clock/releases).
2. Запустите — установка для текущего пользователя, **без прав администратора**,
   в `%LOCALAPPDATA%\Programs\Region-Free Clock`.
3. При первом запуске часы встают ровно над часами Windows.

**Portable:** скачайте `Region-Free-Clock-portable-x.y.z.zip`, распакуйте и запустите
`Region-Free-Clock.exe`.

**Требования:** Windows 10 x64. Windows 11 пока не поддерживается —
см. [issue #1](https://github.com/Makeshift-Monkey/Region-Free-Clock/issues/1).

## Использование

| Действие | Результат |
| --- | --- |
| Перетаскивание ЛКМ | Переместить часы (если не закреплено) |
| Край или угол | Изменить размер (если не закреплено) |
| Двойной клик | Настройки |
| ПКМ | Меню: настройки, закрепить, подогнать под часы Windows, выход |
| Наведение | Подсказка: системное время и выбранный пояс |

В настройках три вкладки:

- **Внешний вид** — часовой пояс, формат `strftime`, шрифт, размер, цвета,
  прозрачность фона, шрифт подсказки.
- **Окно** — размер, позиция, закрепление, следование за панелью, автозапуск,
  **Подогнать под часы Windows**.
- **Доп. поля** — формат, сторона, выравнивание, шрифт, размер, цвет и прозрачность
  для каждого поля.

Панель профилей над вкладками: добавить (`+`), переименовать (`✎`), удалить (`✕`),
сбросить (`↺`), загрузить (`↓`), сохранить (`↑`), поделиться (`↗`). Профиль хранит
**все** настройки, включая положение и доп. поля.

## Как это работает

- Окно без рамки с попиксельной прозрачностью встраивается в панель задач
  (`SetParent(Shell_TrayWnd)`), поэтому едет вместе с ней и рисуется поверх трея.
- `SHAppBarMessage` и `GetWindowRect` дают «домашний» и текущий прямоугольник
  панели — по ним отслеживается анимация автоскрытия.
- `SetWinEventHook` с фильтром по `explorer.exe` поднимает оверлей, когда появляются
  превью или flyout.
- **Подогнать под часы Windows** измеряет `TrayClockWClass`, применяет эталонные
  отступы и масштабирует их под ваш DPI, край панели и метрики шрифта — оверлей
  перекрывает часы, но не залезает на индикатор языка.

Системные настройки не меняются, в Explorer ничего не внедряется.

## Сборка из исходников

```powershell
python -m pip install PySide6 tzdata pyinstaller pillow
python tools\make_icon.py
python tools\make_hero.py
python tools\make_screenshot.py
python -m PyInstaller --noconfirm --clean region-free-clock.spec
```

Установщик (нужен [Inno Setup 6/7](https://jrsoftware.org/isinfo.php)):

```powershell
ISCC.exe installer\region-free-clock.iss
```

Запуск без сборки:

```powershell
python clock_overlay.py
```

Настройки — в `%APPDATA%\RegionFreeClock\config.json` (профили + язык).

## Известные ограничения

- Windows 11 пока не поддерживается (другая реализация панели задач).
- Обрабатывается только основная панель задач; панели на втором мониторе — нет.
- Установщик не подписан, поэтому SmartScreen может предупредить при первом
  запуске (*Подробнее → Выполнить в любом случае*).

## Участие

Баги и пожелания — в [issues](https://github.com/Makeshift-Monkey/Region-Free-Clock/issues).
Для правок кода: fork, ветка, pull request. В отчётах указывайте сборку Windows и
положение панели (слева/справа/сверху/снизу).

## Лицензия

[MIT](LICENSE). Внутри — Qt for Python (PySide6) под LGPL-3.0, см.
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) и
[LICENSE.LGPL3.txt](LICENSE.LGPL3.txt).
