# Changelog

All notable changes to this project will be documented in this file.

The format is a modified version of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
- `Added` - for new features.
- `Changed ` - for changes in existing functionality.
- `Improved` - for enhancement or optimization in existing functionality.
- `Removed` - for now removed features.
- `Fixed` - for any bug fixes.
- `Other` - for technical stuff.

## [Unreleased]
### Added
- Add experimental high quality reader renderer (Settings → Advanced → Use high quality renderer) with better image scaling, page transition animations, dual page view and display cutout handling ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3388](https://github.com/mihonapp/mihon/pull/3388))
  - Match background and transition page colors to the old reader ([@AntsyLich](https://github.com/AntsyLich)) ([#3765](https://github.com/mihonapp/mihon/pull/3765))
  - Support the Fit width, Fit height and Original size scale types and the zoom start position ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3801](https://github.com/mihonapp/mihon/pull/3801))
  - Fix preloading and navigation across chapters, and right-to-left navigation ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3823](https://github.com/mihonapp/mihon/pull/3823))
  - Add a "None" page transition and fix the background color of animated images ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3843](https://github.com/mihonapp/mihon/pull/3843))
  - Improve transition and error pages, dual page animations and border cropping ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3852](https://github.com/mihonapp/mihon/pull/3852))
  - Fix navigation directions and long strip bounds, and fade in loaded pages ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3870](https://github.com/mihonapp/mihon/pull/3870))
  - Add a "Page flip" transition, a long strip minimum width setting and separate dual page settings, and show wide pages on their own in dual page view ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3886](https://github.com/mihonapp/mihon/pull/3886))
  - Fix freezes and running out of memory when jumping between pages with the slider ([@Danidukiyu](https://github.com/Danidukiyu)) ([#3872](https://github.com/mihonapp/mihon/pull/3872))
  - Add HDR, ICC color profile and EXIF orientation support ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3933](https://github.com/mihonapp/mihon/pull/3933))
  - Add a page gap setting for long strip with gaps and a "Disable zoom out" setting for long strip modes ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3933](https://github.com/mihonapp/mihon/pull/3933))
  - Fix a crash on Android 15 and long strip progress and background color ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3949](https://github.com/mihonapp/mihon/pull/3949))
  - Keep the reader menu open while moving through pages with the slider ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3956](https://github.com/mihonapp/mihon/pull/3956))
  - Show pages progressively while they download ([@wwww-wwww](https://github.com/wwww-wwww)) ([#4023](https://github.com/mihonapp/mihon/pull/4023))
  - Lower memory use for animated images and support cropping borders in long strip ([@wwww-wwww](https://github.com/wwww-wwww)) ([#4029](https://github.com/mihonapp/mihon/pull/4029))
  - Pair more wide pages in dual page view by comparing them with neighbouring pages ([@wwww-wwww](https://github.com/wwww-wwww)) ([#4051](https://github.com/mihonapp/mihon/pull/4051))
- Display extension store icon in the extension store list if provided ([@hazptr](https://github.com/hazptr)) ([#4368](https://github.com/mihonapp/mihon/pull/4368))
- Support zooming in and out in the reader with Ctrl + mouse wheel ([@AntsyLich](https://github.com/AntsyLich))
- Scroll or turn pages on their own in the reader, at a set speed, from controls in the reader menu (Settings → Reader → Auto scroll) ([@Guzmazow](https://github.com/Guzmazow), [@AntsyLich](https://github.com/AntsyLich)) ([#2291](https://github.com/mihonapp/mihon/pull/2291))
- Allow excluding chapters with no scanlator listed, shown as "Unknown" in the scanlator filter ([@AntsyLich](https://github.com/AntsyLich))
- Add predictive back animations based on AOSP ([@AntsyLich](https://github.com/AntsyLich))
  - Fix predictive back animation not working on devices with ColorOS 17 ([@AntsyLich](https://github.com/AntsyLich))
- Show the total chapter count of completed or cancelled series on MangaBaka ([@AntsyLich](https://github.com/AntsyLich)) ([#4229](https://github.com/mihonapp/mihon/pull/4229))
- Support MangaBaka default status preference ("Plan To Read" or "Considering") ([@MajorTanya](https://github.com/MajorTanya)) ([#4434](https://github.com/mihonapp/mihon/pull/4434))
- Read the volume, language, reading direction and several translators from ComicInfo.xml in local source, and write them when downloading chapters ([@AntsyLich](https://github.com/AntsyLich))
- Let extensions decode images with the app's image decoder ([@hazptr](https://github.com/hazptr)) ([#4152](https://github.com/mihonapp/mihon/pull/4152))
- Add a setting for the highest content rating extensions should show (Settings → Browse → Highest content rating for extensions) ([@AntsyLich](https://github.com/AntsyLich))
- Show a thumbnail next to each chapter when the source provides one, which can be turned on per entry in the chapter settings' Display tab ([@AntsyLich](https://github.com/AntsyLich), [@Secozzi](https://github.com/Secozzi)) ([#4260](https://github.com/mihonapp/mihon/pull/4260))

### Changed
- Use a new decoder for images Android can't decode itself, like AVIF, JPEG XL and HEIF, and support JPEG 2000 images ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3786](https://github.com/mihonapp/mihon/pull/3786))
- Keep online chapters cached for a day instead of up to a size limit ([@AntsyLich](https://github.com/AntsyLich))
- Apply the reader's grayscale and inverted colors to pages only, not to transition, loading and error pages ([@AntsyLich](https://github.com/AntsyLich))
- Use the installed WebView's Chrome version in the default user agent ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#4224](https://github.com/mihonapp/mihon/pull/4224))
- Match Komga, Kavita and Suwayomi enhanced trackers to their sources by source ID instead of class name ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#4419](https://github.com/mihonapp/mihon/pull/4419))
- Use Material3 ModalBottomSheet instead of a vendored one for phones in AdaptiveSheet ([@AntsyLich](https://github.com/AntsyLich))
  - Fix delay when opening the tracker sheet ([@AntsyLich](https://github.com/AntsyLich))

### Improved
- Download the page being read first in online chapters ([@wwww-wwww](https://github.com/wwww-wwww), [@AntsyLich](https://github.com/AntsyLich))
- Load ahead only in the chapter being read so it loads sooner, and download an adjacent chapter's pages only near it ([@AntsyLich](https://github.com/AntsyLich))
- Scroll smoothly with the mouse wheel in long strip, instead of jumping with each notch ([@AntsyLich](https://github.com/AntsyLich))
- Scroll smoothly with the volume and arrow keys in long strip, and keep scrolling while one is held ([@AntsyLich](https://github.com/AntsyLich))
- Use less CPU while a page loads in the reader ([@jaebaek](https://github.com/jaebaek)) ([#4450](https://github.com/mihonapp/mihon/pull/4450))

### Removed
- Remove "Custom hardware bitmap threshold" and "Custom display profile" advanced settings ([@wwww-wwww](https://github.com/wwww-wwww)) ([#3786](https://github.com/mihonapp/mihon/pull/3786))
- Drop support for extensions built for extension library 1.4 ([@AntsyLich](https://github.com/AntsyLich))
- Remove the "Refresh library covers" advanced setting, since a library update with "Automatically refresh metadata" turned on does the same ([@AntsyLich](https://github.com/AntsyLich))

### Fixed
- Fix extension settings showing duplicate entries after the app is restored from the background ([@AntsyLich](https://github.com/AntsyLich))
- Fix online pages sometimes never loading after jumping away and back while they downloaded ([@wwww-wwww](https://github.com/wwww-wwww), [@AntsyLich](https://github.com/AntsyLich))
- Fix online chapters downloading from their first page instead of the page they open on ([@wwww-wwww](https://github.com/wwww-wwww), [@AntsyLich](https://github.com/AntsyLich))
- Fix crashes or missing entries in lists such as the download queue, History, Upcoming, search results and the extension list ([@AntsyLich](https://github.com/AntsyLich))
- Fix crashes when no app can open a link, pick a file, share or open device settings; a message is shown instead ([@AntsyLich](https://github.com/AntsyLich))
- Fix a rare crash when opening or scrolling a scroll wheel picker, such as the tracking chapter or score picker ([@AntsyLich](https://github.com/AntsyLich))
- Fix "Open in WebView" ignoring a source's own user agent ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#4374](https://github.com/mihonapp/mihon/pull/4374))
- Fix sites in WebView that need third-party cookies, such as embedded logins or captchas, not working as they do in Chrome ([@Starmania](https://github.com/Starmania)) ([#4372](https://github.com/mihonapp/mihon/pull/4372))
- Fix some sites telling WebView apart from Chrome and blocking it or showing extra checks ([@Starmania](https://github.com/Starmania)) ([#4372](https://github.com/mihonapp/mihon/pull/4372))
- Fix the reader's back arrow closing the app when a chapter is opened from a notification; it now goes to the entry instead ([@AntsyLich](https://github.com/AntsyLich))
- Fix a tracked entry's status and dates in the app not changing after reading a chapter until the tracker was refreshed ([@AntsyLich](https://github.com/AntsyLich))
- Fix "Cover saved" showing when saving a cover that hadn't loaded yet; it now says saving failed ([@AntsyLich](https://github.com/AntsyLich))
- Fix no error being shown when the list of extension languages fails to load ([@AntsyLich](https://github.com/AntsyLich))
- Fix Mihon failing to link to Comick entries with decimal ratings from imports (e.g. from MU) ([@MajorTanya](https://github.com/MajorTanya)) ([#4404](https://github.com/mihonapp/mihon/pull/4404))
- Fix Komga tracker not finding entries when the Komga source uses an API key ([@hazptr](https://github.com/hazptr)) ([#4314](https://github.com/mihonapp/mihon/pull/4314))
- Fix Komga tracking breaking after the Komga server address changes ([@hazptr](https://github.com/hazptr)) ([#4314](https://github.com/mihonapp/mihon/pull/4314))
- Fix a backup made within a minute of another not following the usual file name format ([@ama6erry](https://github.com/ama6erry)) ([#4403](https://github.com/mihonapp/mihon/pull/4403))
- Fix the theme, dark mode and pure black settings from a restored backup only applying after restarting the app ([@AntsyLich](https://github.com/AntsyLich))
- Fix long text not scrolling while moving the cursor in category names, text settings, source filters and the extra migration search ([@AntsyLich](https://github.com/AntsyLich))
- Fix a crash when opening a link to an entry from a source that leaves out the entry's title ([@jobobby04](https://github.com/jobobby04))
- Fix a crash when turning past a wide page or leaving the reader just as "Automatically zoom into wide images" was about to zoom in ([@jobobby04](https://github.com/jobobby04))
- Fix a rare case where restoring a backup could fail just after it started ([@kaiserbh](https://github.com/kaiserbh))
- Fix saving a cover or page failing on Android 9 and below because storage permission was never asked for ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3106](https://github.com/mihonapp/mihon/pull/3106))
- Fix a failed download only saying "Unknown error" when its CBZ file couldn't be created ([@null2264](https://github.com/null2264))
- Fix MyAnimeList results in tracker search showing no cover when only a smaller one is available ([@null2264](https://github.com/null2264))
- Fix MangaUpdates wish-list entries showing chapter 1 as read, which kept reading chapter 1 from moving them to Reading ([@cuong-tran](https://github.com/cuong-tran), [@AntsyLich](https://github.com/AntsyLich))
- Fix global search hiding one of two sources that share a name and language ([@cuong-tran](https://github.com/cuong-tran))
- Fix the reader's chapter navigator going under the navigation buttons or display cutout in landscape ([@cuong-tran](https://github.com/cuong-tran))
- Fix the keyboard staying open or opening again after searching from a search bar ([@cuong-tran](https://github.com/cuong-tran))
- Fix an extension install sometimes ending too early after a previous one failed or was cancelled ([@cuong-tran](https://github.com/cuong-tran))
- Fix a failed Cloudflare check sometimes counting as solved on older WebView versions ([@cuong-tran](https://github.com/cuong-tran))
- Fix the Kavita tracker crashing when a Kavita source is missing, and staying logged out after a failed login until restarting the app ([@cuong-tran](https://github.com/cuong-tran))
- Fix settings search results showing their path in the wrong order in right-to-left languages ([@ama6erry](https://github.com/ama6erry)) ([#4413](https://github.com/mihonapp/mihon/pull/4413))
- Fix wrong plural wording in some messages, such as "1 files deleted" after clearing the chapter cache ([@ama6erry](https://github.com/ama6erry)) ([#4420](https://github.com/mihonapp/mihon/pull/4420))
- Fix a "Can't toast on a thread" error showing instead of "Failed to bypass Cloudflare" when WebView is out of date, and the message asking to update WebView not showing ([@YaboTheBoss](https://github.com/YaboTheBoss)) ([#4418](https://github.com/mihonapp/mihon/pull/4418))
- Fix the keyboard covering the bottom of sheets with a text field, such as tracker search, on tablets and in landscape ([@hazptr](https://github.com/hazptr)) ([#4385](https://github.com/mihonapp/mihon/pull/4385))
- Fix sheets, such as the migration options, being cut off at both sides when the tablet layout is used on a narrow screen, such as a phone in portrait ([@AntsyLich](https://github.com/AntsyLich))
- Fix sheets on tablets vanishing at once instead of fading out when closed by tapping outside or going back ([@AntsyLich](https://github.com/AntsyLich))
- Fix Shikimori login not completing properly ([@MajorTanya](https://github.com/MajorTanya)) ([#4429](https://github.com/mihonapp/mihon/pull/4429))
- Fix sites opened in WebView seeing a phone when a source, or the default user agent setting, asks for a computer or a tablet ([@Starmania](https://github.com/Starmania))

## [v0.21.3] - 2026-10-26
### Added
- Add a Time Format setting to customize how times are displayed ([@MajorTanya](https://github.com/MajorTanya)) ([#4118](https://github.com/mihonapp/mihon/pull/4118))

### Changed
- Update the sources with the most entries first during library updates ([@AntsyLich](https://github.com/AntsyLich)) ([`b8070cd`](https://github.com/mihonapp/mihon/commit/b8070cd))

### Improved
- Create and restore backups faster and with less memory ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken), [@AntsyLich](https://github.com/AntsyLich)) ([`771ba33`](https://github.com/mihonapp/mihon/commit/771ba33))
  - Read backups faster before restoring, and decode each entry only once while restoring ([@AntsyLich](https://github.com/AntsyLich)) ([`3ed83a8`](https://github.com/mihonapp/mihon/commit/3ed83a8))

### Removed
- Remove the "Split tall images" download setting ([@AntsyLich](https://github.com/AntsyLich)) ([`8b9faa3`](https://github.com/mihonapp/mihon/commit/8b9faa3))

### Fixed
- Fixed WebView crashing for sources that set an Origin header ([@AntsyLich](https://github.com/AntsyLich)) ([`5f63c98`](https://github.com/mihonapp/mihon/commit/5f63c98))
- Fixed WebView sending source headers to other sites ([@AntsyLich](https://github.com/AntsyLich)) ([`a01867d`](https://github.com/mihonapp/mihon/commit/a01867d))
- Fixed downloads not showing for entries of a source sharing its name with another source ([@AntsyLich](https://github.com/AntsyLich)) ([`deeb9b2`](https://github.com/mihonapp/mihon/commit/deeb9b2))
- Fixed covers reloading when removing an entry from the library ([@AntsyLich](https://github.com/AntsyLich)) ([`a424282`](https://github.com/mihonapp/mihon/commit/a424282))
- Fixed the More tab icon pausing and then bouncing back when leaving the tab ([@AntsyLich](https://github.com/AntsyLich)) ([`2ca6961`](https://github.com/mihonapp/mihon/commit/2ca6961))
- Fixed Shizuku extension installer being unavailable with Sui ([@AntsyLich](https://github.com/AntsyLich)) ([`bd2ada2`](https://github.com/mihonapp/mihon/commit/bd2ada2))

## [v0.21.2] - 2026-10-13
### Fixed
- Fix long floating point numbers showing up in Comick progress ([@MajorTanya](https://github.com/MajorTanya)) ([#4090](https://github.com/mihonapp/mihon/pull/4090))
- Fixed updating from v0.20.x failing when the database had duplicate history or tracking entries, or damaged indexes ([@AntsyLich](https://github.com/AntsyLich)) ([`ea2b73a`](https://github.com/mihonapp/mihon/commit/ea2b73a))
- Fixed a crash when a back gesture was still in progress as the reader or a dialog closed ([@AntsyLich](https://github.com/AntsyLich)) ([`43de88c`](https://github.com/mihonapp/mihon/commit/43de88c))
- Fixed Kitsu login and other requests that send data failing with "Failed to bypass Cloudflare" ([@AntsyLich](https://github.com/AntsyLich)) ([`7ae858e`](https://github.com/mihonapp/mihon/commit/7ae858e))
- Fixed tracker start date being off by a day when adding tracking to an entry with read history in some timezones ([@hazptr](https://github.com/hazptr)) ([#4049](https://github.com/mihonapp/mihon/pull/4049))
- Fixed the paged reader crashing when moving to another chapter after a wide page of a neighbouring chapter was split ([@AntsyLich](https://github.com/AntsyLich)) ([`3156b4a`](https://github.com/mihonapp/mihon/commit/3156b4a))
- Fixed a crash when opening the filters of a source with an invalid filter ([@AntsyLich](https://github.com/AntsyLich)) ([`c9e1b6e`](https://github.com/mihonapp/mihon/commit/c9e1b6e))
- Fixed a crash when installing an extension on a device where the system installer can't ask for confirmation ([@AntsyLich](https://github.com/AntsyLich)) ([`2df48e1`](https://github.com/mihonapp/mihon/commit/2df48e1))
- Fixed a crash when tapping in the long strip reader as it closed ([@AntsyLich](https://github.com/AntsyLich)) ([`c371d63`](https://github.com/mihonapp/mihon/commit/c371d63))
- Fixed chapters downloaded before v0.21.0 showing as not downloaded when their name started with a space or dot, was long, or had a non-ASCII scanlator ([@AntsyLich](https://github.com/AntsyLich)) ([`f0f1e4d`](https://github.com/mihonapp/mihon/commit/f0f1e4d))
- Fixed slowdowns and running out of memory when many requests to a site hit a Cloudflare challenge at once ([@tigeryu8900](https://github.com/tigeryu8900), [@AntsyLich](https://github.com/AntsyLich)) ([`5a5ff22`](https://github.com/mihonapp/mihon/commit/5a5ff22))

## [v0.21.1] - 2026-10-12
### Fixed
- Fixed refreshing chapters failing with the app language set to Arabic or another language with its own digits ([@AntsyLich](https://github.com/AntsyLich)) ([`8457fb9`](https://github.com/mihonapp/mihon/commit/8457fb9))
- Fixed a crash on launch on some Samsung devices running Android 9 to 11 ([@AntsyLich](https://github.com/AntsyLich)) ([`abb126a`](https://github.com/mihonapp/mihon/commit/abb126a))
- Fixed the start and resume button going under the taskbar on tablets ([@AntsyLich](https://github.com/AntsyLich)) ([`c279291`](https://github.com/mihonapp/mihon/commit/c279291))
- Fixed a crash when updating an extension while others were installing ([@AntsyLich](https://github.com/AntsyLich)) ([`07b9fb6`](https://github.com/mihonapp/mihon/commit/07b9fb6))
- Fixed library entries without a date added getting their last update time as date added when updating from v0.20.x ([@AntsyLich](https://github.com/AntsyLich)) ([`6dffca1`](https://github.com/mihonapp/mihon/commit/6dffca1))
- Fixed the app closing when WebView's page process crashed ([@AntsyLich](https://github.com/AntsyLich)) ([`649fc83`](https://github.com/mihonapp/mihon/commit/649fc83))
- Fixed installing or updating an extension sometimes cancelling the install of another one ([@AntsyLich](https://github.com/AntsyLich)) ([`ae749bb`](https://github.com/mihonapp/mihon/commit/ae749bb))
- Fixed updating from v0.20.x taking up to hours on libraries with many duplicate entries ([@AntsyLich](https://github.com/AntsyLich)) ([`a999e49`](https://github.com/mihonapp/mihon/commit/a999e49))
- Fixed the app staying on the updating screen for good when updating its data failed, it now shows what went wrong, and updating failing on leftover data of deleted entries ([@AntsyLich](https://github.com/AntsyLich)) ([`9dbb714`](https://github.com/mihonapp/mihon/commit/9dbb714))
- Fixed library updates ignoring the smart update restrictions for entries whose details were never fetched ([@AntsyLich](https://github.com/AntsyLich)) ([`010ac71`](https://github.com/mihonapp/mihon/commit/010ac71))
- Fixed resuming a chapter sometimes opening the next chapter partway through, and saving progress to it, in the right to left reader ([@AntsyLich](https://github.com/AntsyLich)) ([`51b61a3`](https://github.com/mihonapp/mihon/commit/51b61a3))

## [v0.21.0] - 2026-10-12
### Added
- Add `id:` prefix search to remaining trackers (AniList, Bangumi, Kitsu, MangaUpdates, Shikimori, and Hikka) ([@MajorTanya](https://github.com/MajorTanya), [@BrutuZ](https://github.com/BrutuZ)) ([#3776](https://github.com/mihonapp/mihon/pull/3776))
  - Allow `id:` to search for slugs on Kitsu ([@MajorTanya](https://github.com/MajorTanya)) ([#3792](https://github.com/mihonapp/mihon/pull/3792))
- Add support for using the user's chosen rating system for Kitsu ([@MajorTanya](https://github.com/MajorTanya)) ([#3818](https://github.com/mihonapp/mihon/pull/3818))
  - Fix a crash after logging in to Kitsu caused by the rating system's letter case ([@Secozzi](https://github.com/Secozzi)) ([#3887](https://github.com/mihonapp/mihon/pull/3887))
- Add option to keep loading installed extensions regardless of the allowed content warnings ([@AntsyLich](https://github.com/AntsyLich)) ([#3952](https://github.com/mihonapp/mihon/pull/3952))
- Read chapter dates from the Year, Month, and Day fields of ComicInfo.xml in local source, and write them when downloading chapters ([@MajorTanya](https://github.com/MajorTanya)) ([#3967](https://github.com/mihonapp/mihon/pull/3967))
  - Fix wrongly padded years and months above 12 in local source dates ([@MajorTanya](https://github.com/MajorTanya)) ([#3970](https://github.com/mihonapp/mihon/pull/3970))
- Add refresh buttons to trackers in Settings to update displayed usernames & rating systems (where supported) ([@MajorTanya](https://github.com/MajorTanya)) ([#3828](https://github.com/mihonapp/mihon/pull/3828))
- Add option to turn off the hash suffix in downloaded chapter folder names (Settings → Advanced). It stays on for existing installs ([@choppeh](https://github.com/choppeh), [@AntsyLich](https://github.com/AntsyLich)) ([#3966](https://github.com/mihonapp/mihon/pull/3966))
  - Fixed downloads not being found when the scanlator name contains a "/" ([@AntsyLich](https://github.com/AntsyLich)) ([`a5d584e`](https://github.com/mihonapp/mihon/commit/a5d584e))
- Show a screen while the app migrates its data after an update ([@AntsyLich](https://github.com/AntsyLich)) ([`fd4f73c`](https://github.com/mihonapp/mihon/commit/fd4f73c))
  - Keep the screen up for at least a second so it doesn't just flash by ([@AntsyLich](https://github.com/AntsyLich)) ([`b454c1b`](https://github.com/mihonapp/mihon/commit/b454c1b))
- Add option to skip an app update version ([@AntsyLich](https://github.com/AntsyLich)) ([`fc20410`](https://github.com/mihonapp/mihon/commit/fc20410))
- Add support for [Comick](https://comick.dev) tracker ([@MajorTanya](https://github.com/MajorTanya)) ([#4056](https://github.com/mihonapp/mihon/pull/4056))

### Changed
- Download app updates from the update screen instead of a background job, and remove the "App updates" notification channel ([@AntsyLich](https://github.com/AntsyLich)) ([#3707](https://github.com/mihonapp/mihon/pull/3707))
- Switch app icons to Material Symbols ([@AntsyLich](https://github.com/AntsyLich)) ([#3873](https://github.com/mihonapp/mihon/pull/3873))
  - Use the filled icon for the library continue reading button ([@AntsyLich](https://github.com/AntsyLich)) ([`34a33ed`](https://github.com/mihonapp/mihon/commit/34a33ed))
  - Move notification, launcher shortcut, bottom navigation and reading mode icons to Material Symbols, bring back filled icons where the switch dropped them, and show a compact grid icon for the compact display modes ([@AntsyLich](https://github.com/AntsyLich)) ([#4057](https://github.com/mihonapp/mihon/pull/4057))
- Replace the NSFW sources toggle with allowed content warnings (Safe, Mixed, 18+) for extensions ([@AntsyLich](https://github.com/AntsyLich)) ([#3951](https://github.com/mihonapp/mihon/pull/3951))
- Restoring a backup over an existing library now keeps existing entry details, the furthest read progress and the earliest date added ([@AntsyLich](https://github.com/AntsyLich)) ([`c67a33f`](https://github.com/mihonapp/mihon/commit/c67a33f))
- Install and update extensions only from a repo whose signing key matches the extension, and reject downloaded extensions not signed with their repo's key ([@AntsyLich](https://github.com/AntsyLich)) ([`0938411`](https://github.com/mihonapp/mihon/commit/0938411))
  - Keep the repo shown for an installed extension current when repos are renamed or removed ([@AntsyLich](https://github.com/AntsyLich)) ([`09edf7d`](https://github.com/mihonapp/mihon/commit/09edf7d))
- Show the repo name in extension details, opening the repo's website, instead of the "Open source repo" button ([@AntsyLich](https://github.com/AntsyLich)) ([#3955](https://github.com/mihonapp/mihon/pull/3955))
- Rework the database schema, merging duplicate entries and chapters left by older versions. The merge can't be undone, so create a backup before updating ([@AntsyLich](https://github.com/AntsyLich)) ([#3805](https://github.com/mihonapp/mihon/pull/3805))
  - Fixed restoring a backup failing on entries that list a category or excluded scanlator twice ([@AntsyLich](https://github.com/AntsyLich)) ([#4022](https://github.com/mihonapp/mihon/pull/4022))
- List MangaBaka first among trackers ([@AntsyLich](https://github.com/AntsyLich)) ([`dd46413`](https://github.com/mihonapp/mihon/commit/dd46413))
- Show a wavy progress ring while a chapter downloads ([@AntsyLich](https://github.com/AntsyLich)) ([`e562a9b`](https://github.com/mihonapp/mihon/commit/e562a9b))
- Show a confirmation dialog when unfavoriting manga from the manga screen ([@WizaHX](https://github.com/WizaHX)) ([#4073](https://github.com/mihonapp/mihon/pull/4073))

### Improved
- Show the updates and upcoming filter icon as active when filtering by category, or by hidden excluded scanlators in updates ([@Secozzi](https://github.com/Secozzi)) ([#3772](https://github.com/mihonapp/mihon/pull/3772))
- Load extensions in the background to speed up app startup ([@AntsyLich](https://github.com/AntsyLich)) ([#3788](https://github.com/mihonapp/mihon/pull/3788))
  - Wait for extensions to load before listing sources, so lists and global search aren't empty right after launch ([@AntsyLich](https://github.com/AntsyLich)) ([#3841](https://github.com/mihonapp/mihon/pull/3841))
- Show scores in MangaUpdates search results (and authors for `id:` prefix searches) ([@MajorTanya](https://github.com/MajorTanya)) ([#3795](https://github.com/mihonapp/mihon/pull/3795))
- Remove whitespace from MAL and MB `id:` prefix search inputs before searching ([@MajorTanya](https://github.com/MajorTanya)) ([#3793](https://github.com/mihonapp/mihon/pull/3793))
- Detect Cloudflare challenges with Cloudflare's `cf-mitigated` header, and fail sooner when a challenge needs user interaction instead of waiting for the timeout ([@tigeryu8900](https://github.com/tigeryu8900)) ([#3842](https://github.com/mihonapp/mihon/pull/3842))
- Show a helpful error message for expired AniList credentials ([@MajorTanya](https://github.com/MajorTanya)) ([#3888](https://github.com/mihonapp/mihon/pull/3888))
- Show installed extensions that couldn't be loaded, with the reason and a copyable stack trace ([@AntsyLich](https://github.com/AntsyLich)) ([#3953](https://github.com/mihonapp/mihon/pull/3953))
- Apply extension trust, repo and content warning changes without restarting the app ([@AntsyLich](https://github.com/AntsyLich)) ([#3954](https://github.com/mihonapp/mihon/pull/3954))
- Use the system document picker when selecting a backup to restore ([@MajorTanya](https://github.com/MajorTanya)) ([#3948](https://github.com/mihonapp/mihon/pull/3948))
- Offer updates for installed extensions that aren't loaded ([@AntsyLich](https://github.com/AntsyLich)) ([`2d86a70`](https://github.com/mihonapp/mihon/commit/2d86a70))
- Show available extension updates on the Browse badge and in the Extensions tab right after launch ([@AntsyLich](https://github.com/AntsyLich)) ([`4f33486`](https://github.com/mihonapp/mihon/commit/4f33486))
- Show which repo an extension comes from in the extensions list, and list an extension once for each repo signing key offering it ([@AntsyLich](https://github.com/AntsyLich)) ([#3955](https://github.com/mihonapp/mihon/pull/3955))
- Speed up loading the library on large libraries ([@AntsyLich](https://github.com/AntsyLich)) ([#3805](https://github.com/mihonapp/mihon/pull/3805))
- Speed up history, updates, the updates widget and browse on large libraries ([@AntsyLich](https://github.com/AntsyLich)) ([#4022](https://github.com/mihonapp/mihon/pull/4022))
- Reduce lag when dragging sliders in settings ([@AntsyLich](https://github.com/AntsyLich)) ([`9409740`](https://github.com/mihonapp/mihon/commit/9409740))
- Speed up refreshing the library when returning to it ([@AntsyLich](https://github.com/AntsyLich)) ([`f027de8`](https://github.com/mihonapp/mihon/commit/f027de8))
- Download a source's chapters faster by starting the next one while the current one finishes ([@AntsyLich](https://github.com/AntsyLich)) ([`730e43f`](https://github.com/mihonapp/mihon/commit/730e43f))
- Load an entry's cover once when several updates show it ([@AntsyLich](https://github.com/AntsyLich)) ([`1f85a5a`](https://github.com/mihonapp/mihon/commit/1f85a5a))
- Speed up the entry details chapter list on entries with many chapters, and the updates list when many chapters are queued for download ([@AntsyLich](https://github.com/AntsyLich)) ([`fb8e640`](https://github.com/mihonapp/mihon/commit/fb8e640))
  - Speed up checking which chapters are downloaded ([@AntsyLich](https://github.com/AntsyLich)) ([`6a32938`](https://github.com/mihonapp/mihon/commit/6a32938))
- Stop the entry details screen from refreshing its chapter list in the background while reading ([@AntsyLich](https://github.com/AntsyLich)) ([`7ff9776`](https://github.com/mihonapp/mihon/commit/7ff9776))
- Speed up opening the library on large libraries by loading tracker entries only for tracker filters and sorting ([@AntsyLich](https://github.com/AntsyLich)) ([`940272f`](https://github.com/mihonapp/mihon/commit/940272f))
- Speed up the library query on large libraries ([@AntsyLich](https://github.com/AntsyLich)) ([`5df78e3`](https://github.com/mihonapp/mihon/commit/5df78e3))
- Speed up the statistics screen on large libraries ([@AntsyLich](https://github.com/AntsyLich)) ([`179bfac`](https://github.com/mihonapp/mihon/commit/179bfac))
- Find settings by their group heading in settings search ([@kaosjammo](https://github.com/kaosjammo), [@AntsyLich](https://github.com/AntsyLich)) ([#4044](https://github.com/mihonapp/mihon/pull/4044))
- Predict the next library update from release patterns such as fixed weekdays or a day of the month, ignore chapters dated in the future, and include the predicted date in backups ([@AntsyLich](https://github.com/AntsyLich)) ([`2923816`](https://github.com/mihonapp/mihon/commit/2923816))
  - Also follow two days of the month, a weekday of the month, releases in batches and breaks between seasons, and never wait more than 28 days between checks ([@AntsyLich](https://github.com/AntsyLich)) ([`ba44815`](https://github.com/mihonapp/mihon/commit/ba44815))
- Recognize chapter numbers more accurately by looking at neighbouring chapters, and stop taking volume numbers or numbers every chapter name shares as the chapter number ([@AntsyLich](https://github.com/AntsyLich)) ([`e42e010`](https://github.com/mihonapp/mihon/commit/e42e010))
- Move blocking work off the main thread across the app for fewer freezes and stutters ([@AntsyLich](https://github.com/AntsyLich)) ([#4068](https://github.com/mihonapp/mihon/pull/4068))
- Load reader pages in parallel and preload the rest of the chapter and the next chapter, with a "Load ahead only on Wi-Fi" setting to save mobile data ([@AntsyLich](https://github.com/AntsyLich)) ([#2986](https://github.com/mihonapp/mihon/pull/2986))
- Cache extension and source icons so lists show them faster ([@AntsyLich](https://github.com/AntsyLich)) ([`b15af71`](https://github.com/mihonapp/mihon/commit/b15af71))
- Keep screens loaded while they're hidden so switching back to them is faster ([@AntsyLich](https://github.com/AntsyLich)) ([#4071](https://github.com/mihonapp/mihon/pull/4071))
- Speed up the migration list, the extensions list and settings search ([@AntsyLich](https://github.com/AntsyLich)) ([#4071](https://github.com/mihonapp/mihon/pull/4071))
- Cancel the previous tracker search when searching again ([@AntsyLich](https://github.com/AntsyLich)) ([#4071](https://github.com/mihonapp/mihon/pull/4071))
- Do less background work while reading, downloading and updating the library, and when no updates widget is placed ([@AntsyLich](https://github.com/AntsyLich)) ([#4071](https://github.com/mihonapp/mihon/pull/4071))
- Speed up loading extension repos at startup ([@AntsyLich](https://github.com/AntsyLich)) ([`8066b8d`](https://github.com/mihonapp/mihon/commit/8066b8d))
- Speed up opening the entry details screen and showing download progress there and in updates ([@AntsyLich](https://github.com/AntsyLich)) ([`ba16158`](https://github.com/mihonapp/mihon/commit/ba16158))
- Speed up queueing many chapters for download at once ([@AntsyLich](https://github.com/AntsyLich)) ([`f02bf5b`](https://github.com/mihonapp/mihon/commit/f02bf5b))

### Removed
- Remove "Use legacy decoder for long strip reader" advanced setting, since long strip pages no longer load as one big image ([@AntsyLich](https://github.com/AntsyLich))

### Fixed
- Fixed app and extension update check running again on configuration change ([@AntsyLich](https://github.com/AntsyLich)) ([#3708](https://github.com/mihonapp/mihon/pull/3708))
- Fixed MangaBaka user start/finish dates drifting in negative offset timezones ([@MajorTanya](https://github.com/MajorTanya)) ([#3711](https://github.com/mihonapp/mihon/pull/3711))
- Fixed MangaBaka scores being wrong when score step size was set to > 1, and being counted 10 times too high in library sorting by tracker score and in statistics ([@MajorTanya](https://github.com/MajorTanya)) ([#3740](https://github.com/mihonapp/mihon/pull/3740))
- Fixed tracking an entry on Shikimori failing with "Unknown status: 0" when it isn't in your Shikimori list ([@MajorTanya](https://github.com/MajorTanya)) ([#3810](https://github.com/mihonapp/mihon/pull/3810))
- Fixed default category and manga sometimes not getting their category set when restoring a backup ([@Secozzi](https://github.com/Secozzi)) ([#3891](https://github.com/mihonapp/mihon/pull/3891))
- Fixed text between dollar signs disappearing from descriptions and notes ([@renovate](https://github.com/apps/renovate)) ([#3806](https://github.com/mihonapp/mihon/pull/3806))
- Fixed AniList requests failing with rate limit errors by lowering the request rate to AniList's current limit ([@MajorTanya](https://github.com/MajorTanya)) ([#3942](https://github.com/mihonapp/mihon/pull/3942))
- Fixed permission checkboxes not being checked during onboarding if using custom theme ([@Secozzi](https://github.com/Secozzi)) ([#3984](https://github.com/mihonapp/mihon/pull/3984))
- Fixed library search when clicking source name in manga info screen ([@choppeh](https://github.com/choppeh)) ([#4002](https://github.com/mihonapp/mihon/pull/4002))
- Fixed entries being incorrectly marked as duplicates when tracked with some trackers ([@Secozzi](https://github.com/Secozzi)) ([#4008](https://github.com/mihonapp/mihon/pull/4008))
- Fixed the default chapter settings not being applied to entries added to the library from a source by long pressing them ([@AntsyLich](https://github.com/AntsyLich)) ([`f8fff31`](https://github.com/mihonapp/mihon/commit/f8fff31))
- Fixed chapter list updates being partially applied when a refresh fails, and sources that list a chapter twice adding it twice ([@AntsyLich](https://github.com/AntsyLich)) ([`6ee529c`](https://github.com/mihonapp/mihon/commit/6ee529c))
- Fixed downloads of entries from uninstalled extensions sometimes not being recognized ([@AntsyLich](https://github.com/AntsyLich)) ([`0044cc7`](https://github.com/mihonapp/mihon/commit/0044cc7))
- Fixed a removed extension repo coming back when it was removed while repos were refreshing ([@AntsyLich](https://github.com/AntsyLich)) ([`fc5592f`](https://github.com/mihonapp/mihon/commit/fc5592f))
- Fixed being able to rename a category to an empty name ([@AntsyLich](https://github.com/AntsyLich)) ([`8bfa495`](https://github.com/mihonapp/mihon/commit/8bfa495))
- Fixed reading time sometimes being counted twice, and tracker start dates being set to 1970 after removing history ([@AntsyLich](https://github.com/AntsyLich)) ([`553762f`](https://github.com/mihonapp/mihon/commit/553762f))
- Fixed chapters from excluded scanlators failing to open from notifications or links ([@AntsyLich](https://github.com/AntsyLich)) ([`2b4b847`](https://github.com/mihonapp/mihon/commit/2b4b847))
- Fixed queued offline tracker updates being lost when the track was refreshed ([@AntsyLich](https://github.com/AntsyLich)) ([`9a77bae`](https://github.com/mihonapp/mihon/commit/9a77bae))
- Fixed restoring a backup mixing up tracker entries of an entry that was already tracked ([@AntsyLich](https://github.com/AntsyLich)) ([`4b48a84`](https://github.com/mihonapp/mihon/commit/4b48a84))
- Fixed crashes from APIs extensions use being removed from release builds ([@AntsyLich](https://github.com/AntsyLich)) ([`6dfa10f`](https://github.com/mihonapp/mihon/commit/6dfa10f))
- Fixed the download service staying alive after downloads stopped for a network change ([@AntsyLich](https://github.com/AntsyLich)) ([`01d302f`](https://github.com/mihonapp/mihon/commit/01d302f))
- Fixed "database is locked" crashes ([@AntsyLich](https://github.com/AntsyLich)) ([`38e9308`](https://github.com/mihonapp/mihon/commit/38e9308))
  - Use WAL journaling on every device ([@AntsyLich](https://github.com/AntsyLich)) ([`61cd786`](https://github.com/mihonapp/mihon/commit/61cd786))
- Fixed global search leaking threads each time it was opened ([@choppeh](https://github.com/choppeh)) ([#4036](https://github.com/mihonapp/mihon/pull/4036))
- Fixed sources getting stuck loading in global and migration search ([@choppeh](https://github.com/choppeh)) ([#4037](https://github.com/mihonapp/mihon/pull/4037))
- Fixed webtoon reader leaving a gap after zooming in split screen or a resized window ([@AntsyLich](https://github.com/AntsyLich)) ([`d1c5c12`](https://github.com/mihonapp/mihon/commit/d1c5c12))
- Fixed download error notifications showing an old time and the previous warning's text ([@AntsyLich](https://github.com/AntsyLich)) ([`f82a7a6`](https://github.com/mihonapp/mihon/commit/f82a7a6))
- Fixed the paused downloads notification not appearing ([@AntsyLich](https://github.com/AntsyLich)) ([`7aacaa3`](https://github.com/mihonapp/mihon/commit/7aacaa3))
- Fixed duplicate page files and failed downloads after pausing and resuming downloads ([@AntsyLich](https://github.com/AntsyLich)) ([`6490c41`](https://github.com/mihonapp/mihon/commit/6490c41))
- Fixed high CPU use on the entry details and updates screens while many chapters are queued for download ([@AntsyLich](https://github.com/AntsyLich)) ([`9a6dea8`](https://github.com/mihonapp/mihon/commit/9a6dea8))
- Fixed backups dropping the names of sources whose extension isn't installed, which left them blank under missing sources when restoring ([@AntsyLich](https://github.com/AntsyLich)) ([`5910a51`](https://github.com/mihonapp/mihon/commit/5910a51))
- Fixed the updates widget showing "Can't show content" when there are no recent updates or app lock is on ([@AntsyLich](https://github.com/AntsyLich)) ([`76b146f`](https://github.com/mihonapp/mihon/commit/76b146f))
- Fixed a crash when range selecting library entries across categories ([@AntsyLich](https://github.com/AntsyLich)) ([`a6ee4bc`](https://github.com/mihonapp/mihon/commit/a6ee4bc))
- Fixed reader tap navigation not responding after a button press turned into a scroll ([@mujina3](https://github.com/mujina3)) ([#3655](https://github.com/mihonapp/mihon/pull/3655))
- Fixed editing the cover of an entry that isn't in the library saying the cover was updated without changing it, and say to add it to the library first instead ([@quickdesh](https://github.com/quickdesh), [@AntsyLich](https://github.com/AntsyLich)) ([#2265](https://github.com/mihonapp/mihon/pull/2265))
- Fixed downloads of duplicate chapters not being deleted when they were marked as read along with a chapter ([@leodyversemilla07](https://github.com/leodyversemilla07), [@AntsyLich](https://github.com/AntsyLich)) ([#3030](https://github.com/mihonapp/mihon/pull/3030))
- Fixed library updates skipping entries whose details were never fetched ([@NarwhalHorns](https://github.com/NarwhalHorns), [@AntsyLich](https://github.com/AntsyLich)) ([#3179](https://github.com/mihonapp/mihon/pull/3179))
- Fixed every library entry being matched as a duplicate of an entry with a blank title ([@NarwhalHorns](https://github.com/NarwhalHorns), [@AntsyLich](https://github.com/AntsyLich)) ([#3308](https://github.com/mihonapp/mihon/pull/3308))
- Fixed marking chapters as read deleting their downloads in categories excluded from "Delete after reading" ([@mliem2k](https://github.com/mliem2k)) ([#3558](https://github.com/mihonapp/mihon/pull/3558))
- Fixed local source entries missing from global search ([@mugetau](https://github.com/mugetau)) ([#3784](https://github.com/mihonapp/mihon/pull/3784))
- Fixed the Updates screen hiding the last update time and pull to refresh when it has no chapters, and saying there are no recent updates when filters hide them all ([@AMendoza180890](https://github.com/AMendoza180890), [@AntsyLich](https://github.com/AntsyLich)) ([#3790](https://github.com/mihonapp/mihon/pull/3790))
- Fixed downloads of chapters removed by the source getting stuck in the download queue ([@JoJoKorok](https://github.com/JoJoKorok), [@AntsyLich](https://github.com/AntsyLich)) ([#3845](https://github.com/mihonapp/mihon/pull/3845))
- Fixed the stored download index overwriting the startup rescan, which could show downloaded chapters as not downloaded ([@choppeh](https://github.com/choppeh), [@AntsyLich](https://github.com/AntsyLich)) ([#3968](https://github.com/mihonapp/mihon/pull/3968))
- Fixed local chapters no longer being listed after one archive couldn't be read ([@a-biad](https://github.com/a-biad), [@AntsyLich](https://github.com/AntsyLich)) ([#3997](https://github.com/mihonapp/mihon/pull/3997))
- Fixed "Hide missing chapter indicators" not hiding the indicator in chapter headers ([@kaosjammo](https://github.com/kaosjammo)) ([#4039](https://github.com/mihonapp/mihon/pull/4039))
- Fixed a chapter being downloaded a second time when downloads were stopped right as it finished ([@AntsyLich](https://github.com/AntsyLich)) ([`6115783`](https://github.com/mihonapp/mihon/commit/6115783))
- Fixed the chapter selection being cleared when new chapters were downloaded automatically after a refresh ([@AntsyLich](https://github.com/AntsyLich)) ([`a82d27c`](https://github.com/mihonapp/mihon/commit/a82d27c))
- Fixed actions started from a dialog sometimes not running when the dialog closed right away, Kitsu, Shikimori, MangaBaka, Bangumi and Hikka sometimes refreshing their login twice at once, adding an extension repo served over HTTP failing, and cancelling an extension install not stopping its download ([@AntsyLich](https://github.com/AntsyLich)) ([#4068](https://github.com/mihonapp/mihon/pull/4068))
- Fixed the next library update staying "Soon" after new chapters were found, and chapters that came out early, late or were dated earlier by the source pushing the next check back ([@AntsyLich](https://github.com/AntsyLich)) ([`ba44815`](https://github.com/mihonapp/mihon/commit/ba44815))
- Fixed long strip side padding being counted in zoom bounds ([@WizaHX](https://github.com/WizaHX)) ([#4072](https://github.com/mihonapp/mihon/pull/4072))
- Fixed long strip stuttering between pages and using a lot of memory with very tall pages ([@AntsyLich](https://github.com/AntsyLich), [@matheuswr89](https://github.com/matheuswr89))

### Other
- Show "Nightly" instead of "Beta" for preview builds and "FOSS" for FOSS builds in About ([@AntsyLich](https://github.com/AntsyLich)) ([#3760](https://github.com/mihonapp/mihon/pull/3760))
- Migrate Kitsu tracker to Kitsu's GraphQL API ([@MajorTanya](https://github.com/MajorTanya)) ([#3792](https://github.com/mihonapp/mihon/pull/3792))
  - Fixed Kitsu search showing novel results ([@MajorTanya](https://github.com/MajorTanya)) ([#4069](https://github.com/mihonapp/mihon/pull/4069))
- Extensions can only get Application, Context, Json, ProtoBuf, XML, NetworkHelper and JavaScriptEngine from Injekt ([@AntsyLich](https://github.com/AntsyLich)) ([#3965](https://github.com/mihonapp/mihon/pull/3965))
- Use Apollo GraphQL for AniList, Kitsu, Shikimori and Suwayomi tracker APIs ([@MajorTanya](https://github.com/MajorTanya), [@Syer10](https://github.com/Syer10)) ([#3827](https://github.com/mihonapp/mihon/pull/3827))

## [v0.20.4] - 2026-08-05
### Fixed
- Fixed some dates being wrongly shown as "Today" or otherwise closer in time ([@MajorTanya](https://github.com/MajorTanya)) ([#3696](https://github.com/mihonapp/mihon/pull/3696))

## [v0.20.3] - 2026-08-04
### Added
- Add Category filtering for the Updates tab ([@MajorTanya](https://github.com/MajorTanya)) ([#3589](https://github.com/mihonapp/mihon/pull/3589))
- Add Category filtering for the Upcoming calendar ([@MajorTanya](https://github.com/MajorTanya)) ([#3607](https://github.com/mihonapp/mihon/pull/3607))

### Changed
- Update default user agent to Chrome 149 ([@AntsyLich](https://github.com/AntsyLich)) ([#3678](https://github.com/mihonapp/mihon/pull/3678))

### Improved
- Spoof `Sec-CH-UA` client hints in WebView to match the user agent ([@AntsyLich](https://github.com/AntsyLich)) ([#3678](https://github.com/mihonapp/mihon/pull/3678))

### Fixed
- Fixed extension installation with shizuku installer ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#3676](https://github.com/mihonapp/mihon/pull/3676))
- Fixed `X-Requested-With` spoofing leaking to unrelated callers ([@AntsyLich](https://github.com/AntsyLich)) ([#3678](https://github.com/mihonapp/mihon/pull/3678))
- Fixed reader loading indefinitely in some scenarios ([@AntsyLich](https://github.com/AntsyLich)) ([#3686](https://github.com/mihonapp/mihon/pull/3686))
- Fix MyAnimeList error for list entries with partial start/finish reading dates by setting those dates to either Jan 1st or 1st of the month ([@MajorTanya](https://github.com/MajorTanya)) ([#3573](https://github.com/mihonapp/mihon/pull/3573))

## [v0.20.2] - 2026-08-01
### Added
- Support resumable image downloads if supported by source ([@xMohnad](https://github.com/xMohnad)) ([#3167](https://github.com/mihonapp/mihon/pull/3167))
  - Fix HTTP Error 416 not being handled properly ([@AntsyLich](https://github.com/AntsyLich)) ([#3563](https://github.com/mihonapp/mihon/pull/3563))
  - Fix incorrect progress when resuming downloads ([@xMohnad](https://github.com/xMohnad)) ([#3616](https://github.com/mihonapp/mihon/pull/3616))
- Add Tokyo Night Theme ([@xMohnad](https://github.com/xMohnad)) ([#3502](https://github.com/mihonapp/mihon/pull/3502))

### Changed
- Detect Shizuku with permission check ([@Small-Ku](https://github.com/Small-Ku)) ([#3565](https://github.com/mihonapp/mihon/pull/3565))
- Check for app and extension update on every cold start ([@AntsyLich](https://github.com/AntsyLich)) ([#3658](https://github.com/mihonapp/mihon/pull/3658))

### Improved
- Library search ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#3554](https://github.com/mihonapp/mihon/pull/3554))
  - Support logical operators (`&&`, `||`, `-`), implicit `AND` separators, and nested expressions with `()`
  - Add comparison operators (`>`, `>=`, `<`, `<=`, `=`) for `id`, `added`, `fetchinterval` / `fi`, `nextupdate` / `nu`, `unread`, `read`, and `total` (Uses `yyyy-MM-dd` dates for `added` and `nextupdate`)
  - Support field-specific prefixes (`title`, `author`, `artist`, `description` / `desc`, `genre` / `tag`, `source` / `src`, `source_id` / `src_id`, `notes` / `note`, `language` / `lang`) and empty field matching (`""`, `''`)
- Always use Private installer to update privately installed extensions ([@MajorTanya](https://github.com/MajorTanya)) ([#3614](https://github.com/mihonapp/mihon/pull/3614))
- App update prompt flow experience ([@AntsyLich](https://github.com/AntsyLich)) ([#3669](https://github.com/mihonapp/mihon/pull/3669))

### Fixed
- Fixed app bars remaining visible after changing pages by tapping in the paged reader after using the chapter navigator slider ([@AntsyLich](https://github.com/AntsyLich)) ([#3567](https://github.com/mihonapp/mihon/pull/3567))
- Fixed MangaBaka User Agent string ([@MajorTanya](https://github.com/MajorTanya)) ([#3578](https://github.com/mihonapp/mihon/pull/3578))
- Fixed extension installation with shizuku installer ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#3630](https://github.com/mihonapp/mihon/pull/3630))
- Fixed backup restore dropping library entries when the backup contains duplicate chapters ([@na-ji](https://github.com/na-ji)) ([#3667](https://github.com/mihonapp/mihon/pull/3667))

## [v0.20.1] - 2026-07-09
### Added
- [Hikka](https://hikka.io/) tracker support ([@Lorg0n](https://github.com/Lorg0n)) ([#1386](https://github.com/mihonapp/mihon/pull/1386))
  - Fix Hikka not defaulting to "Plan to Read" for unread titles ([@MajorTanya](https://github.com/MajorTanya)) ([#3534](https://github.com/mihonapp/mihon/pull/3534))
  - Fix Hikka search throwing error due to unclosed response ([@MajorTanya](https://github.com/MajorTanya)) ([#3548](https://github.com/mihonapp/mihon/pull/3548))
- Add support for [MangaBaka](https://mangabaka.org) tracker ([@MajorTanya](https://github.com/MajorTanya)) ([#3047](https://github.com/mihonapp/mihon/pull/3047))
- Display authors and description in Shikimori search results ([@MajorTanya](https://github.com/MajorTanya)) ([#3499](https://github.com/mihonapp/mihon/pull/3499))
- Invalidate download cache after backup restore ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3096](https://github.com/mihonapp/mihon/pull/3096))
- Add setting to control vertical chapter navigator height ([@AntsyLich](https://github.com/AntsyLich)) ([#3528](https://github.com/mihonapp/mihon/pull/3528))
- Add option to set which readers use vertical chapter navigator ([@AntsyLich](https://github.com/AntsyLich)) ([#3528](https://github.com/mihonapp/mihon/pull/3528))

### Changed
- Don't use GMS to detect if GMS is available ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3525](https://github.com/mihonapp/mihon/pull/3525))

### Improved
- Show usernames in Tracking settings ([@MajorTanya](https://github.com/MajorTanya)) ([#3533](https://github.com/mihonapp/mihon/pull/3533))

### Fixed
- Fix Shikimori tracking not working ([@MajorTanya](https://github.com/MajorTanya)) ([#3497](https://github.com/mihonapp/mihon/pull/3497))
- Fix crash trying to select text in notes screen ([@AntsyLich](https://github.com/AntsyLich)) ([#3516](https://github.com/mihonapp/mihon/pull/3516))
- Fix crash when putting app in background ([@AntsyLich](https://github.com/AntsyLich)) ([#3523](https://github.com/mihonapp/mihon/pull/3523))
- Fix support for non-system SAF providers ([@AntsyLich](https://github.com/AntsyLich)) ([#3530](https://github.com/mihonapp/mihon/pull/3530))
- Fix chapter's `memo` field not being updated for existing chapters ([@cuong-tran](https://github.com/cuong-tran)) ([#3538](https://github.com/mihonapp/mihon/pull/3538))
- Fix app not reading `tachiyomix.extensionLib` extension metadata ([@AntsyLich](https://github.com/AntsyLich)) ([#3545](https://github.com/mihonapp/mihon/pull/3545), [#3559](https://github.com/mihonapp/mihon/pull/3559))
- Fix reader navigator slider steps not updating after changing chapter ([@AntsyLich](https://github.com/AntsyLich)) ([#3549](https://github.com/mihonapp/mihon/pull/3549))

## [v0.20.0] - 2026-06-27
### Added
- Add support for `tachiyomix` 1.6 extensions ([@AntsyLich](https://github.com/AntsyLich))
- Add support for `tachiyomix` extension index format ([@AntsyLich](https://github.com/AntsyLich)) ([#3349](https://github.com/mihonapp/mihon/pull/3349))
- Add vertical chapter navigator for long strip mode ([@AntsyLich](https://github.com/AntsyLich)) ([#3377](https://github.com/mihonapp/mihon/pull/3377))
- Add option to open app settings from system settings ([@JFronny](https://github.com/JFronny)) ([#3180](https://github.com/mihonapp/mihon/pull/3180))

### Changed
- Change the term "extension repo" to "extension store" ([@AntsyLich](https://github.com/AntsyLich)) ([#3349](https://github.com/mihonapp/mihon/pull/3349))
- Change the term "Obsolete" to "Orphaned" for extensions ([@AntsyLich](https://github.com/AntsyLich)) ([#3383](https://github.com/mihonapp/mihon/pull/3383))
- Remove text limit of manga notes ([@AntsyLich](https://github.com/AntsyLich)) ([#3410](https://github.com/mihonapp/mihon/pull/3410))
- Tweak Catppuccin color scheme for clarity ([@xenitane](https://github.com/xenitane)) ([#3436](https://github.com/mihonapp/mihon/pull/3436))
- Update app shortcuts to use app icon color scheme ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#2835](https://github.com/mihonapp/mihon/pull/2835))

### Improved
- Batch database operations during backup restore for improved performance ([@Lolle2000la](https://github.com/Lolle2000la)) ([#3267](https://github.com/mihonapp/mihon/pull/3267))

### Fixed
- Add missing `outlineVariant` color to Nord theme ([@CompileConnected](https://github.com/CompileConnected)) ([#3184](https://github.com/mihonapp/mihon/pull/3184))
- Continue reading button missing when unread filter is off ([@AntsyLich](https://github.com/AntsyLich)) ([#3382](https://github.com/mihonapp/mihon/pull/3382))
- Fix random `FileNotFoundException` when reading chapters ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3154](https://github.com/mihonapp/mihon/pull/3154))

## [v0.19.9] - 2026-04-11
### Fixed
- Regression with installing/updating extension ([@AntsyLich](https://github.com/AntsyLich))

## [v0.19.8] - 2026-04-11
### Added
- Add dedicated "Support Us" screen ([@AntsyLich](https://github.com/AntsyLich)) ([#3200](https://github.com/mihonapp/mihon/pull/3200))
- Add a one time popup asking for donation from long time users ([@AntsyLich](https://github.com/AntsyLich)) ([#3203](https://github.com/mihonapp/mihon/pull/3203))

### Changed
- Don't prompt users to enable Google Play services if disabled or unavailable ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3152](https://github.com/mihonapp/mihon/pull/3152))
- Make "Support Us" more prominent in More screen ([@AntsyLich](https://github.com/AntsyLich)) ([#3196](https://github.com/mihonapp/mihon/pull/3196))

### Improved
- Show informative error when trying to add unapproved titles to list on MAL ([@MajorTanya](https://github.com/MajorTanya)) ([#3155](https://github.com/mihonapp/mihon/pull/3155))
- Show AniList publishing type based on country of origin ([@zweimach](https://github.com/zweimach)) ([#3100](https://github.com/mihonapp/mihon/pull/3100))

### Fixed
- Fix app trying to split long strip when not needed ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3121](https://github.com/mihonapp/mihon/pull/3121))

### Removed
- Remove the empty "Updated to X.Y.Z" popup after app update ([@AntsyLich](https://github.com/AntsyLich)) ([#3203](https://github.com/mihonapp/mihon/pull/3203))

## [v0.19.7] - 2026-03-23
Same as v0.19.6

## [v0.19.6] - 2026-03-23
### Fixed
- Fix app crashing when trying to add extension repo with existing signature ([@AntsyLich](https://github.com/AntsyLich)) ([`cb0e329`](https://github.com/mihonapp/mihon/commit/cb0e329))
- Potentially fix 'database is locked' crash ([@AntsyLich](https://github.com/AntsyLich)) ([`f8e82b9`](https://github.com/mihonapp/mihon/commit/f8e82b9))
- Fix occasional crash when mass installing/uninstalling extension using `PackageManager` ([@AntsyLich](https://github.com/AntsyLich)) ([`42daa3f`](https://github.com/mihonapp/mihon/commit/42daa3f))
- Fix app crash on startup on some Android TV ([@AntsyLich](https://github.com/AntsyLich)) ([`b40f1d3`](https://github.com/mihonapp/mihon/commit/b40f1d3))

## [v0.19.5] - 2026-03-20
### Changed
- Retry in reader now redownloads image ([@AntsyLich](https://github.com/AntsyLich)) ([#3089](https://github.com/mihonapp/mihon/pull/3089))

### Fixed
- Fix performance regression introduced in v0.19.4 ([@AntsyLich](https://github.com/AntsyLich)) ([#3082](https://github.com/mihonapp/mihon/pull/3082))
- Fix duplicate key crash in duplicate detection ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3040](https://github.com/mihonapp/mihon/pull/3040))
- Fix MangaUpdates HTTP 4XX errors ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3021](https://github.com/mihonapp/mihon/pull/3021))
- Fix WebView JavaScript dialogs popup after screen is closed ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3041](https://github.com/mihonapp/mihon/pull/3041))
- Fix extension actions disappearing after installing and uninstalling in same session ([@leodyversemilla07](https://github.com/leodyversemilla07)) ([#3049](https://github.com/mihonapp/mihon/pull/3049))

## [v0.19.4] - 2026-02-25
### Added
- Automatically remove downloads on Suwayomi after reading, configurable via extension settings ([@cpiber](https://github.com/cpiber)) ([#2673](https://github.com/mihonapp/mihon/pull/2673))
- Display author & artist name in MAL search results ([@MajorTanya](https://github.com/MajorTanya)) ([#2833](https://github.com/mihonapp/mihon/pull/2833))
- Add filter options to Updates tab ([@MajorTanya](https://github.com/MajorTanya)) ([#2851](https://github.com/mihonapp/mihon/pull/2851))
- Add bookmarked chapters to chapter download options ([@NarwhalHorns](https://github.com/NarwhalHorns)) ([#2891](https://github.com/mihonapp/mihon/pull/2891))
- Add `src:` prefix to search the library by source ID ([@MajorTanya](https://github.com/MajorTanya)) ([#2927](https://github.com/mihonapp/mihon/pull/2927))
  - Add `src:local` as a way to search for Local Source entries ([@MajorTanya](https://github.com/MajorTanya)) ([#2928](https://github.com/mihonapp/mihon/pull/2928))

### Improved
- Minimize memory usage by reducing in-memory cover cache size ([@Lolle2000la](https://github.com/Lolle2000la)) ([#2266](https://github.com/mihonapp/mihon/pull/2266))
- Optimize MAL search queries ([@MajorTanya](https://github.com/MajorTanya)) ([#2832](https://github.com/mihonapp/mihon/pull/2832))
- Reword download reindexing message to avoid confusion ([@MajorTanya](https://github.com/MajorTanya)) ([#2874](https://github.com/mihonapp/mihon/pull/2874))
- Optimize tracked library filter ([@NarwhalHorns](https://github.com/NarwhalHorns)) ([#2977](https://github.com/mihonapp/mihon/pull/2977))
- Utilize tracker for library duplicate detection ([@NarwhalHorns](https://github.com/NarwhalHorns)) ([#2978](https://github.com/mihonapp/mihon/pull/2978))

### Changed
- Update tracker icons ([@AntsyLich](https://github.com/AntsyLich)) ([#2773](https://github.com/mihonapp/mihon/pull/2773))
- Add a small increment to chapter number before comparison to fix progress sync issues for Suwayomi ([@cpiber](https://github.com/cpiber)) ([#2657](https://github.com/mihonapp/mihon/pull/2675))
- Add all pages of adjacent chapters in the UI instead of only the first or last three ([@AntsyLich](https://github.com/AntsyLich)) ([#2995](https://github.com/mihonapp/mihon/pull/2995))
- Going back now first clears search query on browse extension tab ([@cuong-tran](https://github.com/cuong-tran)) ([#2906](https://github.com/mihonapp/mihon/pull/2906))
- Automatic library updates now run even when connected to a VPN ([@AntsyLich](https://github.com/AntsyLich)) ([#2773](https://github.com/mihonapp/mihon/pull/2773))

### Fixed
- Fix reader tap zones triggering after scrolling is stopped by tapping ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#2680](https://github.com/mihonapp/mihon/pull/2680))
- Fix shizuku installer not updating installed extensions ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#2697](https://github.com/mihonapp/mihon/pull/2697))
- Fix mass migration not using the same search queries as individual migration ([@AntsyLich](https://github.com/AntsyLich)) ([#2736](https://github.com/mihonapp/mihon/pull/2736))
- Fix reader not saving read duration when changing chapter ([@AntsyLich](https://github.com/AntsyLich), [@KotlinHero](https://github.com/KotlinHero)) ([#2784](https://github.com/mihonapp/mihon/pull/2784))
- Fix pre-1970 upload date display in chapter list ([@MajorTanya](https://github.com/MajorTanya)) ([#2779](https://github.com/mihonapp/mihon/pull/2779))
- Fix crash when trying to install/update extensions while shizuku is not running ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#2837](https://github.com/mihonapp/mihon/pull/2837))
- Fix Add Repo input not taking up the full dialog width ([@cuong-tran](https://github.com/cuong-tran)) ([#2816](https://github.com/mihonapp/mihon/pull/2816))
- Fix migration's selected sources order not preserved ([@AntsyLich](https://github.com/AntsyLich)) ([#2993](https://github.com/mihonapp/mihon/pull/2993))
- Fix migration dialog not showing for consecutive prompts from the same screen ([@AntsyLich](https://github.com/AntsyLich)) ([#2994](https://github.com/mihonapp/mihon/pull/2994))
- Fix extension install/update stuck at pending ([@AntsyLich](https://github.com/AntsyLich)) ([#3000](https://github.com/mihonapp/mihon/pull/3000))
- Fix crash when downloading multiple chapters with Arabic locale ([@MajorTanya](https://github.com/MajorTanya)) ([#2676](https://github.com/mihonapp/mihon/pull/2676))

### Other
- Enable logcat logging on stable and debug builds without enabling verbose logging ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#2836](https://github.com/mihonapp/mihon/pull/2836))

## [v0.19.3] - 2025-11-07
### Improved
- Improved various aspects of the WebView multi window support ([@TheUnlocked](https://github.com/TheUnlocked)) ([#2662](https://github.com/mihonapp/mihon/pull/2662))

### Removed
- Revert "Fix reader tap zones triggering after scrolling was stopped by the user" due to introduction of regression ([@AntsyLich](https://github.com/AntsyLich)) ([#2670](https://github.com/mihonapp/mihon/pull/2670))

### Fixed
- Fix WebView crash introduced in 0.19.2 ([@bapeey](https://github.com/bapeey)) ([#2649](https://github.com/mihonapp/mihon/pull/2649))
- Fix extra padding appearing in reader after user interactions ([@AntsyLich](https://github.com/AntsyLich)) ([#2669](https://github.com/mihonapp/mihon/pull/2669))
- Fix long strip reader not scrolling on consecutive taps ([@AntsyLich](https://github.com/AntsyLich)) ([#2670](https://github.com/mihonapp/mihon/pull/2670))

## [v0.19.2] - 2025-11-02
### Added
- Advanced setting to limit download filenames to ASCII characters. This is provided only as a workaround for OSes that do not properly handle standard Unicode filenames. This setting is generally not recommended and should only be used as a last resort ([@raxod502](https://github.com/radian-software)) ([#2305](https://github.com/mihonapp/mihon/pull/2305))
- Option to customize the number of concurrent source and page downloads ([@AntsyLich](https://github.com/AntsyLich)) ([#2637](https://github.com/mihonapp/mihon/pull/2637))

### Changed
- Increased default concurrent page downloads to 5 ([@AntsyLich](https://github.com/AntsyLich)) ([#2637](https://github.com/mihonapp/mihon/pull/2637))

### Improved
- Spoofing of `X-Requested-With` header to support newer WebView versions ([@Guzmazow](https://github.com/Guzmazow)) ([#2491](https://github.com/mihonapp/mihon/pull/2491))
- Download support for chapters with the same metadata. Now a hash based on chapter's url is appended to download filename to tell them apart, letting you download both. Existing downloaded chapters will continue to work normally ([@raxod502](https://github.com/radian-software)) ([#2305](https://github.com/mihonapp/mihon/pull/2305))
- Auto refresh extension list whenever a repository is added or removed ([@c2y5](https://github.com/c2y5)) ([#2483](https://github.com/mihonapp/mihon/pull/2483))
- Added proper multi window support in WebView instead of treating everything as a redirect ([@TheUnlocked](https://github.com/TheUnlocked)) ([#2584](https://github.com/mihonapp/mihon/pull/2584))

### Fixed
- Fix height of description not being calculated correctly if images are present ([@Secozzi](https://github.com/Secozzi)) ([#2382](https://github.com/mihonapp/mihon/pull/2382))
- Fix migration progress not updating after manual search ([@Secozzi](https://github.com/Secozzi)) ([#2484](https://github.com/mihonapp/mihon/pull/2484))
- Fix category migration flag being ignored due to incorrect check against chapter flag ([@Secozzi](https://github.com/Secozzi)) ([#2484](https://github.com/mihonapp/mihon/pull/2484))
- Fix disabling incognito mode from notification ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#2512](https://github.com/mihonapp/mihon/pull/2512))
- Fix mass migration advanced search query building ([@AntsyLich](https://github.com/AntsyLich)) ([#2629](https://github.com/mihonapp/mihon/pull/2629))
- Fix migration dialog migrating to wrong entry ([@AntsyLich](https://github.com/AntsyLich)) ([#2631](https://github.com/mihonapp/mihon/pull/2631))
- Fix migration "Attempt to invoke virtual method" crash ([@AntsyLich](https://github.com/AntsyLich)) ([#2632](https://github.com/mihonapp/mihon/pull/2632))
- Fix reader "Unable to edit key" error ([@AntsyLich](https://github.com/AntsyLich)) ([#2634](https://github.com/mihonapp/mihon/pull/2634))
- Fix extension download stuck in pending state in some cases ([@c2y5](https://github.com/c2y5)) ([#2483](https://github.com/mihonapp/mihon/pull/2483))
- Fix scrollbar not showing when animator duration scale animation is turned off ([@anirudhsnayak](https://github.com/anirudhsnayak)) ([#2398](https://github.com/mihonapp/mihon/pull/2398))
- Fix date picker not allowing the same start and finish date in negative time zones ([@AntsyLich](https://github.com/AntsyLich), [@kashish-aggarwal21](https://github.com/kashish-aggarwal21)) ([#2617](https://github.com/mihonapp/mihon/pull/2617))
- Fix reader tap zones triggering after scrolling was stopped by the user ([@Naputt1](https://github.com/Naputt1), [@AntsyLich](https://github.com/AntsyLich)) ([#2518](https://github.com/mihonapp/mihon/pull/2518))
- Fix reader page indicator being partially visible on some devices ([@AntsyLich](https://github.com/AntsyLich)) ([#1908](https://github.com/mihonapp/mihon/pull/1908))
- Fix inconsistent system bar and reader app bar background ([@AntsyLich](https://github.com/AntsyLich)) ([#1908](https://github.com/mihonapp/mihon/pull/1908))
- Fix transparent system bar background in reader on Android 15+ ([@AntsyLich](https://github.com/AntsyLich)) ([#1908](https://github.com/mihonapp/mihon/pull/1908))

### Other
- Delegate Suwayomi tracker authentication to extension ([@cpiber](https://github.com/cpiber)) ([#2476](https://github.com/mihonapp/mihon/pull/2476))
- Fix Kitsu tracker to conform to tracker data structure properly ([@cpiber](https://github.com/cpiber)) ([#2609](https://github.com/mihonapp/mihon/pull/2609))
- Update Suwayomi tracker to use GraphQL API instead of REST API ([@cpiber](https://github.com/cpiber)) ([#2585](https://github.com/mihonapp/mihon/pull/2585))

## [v0.19.1] - 2025-08-07
### Changed
- LocalSource now reads ComicInfo.xml file for chapter (if available) to display chapter title, number and scanlator ([@raxod502](https://github.com/radian-software)) ([#2332](https://github.com/mihonapp/mihon/pull/2332))

### Removed
- Predictive back support ([@AntsyLich](https://github.com/AntsyLich)) ([#2362](https://github.com/mihonapp/mihon/pull/2362))

### Fixed
- Fix scrollbar sometimes not showing during scroll or not reaching the bottom with few items ([@anirudhsnayak](https://github.com/anirudhsnayak)) ([#2304](https://github.com/mihonapp/mihon/pull/2304))
- Fix local source EPUB files not loading ([@AntsyLich](https://github.com/AntsyLich)) ([#2369](https://github.com/mihonapp/mihon/pull/2369))
- Fix title text color in light mode on mass migration list ([@AntsyLich](https://github.com/AntsyLich)) ([#2370](https://github.com/mihonapp/mihon/pull/2370))
- Fix 'Default' category showing in library with no user-added categories ([@AntsyLich](https://github.com/AntsyLich)) ([#2371](https://github.com/mihonapp/mihon/pull/2371))
- Fix crash when opening filter sheet with an empty library ([@krysanify](https://github.com/krysanify/)) ([#2355](https://github.com/mihonapp/mihon/pull/2355))
- Fix mark as read/unread not working for selected library items ([@krysanify](https://github.com/krysanify/)) ([#2355](https://github.com/mihonapp/mihon/pull/2355))

## [v0.19.0] - 2025-08-04
### Added
- Add more Kaomoji for empty/error screens ([@ianfhunter](https://github.com/ianfhunter/)) ([#1909](https://github.com/mihonapp/mihon/pull/1909))
- Add user manga notes ([@imkunet](https://github.com/imkunet), [@AntsyLich](https://github.com/AntsyLich)) ([#428](https://github.com/mihonapp/mihon/pull/428))
  - Fix user notes not restoring when manga doesn't exist in DB ([@AntsyLich](https://github.com/AntsyLich)) ([#1945](https://github.com/mihonapp/mihon/pull/1945))
- Add markdown support for manga descriptions ([@Secozzi](https://github.com/Secozzi)) ([#1948](https://github.com/mihonapp/mihon/pull/1948))
  - Use simpler markdown flavour ([@Secozzi](https://github.com/Secozzi)) ([#2000](https://github.com/mihonapp/mihon/pull/2000))
  - Use Github markdown flavour for Github releases & fix bullet list alignment ([@Secozzi](https://github.com/Secozzi)) ([#2024](https://github.com/mihonapp/mihon/pull/2024))
  - Add option to toggle image loading ([@Secozzi](https://github.com/Secozzi)) ([#2076](https://github.com/mihonapp/mihon/pull/2076))
- Add Nord Theme ([@Riztard](https://github.com/Riztard)) ([#1951](https://github.com/mihonapp/mihon/pull/1951))
- Option to keep read manga when clearing database ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#1979](https://github.com/mihonapp/mihon/pull/1979))
- Add advanced option to always update manga title from source ([@FlaminSarge](https://github.com/FlaminSarge)) ([#1182](https://github.com/mihonapp/mihon/pull/1182))
- Full predictive back support ([@AntsyLich](https://github.com/AntsyLich)) ([#2085](https://github.com/mihonapp/mihon/pull/2085))
- Add Catppuccin theme (mocha for dark and latte for light, mauve accent) ([@claymorwan](https://github.com/claymorwan/)) ([#2117](https://github.com/mihonapp/mihon/pull/2117))
- Manga mass migration ([@AntsyLich](https://github.com/AntsyLich), [@jobobby04](https://github.com/jobobby04)) ([#2110](https://github.com/mihonapp/mihon/pull/2110), [#2336](https://github.com/mihonapp/mihon/pull/2336), [#2338](https://github.com/mihonapp/mihon/pull/2338), [`f119386`](https://github.com/mihonapp/mihon/commit/f119386))

### Improved
- Significantly improve browsing speed (near instantaneous) ([@AntsyLich](https://github.com/AntsyLich)) ([#1946](https://github.com/mihonapp/mihon/pull/1946))
- Deduplicate entries when browsing ([@AntsyLich](https://github.com/AntsyLich)) ([#1957](https://github.com/mihonapp/mihon/pull/1957))
- Update non-library manga data when browsing ([@AntsyLich](https://github.com/AntsyLich)) ([#1967](https://github.com/mihonapp/mihon/pull/1967))
- Surface image loading error in Reader ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#1981](https://github.com/mihonapp/mihon/pull/1981))
- Include source headers when opening failed images from reader ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#2004](https://github.com/mihonapp/mihon/pull/2004))
- Added autofill support to tracker login dialog ([@AntsyLich](https://github.com/AntsyLich)) ([#2069](https://github.com/mihonapp/mihon/pull/2069))
- Added option to hide missing chapter count ([@User826](https://github.com/User826), [@AntsyLich](https://github.com/AntsyLich)) ([#2108](https://github.com/mihonapp/mihon/pull/2108))
- Use median to determine smart update interval, making it more resilient to long hiatuses ([@Kladki](https://github.com/Kladki)) ([#2251](https://github.com/mihonapp/mihon/pull/2251))
- Optimize library code to potentially better handle big user libraries ([@AntsyLich](https://github.com/AntsyLich)) ([#2329](https://github.com/mihonapp/mihon/pull/2329), [#2341](https://github.com/mihonapp/mihon/pull/2341))

### Changed
- Display all similarly named duplicates in duplicate manga dialogue ([@NarwhalHorns](https://github.com/NarwhalHorns), [@AntsyLich](https://github.com/AntsyLich)) ([#1861](https://github.com/mihonapp/mihon/pull/1861))
  - Display chapter count on items in duplicate manga dialogue ([@NarwhalHorns](https://github.com/NarwhalHorns)) ([#1963](https://github.com/mihonapp/mihon/pull/1963))
- Update Facebook and Reddit icons ([@Joehuu](https://github.com/Joehuu)) ([#1994](https://github.com/mihonapp/mihon/pull/1994))
- Switch default user agent to Android Chrome ([@AntsyLich](https://github.com/AntsyLich)) ([#2048](https://github.com/mihonapp/mihon/pull/2048))
- Changed log in button text when processing tracker login ([@AntsyLich](https://github.com/AntsyLich)) ([#2069](https://github.com/mihonapp/mihon/pull/2069))
- Disable reader's 'Keep screen on' setting by default ([@AntsyLich](https://github.com/AntsyLich)) ([#2095](https://github.com/mihonapp/mihon/pull/2095))
- Update manga without chapters even if restricted by source ([@AntsyLich](https://github.com/AntsyLich)) ([#2224](https://github.com/mihonapp/mihon/pull/224))
- Make local source default chapter sorting match file explorer behavior ([@AntsyLich](https://github.com/AntsyLich)) ([#2224](https://github.com/mihonapp/mihon/pull/224))
- Include Manga `initialized` status in backup ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#2285](https://github.com/mihonapp/mihon/pull/2285))

### Fixed
- Fix Bangumi search results including novels ([@MajorTanya](https://github.com/MajorTanya)) ([#1885](https://github.com/mihonapp/mihon/pull/1885))
- Fix next chapter button occasionally jumping to the last page of the current chapter ([@perokhe](https://github.com/perokhe)) ([#1920](https://github.com/mihonapp/mihon/pull/1920))
  - Fix page number not appearing when opening chapter ([@perokhe](https://github.com/perokhe)) ([#1936](https://github.com/mihonapp/mihon/pull/1936))
- Fix backup sharing from notifications not working when app is in background ([@JaymanR](https://github.com/JaymanR))([#1929](https://github.com/mihonapp/mihon/pull/1929))
- Fix mark existing duplicate read chapters as read option not working in some cases ([@AntsyLich](https://github.com/AntsyLich)) ([#1944](https://github.com/mihonapp/mihon/pull/1944))
- Fix app bar action tooltips blocking clicks ([@Bartuzen](https://github.com/Bartuzen)) ([#1928](https://github.com/mihonapp/mihon/pull/1928))
- Fix unintended app permissions due to Firebase misconfiguration ([@AntsyLich](https://github.com/AntsyLich)) ([#1960](https://github.com/mihonapp/mihon/pull/1960))
- Fix navigation issue after migrating a duplicated entry from History tab ([@cuong-tran](https://github.com/cuong-tran)) ([#1980](https://github.com/mihonapp/mihon/pull/1980))
- Fix duplicate requests in WebView due to empty reasonPhrase ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#2003](https://github.com/mihonapp/mihon/pull/2003))
- Fix content under source browse screen top appbar is interactable ([@AntsyLich](https://github.com/AntsyLich)) ([#2026](https://github.com/mihonapp/mihon/pull/2026))
- Fix crash when trying use source sort filter without a pre-selection ([@AntsyLich](https://github.com/AntsyLich)) ([#2036](https://github.com/mihonapp/mihon/pull/2036))
- Fix empty layout not appearing in browse source screen in some cases ([@NarwhalHorns](https://github.com/NarwhalHorns)) ([#2043](https://github.com/mihonapp/mihon/pull/2043))
- Fix Pill not following the local text style ([@AntsyLich](https://github.com/AntsyLich)) ([`f8cb506`](https://github.com/mihonapp/mihon/commit/f8cb506))
- Fix downloader stopping after failing to create download directory of a manga ([@AntsyLich](https://github.com/AntsyLich)) ([#2068](https://github.com/mihonapp/mihon/pull/2068))
- Fix pressing `Enter` while searching also triggering navigation back on physical keyboards ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#2077](https://github.com/mihonapp/mihon/pull/2077))
- Ensure app waits for Cloudflare challenge to complete before continuing ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#2200](https://github.com/mihonapp/mihon/pull/2200))

### Removed
- Remove Okhttp networking from WebView Screen ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#2020](https://github.com/mihonapp/mihon/pull/2020))

## [v0.18.0] - 2025-03-20
### Added
- Add option to always decode long strip images with SSIV ([@AntsyLich](https://github.com/AntsyLich)) ([`c5655e8`](https://github.com/mihonapp/mihon/commit/c5655e8803bc32d0931657f0b7bc6afeab70feaf))
  - Change option label ([@AntsyLich](https://github.com/AntsyLich)) ([#1835](https://github.com/mihonapp/mihon/pull/1835))
- Added option to enable incognito per extension ([@sdaqo](https://github.com/sdaqo), [@AntsyLich](https://github.com/AntsyLich)) ([#157](https://github.com/mihonapp/mihon/pull/157))
- Add button to favorite manga from history screen ([@Animeboynz](https://github.com/Animeboynz)) ([#1733](https://github.com/mihonapp/mihon/pull/1733))
- Add Monochrome theme (made with e-ink displays in mind) ([@MajorTanya](https://github.com/MajorTanya)) ([#1752](https://github.com/mihonapp/mihon/pull/1752))
- Support for private tracking with AniList and Bangumi ([@NarwhalHorns](https://github.com/NarwhalHorns)) ([#1736](https://github.com/mihonapp/mihon/pull/1736))
  - Add private tracking support for Kitsu ([@MajorTanya](https://github.com/MajorTanya)) ([#1774](https://github.com/mihonapp/mihon/pull/1774))
- Add option to export minimal library information to a CSV file ([@Animeboynz](https://github.com/Animeboynz), [@AntsyLich](https://github.com/AntsyLich)) ([#1161](https://github.com/mihonapp/mihon/pull/1161))
- Add back support for drag-and-drop category reordering ([@cuong-tran](https://github.com/cuong-tran)) ([#1427](https://github.com/mihonapp/mihon/pull/1427))
- Add option to mark duplicate read chapters as read after library update or while reading ([@AntsyLich](https://github.com/AntsyLich)) ([#1785](https://github.com/mihonapp/mihon/pull/1785), [#1791](https://github.com/mihonapp/mihon/pull/1791), [#1870](https://github.com/mihonapp/mihon/pull/1870))
- Display staff information on Anilist tracker search results ([@NarwhalHorns](https://github.com/NarwhalHorns)) ([#1810](https://github.com/mihonapp/mihon/pull/1810))
- Add `id:` prefix search to library to search by internal DB ID ([@MajorTanya](https://github.com/MajorTanya)) ([#1856](https://github.com/mihonapp/mihon/pull/1856))
- Add back option to disable unread chapter badge in library ([@AntsyLich](https://github.com/AntsyLich)) ([#1871](https://github.com/mihonapp/mihon/pull/1871))

### Changed
- Sliders UI ([@AntsyLich](https://github.com/AntsyLich)) ([#1840](https://github.com/mihonapp/mihon/pull/1840))
- Apply "Downloaded only" filter to all entries regardless of favourite status ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#1603](https://github.com/mihonapp/mihon/pull/1603))
- Ignore hidden files/folders for Local Source chapter list ([@BrutuZ](https://github.com/BrutuZ)) ([#1763](https://github.com/mihonapp/mihon/pull/1763))
- Migrate to newer Bangumi API ([@MajorTanya](https://github.com/MajorTanya)) ([#1748](https://github.com/mihonapp/mihon/pull/1748))
  - Now showing manga starting dates in search
  - Reduced request load by 2-4x in certain situations
- Bump default user agent ([@AntsyLich](https://github.com/AntsyLich)) ([#1833](https://github.com/mihonapp/mihon/pull/1833))
- Changed the label of chapter swipe settings and renamed the group to "Behavior" ([@AntsyLich](https://github.com/AntsyLich)) ([#1870](https://github.com/mihonapp/mihon/pull/1870))

### Fixed
- Fix MAL `main_picture` nullability breaking search if a result doesn't have a cover set ([@MajorTanya](https://github.com/MajorTanya)) ([#1618](https://github.com/mihonapp/mihon/pull/1618))
- Fix Bangumi and MAL tracking 401 errors due to Mihon sending expired credentials ([@MajorTanya](https://github.com/MajorTanya)) ([#1681](https://github.com/mihonapp/mihon/pull/1681), [#1682](https://github.com/mihonapp/mihon/pull/1682))
- Fix certain Infinix, Xiaomi devices being unable to use any "Open link in browser" actions, including tracker setup ([@MajorTanya](https://github.com/MajorTanya)) ([#1684](https://github.com/mihonapp/mihon/pull/1684)) ([#1776](https://github.com/mihonapp/mihon/pull/1776))
- Fix App's preferences referencing deleted categories ([@cuong-tran](https://github.com/cuong-tran)) ([#1734](https://github.com/mihonapp/mihon/pull/1734))
- Fix backup/restore of category related preferences ([@cuong-tran](https://github.com/cuong-tran)) ([#1726](https://github.com/mihonapp/mihon/pull/1726))
- Fix WebView sending app's package name in `X-Requested-With` header, which led to sources blocking access ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#1812](https://github.com/mihonapp/mihon/pull/1812))
- Fix an issue where tracker reading progress is changed to a lower value ([@Animeboynz](https://github.com/Animeboynz)) ([#1795](https://github.com/mihonapp/mihon/pull/1795))
- Attempt to fix crash when migrating or removing entries from library ([@FlaminSarge](https://github.com/FlaminSarge)) ([#1828](https://github.com/mihonapp/mihon/pull/1828))

### Removed
- Remove alphabetical category sort option ([@AntsyLich](https://github.com/AntsyLich)) ([#1781](https://github.com/mihonapp/mihon/pull/1781))

### Other
- Add zoned "Current time" to debug info and include year & timezone in logcat output ([@MajorTanya](https://github.com/MajorTanya)) ([#1672](https://github.com/mihonapp/mihon/pull/1672))
- Add application package ID to debug info ([@MajorTanya](https://github.com/MajorTanya)) ([#1847](https://github.com/mihonapp/mihon/pull/1847))

## [v0.17.1] - 2024-12-06
### Changed
- Bump default user agent ([@AntsyLich](https://github.com/AntsyLich)) ([`76dcf90`](https://github.com/mihonapp/mihon/commit/76dcf903403d565056f44c66d965c1ea8affffc3))

### Improved
- Bangumi search now shows the score and summary of a search result ([@MajorTanya](https://github.com/MajorTanya)) ([#1396](https://github.com/mihonapp/mihon/pull/1396))
- Extension repo URLs are now auto-formatted ([@AntsyLich](https://github.com/AntsyLich), [@MajorTanya](https://github.com/MajorTanya)) ([`22d8aad`](https://github.com/mihonapp/mihon/commit/22d8aad598bea8f00f2831779e45a6645392ca0f))

### Fixed
- Fix "currentTab was used multiple times" ([@AntsyLich](https://github.com/AntsyLich)) ([`371c143`](https://github.com/mihonapp/mihon/commit/371c1432e218f6dcf129f05405dceb2cd351c647))
- Fix a rare crash when invoking "Mark previous as read" action ([@AntsyLich](https://github.com/AntsyLich)) ([`f508d10`](https://github.com/mihonapp/mihon/commit/f508d10ad13560d7316df8642bc93fe66c05b9a8))
- Fix long strip images not loading in some old devices ([@AntsyLich](https://github.com/AntsyLich)) ([`06efc3b`](https://github.com/mihonapp/mihon/commit/06efc3b25c5af51f42448af27a269ee459d9093d))
  - Switch to hardware bitmap in reader only if device can handle it ([@AntsyLich](https://github.com/AntsyLich)) ([`e6d96bd`](https://github.com/mihonapp/mihon/commit/e6d96bd348ea5d18a005d6465222ad5f5123103e))
  - Add option to lower the threshold for hardware bitmaps ([@AntsyLich](https://github.com/AntsyLich)) ([`dcddac5`](https://github.com/mihonapp/mihon/commit/dcddac5daaff3ec89c8507c35dc13d345ffdb6d7))
    - Improve hardware bitmap threshold option ([@AntsyLich](https://github.com/AntsyLich)) ([`d6dfd24`](https://github.com/mihonapp/mihon/commit/d6dfd24548eaa05a8c3e478068fe2e08f2ee4473))
  - Always use software bitmap on certain devices ([@MajorTanya](https://github.com/MajorTanya)) ([#1543](https://github.com/mihonapp/mihon/pull/1543))
- Fix crash after removing last category while it's active in library ([@cuong-tran](https://github.com/cuong-tran)) ([#1450](https://github.com/mihonapp/mihon/pull/1450))
- Fix reader transition color scheme in auto background mode ([@cuong-tran](https://github.com/cuong-tran)) ([#1487](https://github.com/mihonapp/mihon/pull/1487))
- Fix app update error notification disappearing ([@cuong-tran](https://github.com/cuong-tran)) ([#1476](https://github.com/mihonapp/mihon/pull/1476))
- Fix browser not opening in some cases in Honor devices ([@AntsyLich](https://github.com/AntsyLich), [@MajorTanya](https://github.com/MajorTanya)) ([#1520](https://github.com/mihonapp/mihon/pull/1520))

## [v0.17.0] - 2024-10-26
### Added
- Option to disable reader zoom out ([@Splintorien](https://github.com/Splintorien)) ([#302](https://github.com/mihonapp/mihon/pull/302))
- Source name and tracker urls to app generated `ComicInfo.xml` file ([@Shamicen](https://github.com/Shamicen)) ([#459](https://github.com/mihonapp/mihon/pull/459))
- Option to migrate in Duplicate entry dialog ([@sirlag](https://github.com/sirlag)) ([#492](https://github.com/mihonapp/mihon/pull/492))
- Upcoming screen to visualize expected update dates ([@sirlag](https://github.com/sirlag)) ([#420](https://github.com/mihonapp/mihon/pull/420))
  - Only show upcoming updates in the future ([@sirlag](https://github.com/sirlag)) ([#606](https://github.com/mihonapp/mihon/pull/606))
  - Add Quantity Badge to Upcoming Screen ([@Animeboynz](https://github.com/Animeboynz), [@AntsyLich](https://github.com/AntsyLich)) ([#1250](https://github.com/mihonapp/mihon/pull/1250))
- Crash screen error message to the top of the crash log generated from that screen ([@FooIbar](https://github.com/FooIbar)) ([#742](https://github.com/mihonapp/mihon/pull/742))
- Support for 7Zip and RAR5 archives ([@FooIbar](https://github.com/FooIbar)) ([#949](https://github.com/mihonapp/mihon/pull/949))
- Extra configuration options to e-ink page flashes ([@sirlag](https://github.com/sirlag)) ([#625](https://github.com/mihonapp/mihon/pull/625))
- 8-bit+ AVIF image support ([@WerctFourth](https://github.com/WerctFourth)) ([#971](https://github.com/mihonapp/mihon/pull/971))
- Smart update dialog message when no predicted released date exists ([@Animeboynz](https://github.com/Animeboynz)) ([#977](https://github.com/mihonapp/mihon/pull/977))
- Option to copy reader panel to clipboard ([@Animeboynz](https://github.com/Animeboynz)) ([#1003](https://github.com/mihonapp/mihon/pull/1003))
- Copy Tracker URL option to tracker sheet ([@mm12](https://github.com/mm12)) ([#1101](https://github.com/mihonapp/mihon/pull/1101))
- A button to exclude all scanlators in exclude scanlators dialog ([@AntsyLich](https://github.com/AntsyLich)) ([`84b2164`](https://github.com/mihonapp/mihon/commit/84b2164787a795f3fd757c325cbfb6ef660ac3a3))
- Open in browser option to reader menu ([@mm12](https://github.com/mm12)) ([#1110](https://github.com/mihonapp/mihon/pull/1110))
  - Reorder reader menu overflow items ([@AntsyLich](https://github.com/AntsyLich)) ([`788235f`](https://github.com/mihonapp/mihon/commit/788235feeca241228eac0561339dd07b5ea0b77d))
- Option to skip downloading duplicate read chapters ([@shabnix](https://github.com/shabnix)) ([#1125](https://github.com/mihonapp/mihon/pull/1125))
- Add confirmation dialog when adding repo via URI ([@Animeboynz](https://github.com/Animeboynz)) ([#1158](https://github.com/mihonapp/mihon/pull/1158))
- Add "show entry" action to download notifications ([@mm12](https://github.com/mm12), [@AntsyLich](https://github.com/AntsyLich)) ([#1159](https://github.com/mihonapp/mihon/pull/1159))
- Option to update trackers when chapter marked as read ([@Animeboynz](https://github.com/Animeboynz), [@AntsyLich](https://github.com/AntsyLich)) ([#1177](https://github.com/mihonapp/mihon/pull/1177), [#1365](https://github.com/mihonapp/mihon/pull/1365), [#1374](https://github.com/mihonapp/mihon/pull/1374))
- Toast to restart app when User-Agent is changed ([@NGB-Was-Taken](https://github.com/NGB-Was-Taken)) ([#1204](https://github.com/mihonapp/mihon/pull/1204))
- Added more profile compilation status (p) ([`c8bb78d`](https://github.com/mihonapp/mihon/commit/c8bb78d91afc2824baaca999f0095559c49d1306))
- Add option to opt out of Analytics and Crashlytics ([@Animeboynz](https://github.com/Animeboynz)) ([#1237](https://github.com/mihonapp/mihon/pull/1237))
  - Rework Firebase setup ([@AntsyLich](https://github.com/AntsyLich)) ([`15e3f28`](https://github.com/mihonapp/mihon/commit/15e3f28aa36bec3c31f212c572ab57ce960cc862))
- Added random library sort ([@jackhamilton](https://github.com/jackhamilton)) ([#1317](https://github.com/mihonapp/mihon/pull/1317))
  - Make sure random library sort is at the bottom ([@AntsyLich](https://github.com/AntsyLich)) ([`2e2c8d3`](https://github.com/mihonapp/mihon/commit/2e2c8d36c1e23bf274c7c19f1242e14b0c7afbc1))
- Confirmation dialog when removing privately installed extensions ([@Animeboynz](https://github.com/Animeboynz), [@AntsyLich](https://github.com/AntsyLich)) ([#1320](https://github.com/mihonapp/mihon/pull/1320))
- Option to backup non-library read entries ([@Animeboynz](https://github.com/Animeboynz), [@jobobby04](https://github.com/jobobby04), [@AntsyLich](https://github.com/AntsyLich)) ([#1324](https://github.com/mihonapp/mihon/pull/1324))

### Changed
- Read archive files from memory instead of temporarily extracting to internal storage ([@FooIbar](https://github.com/FooIbar)) ([#326](https://github.com/mihonapp/mihon/pull/326))
  - Fix dual page split ([@FooIbar](https://github.com/FooIbar)) ([#485](https://github.com/mihonapp/mihon/pull/485))
- Bump default user agent ([@AntsyLich](https://github.com/AntsyLich)) ([`8160b47`](https://github.com/mihonapp/mihon/commit/8160b47ff5fbbd9b32caeb462b5be881fabd3449))
- Wait for sources to be initialized before performing source related tasks ([@jobobby04](https://github.com/jobobby04)) ([`a08e03f`](https://github.com/mihonapp/mihon/commit/a08e03f5cbf3f4e6be1de35f97ef8ebb26a1210e))
- Duplicate entry dialog UI ([@sirlag](https://github.com/sirlag)) ([#492](https://github.com/mihonapp/mihon/pull/492))
- Extension trust system
  - Store extension repo details from `repo.json` in database ([@sirlag](https://github.com/sirlag)) ([#506](https://github.com/mihonapp/mihon/pull/506))
    - Fix extension repo migration not triggering ([@AntsyLich](https://github.com/AntsyLich)) ([`9672ea8`](https://github.com/mihonapp/mihon/commit/9672ea8b1b06f464800e310c96e060ead182f7ca))
    - Refactor the ExtensionRepoService to use DTOs ([@MajorTanya](https://github.com/MajorTanya)) ([#573](https://github.com/mihonapp/mihon/pull/573))
    - Fix extension repo name is used to construct URL instead of baseUrl ([@MajorTanya](https://github.com/MajorTanya)) ([#572](https://github.com/mihonapp/mihon/pull/572))
    - Fix crash with `TypeReference` issue when creating extension repo ([@AntsyLich](https://github.com/AntsyLich)) ([#574](https://github.com/mihonapp/mihon/pull/574), [`e020ae5`](https://github.com/mihonapp/mihon/commit/e020ae5ed558e80742ef0ad8bfa0f69af0959d5a))
      - Fix mishap in [`e020ae5`](https://github.com/mihonapp/mihon/commit/e020ae5ed558e80742ef0ad8bfa0f69af0959d5a) ([@AntsyLich](https://github.com/AntsyLich)) ([`6965e59`](https://github.com/mihonapp/mihon/commit/6965e59a643c67a2bf81b3c69ec70268e5da5797))
    - Backup and Restore ([@Animeboynz](https://github.com/Animeboynz)) ([#1057](https://github.com/mihonapp/mihon/pull/1057))
  - Trust extension by repo ([@AntsyLich](https://github.com/AntsyLich)) ([#570](https://github.com/mihonapp/mihon/pull/570))
- From M2 ripple to M3 ([@FooIbar](https://github.com/FooIbar)) ([#675](https://github.com/mihonapp/mihon/pull/675))
- Increased continue reading button size ([@AntsyLich](https://github.com/AntsyLich), [@Animeboynz](https://github.com/Animeboynz)) ([`e17f70f`](https://github.com/mihonapp/mihon/commit/e17f70f7226ea031fc1f962c9dfea3e404ba53ad))
- Global search "Has result" choice is now sticky ([@AntsyLich](https://github.com/AntsyLich)) ([`5a61ca5`](https://github.com/mihonapp/mihon/commit/5a61ca5535fe0d9e8e7bcb9e665ba2f9cb0cf649))
- Make category backup/restore not dependant on library backup ([@AntsyLich](https://github.com/AntsyLich)) ([`56fb4f6`](https://github.com/mihonapp/mihon/commit/56fb4f62a152e87a71892aa68c78cac51a2c8596))
- Rename backup restore error log file ([@AntsyLich](https://github.com/AntsyLich)) ([`2858ef8`](https://github.com/mihonapp/mihon/commit/2858ef835fec8d7278b1d0cad1b5664104d1e4b0))
- Keyboard type in add extension repo dialog ([@xbjfk](https://github.com/xbjfk)) ([#764](https://github.com/mihonapp/mihon/pull/764))
- Adjust collapse/open animation on manga description ([@AntsyLich](https://github.com/AntsyLich), [@ivaniskandar](https://github.com/ivaniskandar)) ([`1c16fc7`](https://github.com/mihonapp/mihon/commit/1c16fc79c2ac4c4be30308fed84ffb371dab5902))
- Kitsu domain to `kitsu.app` ([@MajorTanya](https://github.com/MajorTanya)) ([#1106](https://github.com/mihonapp/mihon/pull/1106))
- Respect privacy settings in extension update notification ([@Animeboynz](https://github.com/Animeboynz)) ([#1156](https://github.com/mihonapp/mihon/pull/1156))
- Hide keyboard when a Tracker SearchResultItem is clicked ([@Animeboynz](https://github.com/Animeboynz)) ([#1168](https://github.com/mihonapp/mihon/pull/1168))
- Enable 'Split Tall Images' by default ([@Smol-Ame](https://github.com/Smol-Ame)) ([#1185](https://github.com/mihonapp/mihon/pull/1185))
- Ignore "intent://" urls on webview ([@bapeey](https://github.com/bapeey)) ([#1193](https://github.com/mihonapp/mihon/pull/1193))
- Make reader chapter navigator slightly wider on small screens (p) ([#1202](https://github.com/mihonapp/mihon/pull/1202))
- Re-enable fetching chapters list for entries with licenced status ([@Animeboynz](https://github.com/Animeboynz)) ([#1230](https://github.com/mihonapp/mihon/pull/1230))
- Change casing for Extention Repos String ([@Animeboynz](https://github.com/Animeboynz)) ([#1248](https://github.com/mihonapp/mihon/pull/1248))
- Retain remote last chapter read if it's higher than the local one for EnhancedTracker ([@brewkunz](https://github.com/brewkunz)) ([#1301](https://github.com/mihonapp/mihon/pull/1301))
- Adjust expandable fab animation (p) ([`eb6092b`](https://github.com/mihonapp/mihon/commit/eb6092bd0cfa09694985a8bafdd8bbf2815190a1))
- "Invalidate downloads index" to "Reindex downloads" ([@AntsyLich](https://github.com/AntsyLich)) ([`d2afbfe`](https://github.com/mihonapp/mihon/commit/d2afbfe4ede283076aae40633c79c3f90b4390e7))

### Improved
- Reader performance
  - Avoid unnecessary copying when processing reader image ([@FooIbar](https://github.com/FooIbar)) ([#691](https://github.com/mihonapp/mihon/pull/691))
  - Significantly improve performance when loading extremely long images in long strip mode ([@FooIbar](https://github.com/FooIbar)) ([#692](https://github.com/mihonapp/mihon/pull/692))
  - Use `Bitmap.Config.HARDWARE` if possible to improve image loading speed ([@wwww-wwww](https://github.com/wwww-wwww)) ([#687](https://github.com/mihonapp/mihon/pull/687))
  - Improve preloading in long strip mode ([@FooIbar](https://github.com/FooIbar)) ([#1076](https://github.com/mihonapp/mihon/pull/1076))
- Performance when looking up specific files ([@raxod502](https://github.com/raxod502)) ([#728](https://github.com/mihonapp/mihon/pull/728))
- Chapter number parsing ([@Naputt1](https://github.com/Naputt1)) ([`6a80305`](https://github.com/mihonapp/mihon/commit/6a80305d6c572da6c08c0c69f5c25ff26ecf7383))
- Error message on restoring if backup decoding fails ([@vetleledaal](https://github.com/vetleledaal)) ([#1056](https://github.com/mihonapp/mihon/pull/1056))

### Removed
- Legacy download folder names no longer supported ([@AntsyLich](https://github.com/AntsyLich)) ([`e55e5f6`](https://github.com/mihonapp/mihon/commit/e55e5f6f64f872475d370d6ce0c186e2601776e4))
- Remove legacy broken source and history backup ([@AntsyLich](https://github.com/AntsyLich)) ([`518abf0`](https://github.com/mihonapp/mihon/commit/518abf032ccb9bb45d197927be2a5faca4167d29))
- Remove more unnecessary permissions from Firebase dependency ([@AntsyLich](https://github.com/AntsyLich)) ([`02af9b1`](https://github.com/mihonapp/mihon/commit/02af9b1acf9f590d29560bc3fc90d206e8e6e1af))
  - Fix mishap in `02af9b1` ([@AntsyLich](https://github.com/AntsyLich)) ([`f22767d`](https://github.com/mihonapp/mihon/commit/f22767d863a0fa001f93f24092cd5ade87350502))

### Fixed
- Extracting `ComicInfo.xml` from local source archives ([@FooIbar](https://github.com/FooIbar)) ([#325](https://github.com/mihonapp/mihon/pull/325))
- Chapter download indicator ([@ivaniskandar](https://github.com/ivaniskandar)) ([`d8b9a9f`](https://github.com/mihonapp/mihon/commit/d8b9a9f593911569ff2bceb49b4f020978d0d2e1))
- Issues with shizuku in a multi user setup ([@Redjard](https://github.com/Redjard)) ([#494](https://github.com/mihonapp/mihon/pull/494))
- Fix reader page image not being decoded until it's visible ([@FooIbar](https://github.com/FooIbar)) ([#563](https://github.com/mihonapp/mihon/pull/563))
- Reader chapter progress slider visuals ([@FooIbar](https://github.com/FooIbar)) ([#674](https://github.com/mihonapp/mihon/pull/674))
- Extension being marked as not installed instead of untrusted after updating with private installer ([@AntsyLich](https://github.com/AntsyLich)) ([`2114514`](https://github.com/mihonapp/mihon/commit/21145144cdf550aa775047603e06e261951ebc42))
- Extension update counter not updating due to extension being marked as untrusted ([@AntsyLich](https://github.com/AntsyLich)) ([`2114514`](https://github.com/mihonapp/mihon/commit/21145144cdf550aa775047603e06e261951ebc42))
- `Key "extension-XXX-YYY" was already used` crash ([@AntsyLich](https://github.com/AntsyLich)) ([`2114514`](https://github.com/mihonapp/mihon/commit/21145144cdf550aa775047603e06e261951ebc42))
- Navigation layout tap zones shifting after zooming out in webtoon readers ([@FooIbar](https://github.com/FooIbar)) ([#767](https://github.com/mihonapp/mihon/pull/767))
- Some extension not loading due to missing classes ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#783](https://github.com/mihonapp/mihon/pull/783))
- Theme colors in accordance to upstream changes ([@CrepeTF](https://github.com/CrepeTF), [@AntsyLich](https://github.com/AntsyLich)) ([#766](https://github.com/mihonapp/mihon/pull/766), [#963](https://github.com/mihonapp/mihon/pull/963), [#976](https://github.com/mihonapp/mihon/pull/976), [9a34ace](https://github.com/mihonapp/mihon/commit/9a34ace09c66274e6c2b3f9446058a0fa99d4bd0))
- Crash when requesting folder access on non-conforming devices ([@mainrs](https://github.com/mainrs)) ([#726](https://github.com/mihonapp/mihon/pull/726))
- Fix unexpected skips in strong skipping mode ([@FooIbar](https://github.com/FooIbar)) ([#940](https://github.com/mihonapp/mihon/pull/940))
- Bugged color for Date/Scanlator in chapter list for read chapters ([@ivaniskandar](https://github.com/ivaniskandar)) ([`15d9992`](https://github.com/mihonapp/mihon/commit/15d999229fcce865001d5fa77d0163e6e80e38db))
- Categories having same `order` after restoring backup ([@Cologler](https://github.com/Cologler)) ([`119bcbf`](https://github.com/mihonapp/mihon/commit/119bcbf8ed2415664922ea77fadf0da1165d1732))
- Filter by "Tracking" temporarily stuck after signing out of tracker ([@AntsyLich](https://github.com/AntsyLich)) ([#987](https://github.com/mihonapp/mihon/pull/987))
  - Fix login prompts despite being logged in to trackers in Manga screen ([@AntsyLich](https://github.com/AntsyLich)) ([`cbcd8bd`](https://github.com/mihonapp/mihon/commit/cbcd8bd6682023f728568f2b44da26124618aed7))
- JXL image downloading and loading ([@FooIbar](https://github.com/FooIbar)) ([#993](https://github.com/mihonapp/mihon/pull/993))
- Crash when using `%` in category name ([@Animeboynz](https://github.com/Animeboynz), [@FooIbar](https://github.com/FooIbar)) ([#1030](https://github.com/mihonapp/mihon/pull/1030))
- Fix item disappearing when fast scrolling ([@cuong-tran](https://github.com/cuong-tran)) ([#1035](https://github.com/mihonapp/mihon/pull/1035))
- Library is backed up while being disabled ([@AntsyLich](https://github.com/AntsyLich)) ([`56fb4f6`](https://github.com/mihonapp/mihon/commit/56fb4f62a152e87a71892aa68c78cac51a2c8596))
- Crash on list with only sticky header ([@cuong-tran](https://github.com/cuong-tran)) ([#1083](https://github.com/mihonapp/mihon/pull/1083))
- Crash when trying to clear cookies of some source ([@FooIbar](https://github.com/FooIbar)) ([#1084](https://github.com/mihonapp/mihon/pull/1084))
- MAL search results not showing start dates ([@MajorTanya](https://github.com/MajorTanya)) ([#1098](https://github.com/mihonapp/mihon/pull/1098))
- Android SDK 35 API collision ([@AntsyLich](https://github.com/AntsyLich)) ([`fdb9617`](https://github.com/mihonapp/mihon/commit/fdb96179c6373eb0a8e7d6daea671a315d5ce5f0))
- Manga next update calculation when considering custom fetch interval ([@cuong-tran](https://github.com/cuong-tran)) ([#1206](https://github.com/mihonapp/mihon/pull/1206))
- WheelPicker Manual Input ([@Animeboynz](https://github.com/Animeboynz)) ([#1209](https://github.com/mihonapp/mihon/pull/1209))
- EnhancedTracker not auto binding when adding manga to library ([@brewkunz](https://github.com/brewkunz)) ([#1298](https://github.com/mihonapp/mihon/pull/1298))
- Step count in settings slider ([@abdurisaq](https://github.com/abdurisaq)) ([#1356](https://github.com/mihonapp/mihon/pull/1356))
- Freezing in some screens due to blocking call ([@cuong-tran](https://github.com/cuong-tran)) ([#1364](https://github.com/mihonapp/mihon/pull/1364))
- Crash when removing non-existent tracked entry from tracker ([@cuong-tran](https://github.com/cuong-tran)) ([#1380](https://github.com/mihonapp/mihon/pull/1380))

### Other
- Code cleanup
  - Minor refactor of theming when expressions ([@MajorTanya](https://github.com/MajorTanya)) ([#396](https://github.com/mihonapp/mihon/pull/396))
  - Inside `WorkerInfoScreen` ([@AntsyLich](https://github.com/AntsyLich)) ([`5aec8f8`](https://github.com/mihonapp/mihon/commit/5aec8f8018236a38106483da08f9cbc28261ac9b))
  - Inside `ChapterDownloadIndicator`, `MangaChapterListItem` ([@AntsyLich](https://github.com/AntsyLich)) ([`b7e091d`](https://github.com/mihonapp/mihon/commit/b7e091d5d039e00cababc7daf555280df6cf9c03))
  - MangaCoverFetcher ([@ivaniskandar](https://github.com/ivaniskandar)) ([`1365695`](https://github.com/mihonapp/mihon/commit/13656959ae0606736f6ca9eb62699dc23e467c2f))
- Cleanup `LibraryScreenModel` `LibraryMap.applySort` and some more ([@AntsyLich](https://github.com/AntsyLich)) ([`2beb89d`](https://github.com/mihonapp/mihon/commit/2beb89d53163a6d288f8acdebe0f5d26fea8ab3e))
- Address `overridePendingTransition` deprecation ([@MajorTanya](https://github.com/MajorTanya)) ([#410](https://github.com/mihonapp/mihon/pull/410))
- Prioritize extension classes and files over app ([@beer-psi](https://github.com/beer-psi)) ([#433](https://github.com/mihonapp/mihon/pull/433))
- Use compose pager implementation ([@ivaniskandar](https://github.com/ivaniskandar)) ([`84984ef`](https://github.com/mihonapp/mihon/commit/84984ef7e1d7242924120cd2f171cb9dd75bc916))
- Switch to coil3 from coil2 ([@ivaniskandar](https://github.com/ivaniskandar)) ([`f72b6e4`](https://github.com/mihonapp/mihon/commit/f72b6e4d7c1f2f93d705402e4d80c94160bef54d))
  - Fix GIF not playing ([@jobobby04](https://github.com/jobobby04)) ([`59bedb3`](https://github.com/mihonapp/mihon/commit/59bedb33ff59ad5db1df2e93567a2266fb63eacc))
- Accommodate db for sync support ([@kaiserbh](https://github.com/kaiserbh)) ([#450](https://github.com/mihonapp/mihon/pull/450))
- Fix webtoon last visible item position calculation ([@FooIbar](https://github.com/FooIbar)) ([#562](https://github.com/mihonapp/mihon/pull/562))
- Migrate from `com.google.accompanist:accompanist-webview` to `io.github.kevinnzou:compose-webview` ([@sirlag](https://github.com/sirlag)) ([#569](https://github.com/mihonapp/mihon/pull/569))
- Rewrite migrations ([@ghostbear](https://github.com/ghostbear)) ([#577](https://github.com/mihonapp/mihon/pull/577))
  - Further improve migration ([@ghostbear](https://github.com/ghostbear)) ([#588](https://github.com/mihonapp/mihon/pull/588))
  - Fix migrations not running ([@ghostbear](https://github.com/ghostbear)) ([#604](https://github.com/mihonapp/mihon/pull/604))
  - Fix MigratorTest after updating to Kotlin 2 ([@cuong-tran](https://github.com/cuong-tran)) ([#896](https://github.com/mihonapp/mihon/pull/896))
  - Add MigratorTest to build script ([@cuong-tran](https://github.com/cuong-tran)) ([#896](https://github.com/mihonapp/mihon/pull/896))
  - Fix UI freeze after migration ([@AntsyLich](https://github.com/AntsyLich)) ([`3f1d28c`](https://github.com/mihonapp/mihon/commit/3f1d28c3833e6b868152149ed02b3fb8c54eccef))
  - Fix some migrations never running ([@MajorTanya](https://github.com/MajorTanya), [@AntsyLich](https://github.com/AntsyLich)) ([#1114](https://github.com/mihonapp/mihon/pull/1114))
- Add ProGuard rule to keep `mihon` namespace classes ([@MajorTanya](https://github.com/MajorTanya)) ([#605](https://github.com/mihonapp/mihon/pull/605))
- Use gradle plugins to share build configuration instead of subprojects ([@AntsyLich](https://github.com/AntsyLich)) ([`e448e40`](https://github.com/mihonapp/mihon/commit/e448e40406e8d9916120a278e42829a6f1b25a7a))
- Remove dependency on compose material 2 components ([@AntsyLich](https://github.com/AntsyLich)) ([`fb94230`](https://github.com/mihonapp/mihon/commit/fb9423028eb017c110cb805f2d0601e5b02e50f9))
- Upload PR build artifacts to GitHub ([@FooIbar](https://github.com/FooIbar)) ([#941](https://github.com/mihonapp/mihon/pull/941))
- Refactor archive support with libarchive ([@FooIbar](https://github.com/FooIbar)) ([#949](https://github.com/mihonapp/mihon/pull/949))
  - Add safeguard to prevent ArchiveInputStream from being closed twice ([@null2264](https://github.com/null2264)) ([#967](https://github.com/mihonapp/mihon/pull/967))
  - Move archive related code to :core:archive ([@AntsyLich](https://github.com/AntsyLich)) ([`bd7b354`](https://github.com/mihonapp/mihon/commit/bd7b35419861df6d426d6ec0a188391910d0f615))
- Replace detekt with ktlint via spotless ([@AntsyLich](https://github.com/AntsyLich)) ([#1130](https://github.com/mihonapp/mihon/pull/1130), [#1136](https://github.com/mihonapp/mihon/pull/1136), [#1138](https://github.com/mihonapp/mihon/pull/1138))
  - Refrain from running spotless on weblate files ([@AntsyLich](https://github.com/AntsyLich)) ([`32d2c2a`](https://github.com/mihonapp/mihon/commit/32d2c2ac1bc224cbda2f09a4023d7d120ea0e954))
- Use feature flags in compose compiler plugin ([@AntsyLich](https://github.com/AntsyLich)) ([`8f9a325`](https://github.com/mihonapp/mihon/commit/8f9a325895bb7b94c2ec92dd969094fc30b3b5e2))
- PagerPageHolder: lazy init loading indicator ([@AntsyLich](https://github.com/AntsyLich), [@ivaniskandar](https://github.com/ivaniskandar)) ([`a45eb5e`](https://github.com/mihonapp/mihon/commit/a45eb5e5288159dbbbbb5f92140ce0dd32a8f3ab))
- Collect MangaScreen state with lifecycle ([@AntsyLich](https://github.com/AntsyLich), [@ivaniskandar](https://github.com/ivaniskandar)) ([`03eb756`](https://github.com/mihonapp/mihon/commit/03eb756ecba0692d88d3a76254afc4c157fa225b))
- Add stable marker to Manga data class ([@AntsyLich](https://github.com/AntsyLich), [@ivaniskandar](https://github.com/ivaniskandar)) ([`03eb756`](https://github.com/mihonapp/mihon/commit/03eb756ecba0692d88d3a76254afc4c157fa225b))
- Use DTOs to parse tracking API responses ([@MajorTanya](https://github.com/MajorTanya)) ([#1103](https://github.com/mihonapp/mihon/pull/1103))
  - Fix Kitsu ratingTwenty being typed as String ([@MajorTanya](https://github.com/MajorTanya)) ([#1191](https://github.com/mihonapp/mihon/pull/1191))
  - Fix Kitsu `synopsis` nullability ([@MajorTanya](https://github.com/MajorTanya)) ([#1233](https://github.com/mihonapp/mihon/pull/1233))
  - Fix AniList `ALSearchItem.status` nullibility ([@Secozzi](https://github.com/Secozzi)) ([#1297](https://github.com/mihonapp/mihon/pull/1297))
- Migrate some classpaths to gradle plugins ([@AntsyLich](https://github.com/AntsyLich)) ([`fc1c804`](https://github.com/mihonapp/mihon/commit/fc1c804bfda1d76c0399bbb6214e75b3def951cc))
- Add crashlytics to standard builds ([@AntsyLich](https://github.com/AntsyLich)) ([`3c611b9`](https://github.com/mihonapp/mihon/commit/3c611b95fb79e5ac972019b76c7b24f46a3087fd))
- Switch to stable compose ([@AntsyLich](https://github.com/AntsyLich)) ([`2baffa6`](https://github.com/mihonapp/mihon/commit/2baffa62cade1abd978d5fd03151b47fc87fd31e))
- Switch from inorichi injekt to kohesive Injekt ([@AntsyLich](https://github.com/AntsyLich)) ([#1205](https://github.com/mihonapp/mihon/pull/1205))
  - Use custom injekt register with inorichi patch ([@AntsyLich](https://github.com/AntsyLich)) ([`83fd474`](https://github.com/mihonapp/mihon/commit/83fd4746eda1b99f35292b0c2211e606a421b3eb))
- Use TextFieldState in BasicTextField where applicable (p) ([#1201](https://github.com/mihonapp/mihon/pull/1201))
- Bump NDK version ([@AntsyLich](https://github.com/AntsyLich)) ([#1203](https://github.com/mihonapp/mihon/pull/1203))
- Move firebase permission removal to standard flavor ([@AntsyLich](https://github.com/AntsyLich)) ([`be671b4`](https://github.com/mihonapp/mihon/commit/be671b42cefd70180644e01bb065a18cb7701bf9))
- Adjust distinct checker in WidgetManager and run on default dispatcher (p) ([`9b8ab6a`](https://github.com/mihonapp/mihon/commit/9b8ab6acc25a5f99c9c5eebf9cc250975931c57c))
- Update resources exclusion rules (p) ([`481cfed`](https://github.com/mihonapp/mihon/commit/481cfedf08576cecfbb35616837bd8f627d8f959))
- Bump compile sdk to 35 (p) ([`37419cd`](https://github.com/mihonapp/mihon/commit/37419cdc26c2b5c4f8583fc2ba439b08fab42856))
- ChapterNavigator: dispatch page change only when needed (p) ([`f84d9a0`](https://github.com/mihonapp/mihon/commit/f84d9a08b4af768b1e9920c43cc445c86f5427fc))
- Remove usage of deprecated accompanist SystemUiController ([@AntsyLich](https://github.com/AntsyLich)) ([`2ba3f06`](https://github.com/mihonapp/mihon/commit/2ba3f0612c08c7021fed2f6d96cd538da2f34a13))
- Run PR check when base strings are changed ([@AntsyLich](https://github.com/AntsyLich)) ([`4051f18`](https://github.com/mihonapp/mihon/commit/4051f180a2e36e8a2cde6c55f0bea7952fdc4704))
  - Fix PR build check ([@AntsyLich](https://github.com/AntsyLich)) ([`9503082`](https://github.com/mihonapp/mihon/commit/9503082d44b5bd868ee1bfc42741dc978d1d9047))
- Cleanup .gitignore files ([@AntsyLich](https://github.com/AntsyLich)) ([`afa5002`](https://github.com/mihonapp/mihon/commit/afa50029882655af8d5eea40aed7644fce4564d8))
- Pass uncaught exception to default handler in GlobalExceptionHandler (so it's reported to crashlytics) ([@AntsyLich](https://github.com/AntsyLich)) ([`f3a2f56`](https://github.com/mihonapp/mihon/commit/f3a2f566c8a09ab862758ae69b43da2a2cd8f1db))

## [v0.16.5] - 2024-04-09
### Added
- Relative date for up to a week in the future ([@sirlag](https://github.com/sirlag)) ([#415](https://github.com/mihonapp/mihon/pull/415))
- Advance setting to install custom color profiles ([@wwww-wwww](https://github.com/wwww-wwww)) ([#523](https://github.com/mihonapp/mihon/pull/523))

### Changed
- Permanently enable 32-bit color mode ([@wwww-wwww](https://github.com/wwww-wwww)) ([#523](https://github.com/mihonapp/mihon/pull/523))

### Fixed
- Wrong dates in Updates and History tab due to time zone issues ([@sirlag](https://github.com/sirlag)) ([#402](https://github.com/mihonapp/mihon/pull/402))
  - Fix extra date header introduced by parent PR ([@sirlag](https://github.com/sirlag)) ([#415](https://github.com/mihonapp/mihon/pull/415))
  - Fix build time in about screen displayed in UTC ([@AntsyLich](https://github.com/AntsyLich)) ([`aed53d3`](https://github.com/mihonapp/mihon/commit/aed53d3bdc85ce0e899fbb90b9f9cad0f1b86480))
- App infinitely retries tracker update instead of failing after 3 tries ([@MajorTanya](https://github.com/MajorTanya)) ([#411](https://github.com/mihonapp/mihon/pull/411))
- Crash on Pixel devices (was introduced due to compose update) ([@AntsyLich](https://github.com/AntsyLich)) ([`ab06720`](https://github.com/mihonapp/mihon/commit/ab067209661eceefc04c65f6bdbfcaa8a1264651))
- Crash when opening some heif/heic images ([@az4521](https://github.com/az4521)) ([#466](https://github.com/mihonapp/mihon/pull/466))
- Crash when putting app in background while track date selection dialog is open ([@ivaniskandar](https://github.com/ivaniskandar)) ([`c348fac`](https://github.com/mihonapp/mihon/commit/c348fac78fac479fb123bd617c01c78b9ca851d5))
- Dates for saved images not following the specification (fixes date issue mainly on Samsung devices) ([@MajorTanya](https://github.com/MajorTanya)) ([#552](https://github.com/mihonapp/mihon/pull/552))
- Colors getting distorted when opening CMYK jpeg images ([@wwww-wwww](https://github.com/wwww-wwww)) ([#523](https://github.com/mihonapp/mihon/pull/523))

## [v0.16.4] - 2024-02-27
### Changed
- Don't include custom user agent for MAL (circumvents MAL block) ([@AntsyLich](https://github.com/AntsyLich)) ([`085ad8d`](https://github.com/mihonapp/mihon/commit/085ad8d44637c375a8ed24aba3a6f75f5b0cc9ee))

## [v0.16.3] - 2024-01-30
### Added
- Copy extension debug info when clicking logo or name in the extension details screen ([@MajorTanya](https://github.com/MajorTanya)) ([#271](https://github.com/mihonapp/mihon/pull/271))

### Changed
- Hide display cutoff setting in reader settings sheet if fullscreen is disabled ([@Riztard](https://github.com/Riztard)) ([#241](https://github.com/mihonapp/mihon/pull/241))
- Library update error filename to `mihon_update_errors.txt` from `tachiyomi_update_errors.txt` ([@mjishnu](https://github.com/mjishnu)) ([#253](https://github.com/mihonapp/mihon/pull/253))

### Fixed
- Bottom sheet UI issues on non-tablet devices ([@theolm](https://github.com/theolm)) ([#182](https://github.com/mihonapp/mihon/pull/182))
- Crash when switching screen while a list is scrolling ([@theolm](https://github.com/theolm)) ([#272](https://github.com/mihonapp/mihon/pull/272))
- Newly installed extensions not being recognized by Mihon ([@AwkwardPeak7](https://github.com/AwkwardPeak7)) ([#275](https://github.com/mihonapp/mihon/pull/275))
- Failing to refresh MAL token being inferred as token expiration ([@AntsyLich](https://github.com/AntsyLich)) ([`0f4de03`](https://github.com/mihonapp/mihon/commit/0f4de03d7a77b52490dc9a95e96a308b93b26e4f))

### Other
- Add `detekt` (kotlin code analyzer) to the project ([@theolm](https://github.com/theolm)) ([#216](https://github.com/mihonapp/mihon/pull/216))

## [v0.16.2] - 2024-01-28
### Changed
- Backup now contains scanlator filter of a series ([@jobobby04](https://github.com/jobobby04)) ([#166](https://github.com/mihonapp/mihon/pull/166))
- App icon scaling ([@AntsyLich](https://github.com/AntsyLich)) ([`26815c7`](https://github.com/mihonapp/mihon/commit/26815c7356111394665467c1e81255ac9ee33c1a))
- Tracker OAuth client to Mihon's (fixes login issue for Shikimori tracker) ([@AntsyLich](https://github.com/AntsyLich)) ([`e3f33e2`](https://github.com/mihonapp/mihon/commit/e3f33e24f5e928ac8a85d1f500fd42d4715fc6b5))
- Tracker user agents ([@AntsyLich](https://github.com/AntsyLich), [@kitsumed](https://github.com/kitsumed)) ([`e3f33e2`](https://github.com/mihonapp/mihon/commit/e3f33e24f5e928ac8a85d1f500fd42d4715fc6b5))
- Crash log filename to `mihon_crash_logs.txt` from `tachiyomi_crash_logs.txt` ([@MajorTanya](https://github.com/MajorTanya)) ([#234](https://github.com/mihonapp/mihon/pull/234))
- Don't try to refresh MAL token after refresh token expires ([@AntsyLich](https://github.com/AntsyLich)) ([`32188f9`](https://github.com/mihonapp/mihon/commit/32188f9f65009a18250674ef1bd6e57d351c1fba))

### Fixed
- "Flash screen on page change" making the screen full black ([@AntsyLich](https://github.com/AntsyLich)) ([`38d6ab8`](https://github.com/mihonapp/mihon/commit/38d6ab80ce868707829dbc81de4170afe3c2f2a5))
- Faulty MangaUpdates score in database ([@AntsyLich](https://github.com/AntsyLich)) ([`a024218`](https://github.com/mihonapp/mihon/commit/a024218410953a389b8af4880fa7ae6cc30124a2))
- Updating extension not reflecting correctly ([@AntsyLich](https://github.com/AntsyLich)) ([`cb06898`](https://github.com/mihonapp/mihon/commit/cb068984303f811692531bf6f14902ae118d8ac7))
- Inconsistent button height in "Data and storage" for some languages ([@theolm](https://github.com/theolm)) ([#202](https://github.com/mihonapp/mihon/pull/202))
- Chapter not being marked as read locally when refreshing Enhanced Trackers ([@Secozzi](https://github.com/Secozzi)) ([#219](https://github.com/mihonapp/mihon/pull/219))

### Other
- Make `last_modified_at` field in database be `0` on insert ([@kaiserbh](https://github.com/kaiserbh)) ([#113](https://github.com/mihonapp/mihon/pull/113))
- Remove usage of `.not()` where possible in code ([@AntsyLich](https://github.com/AntsyLich)) ([`3940740`](https://github.com/mihonapp/mihon/commit/39407407f282dbb7fa972b12053c26b3e3bd66d8))
- Use type-safe project accessors ([@theolm](https://github.com/theolm)) ([#194](https://github.com/mihonapp/mihon/pull/194))
- Legacy tracker model properties now has the same type as the domain ones ([@AntsyLich](https://github.com/AntsyLich)) ([#245](https://github.com/mihonapp/mihon/pull/245))

## [v0.16.1] - 2024-01-18
### Changed
- Branding to Mihon (for references we missed) ([@AntsyLich](https://github.com/AntsyLich)) ([`6539406`](https://github.com/mihonapp/mihon/commit/653940613d661eb371aab3b3c3a8181e4e308c43))
- Preview builds are now called Beta builds ([@AntsyLich](https://github.com/AntsyLich)) ([`3c3a1cd`](https://github.com/mihonapp/mihon/commit/3c3a1cd448ab1f653ddd12b2afe0cba38968d1b9))

### Fixed
- App icon not following the [specification](https://developer.android.com/develop/ui/views/launch/icon_design_adaptive) ([@AntsyLich](https://github.com/AntsyLich)) ([`1849715`](https://github.com/mihonapp/mihon/commit/18497154183356bb0d469b27827f9f7d6b7a3130))
- MangaUpdates default score being set to -1.0 ([@AntsyLich](https://github.com/AntsyLich)) ([`99fd273`](https://github.com/mihonapp/mihon/commit/99fd2731f5d9d374700e89fa67d4d5bf611bbafa))

## [v0.16.0] - 2024-01-16
### Changed
- Branding to Mihon ([@AntsyLich](https://github.com/AntsyLich))
- Minimum supported Android version to 8 ([@AntsyLich](https://github.com/AntsyLich)) ([`dfb3091`](https://github.com/mihonapp/mihon/commit/dfb3091e380dda3e9bfb64bf5c9a685cf3a03d0e))

[unreleased]: https://github.com/mihonapp/mihon/compare/v0.21.3...main
[v0.21.3]: https://github.com/mihonapp/mihon/compare/v0.21.2...v0.21.3
[v0.21.2]: https://github.com/mihonapp/mihon/compare/v0.21.1...v0.21.2
[v0.21.1]: https://github.com/mihonapp/mihon/compare/v0.21.0...v0.21.1
[v0.21.0]: https://github.com/mihonapp/mihon/compare/v0.20.4...v0.21.0
[v0.20.4]: https://github.com/mihonapp/mihon/compare/v0.20.3...v0.20.4
[v0.20.3]: https://github.com/mihonapp/mihon/compare/v0.20.2...v0.20.3
[v0.20.2]: https://github.com/mihonapp/mihon/compare/v0.20.1...v0.20.2
[v0.20.1]: https://github.com/mihonapp/mihon/compare/v0.20.0...v0.20.1
[v0.20.0]: https://github.com/mihonapp/mihon/compare/v0.19.9...v0.20.0
[v0.19.9]: https://github.com/mihonapp/mihon/compare/v0.19.8...v0.19.9
[v0.19.8]: https://github.com/mihonapp/mihon/compare/v0.19.7...v0.19.8
[v0.19.7]: https://github.com/mihonapp/mihon/compare/v0.19.6...v0.19.7
[v0.19.6]: https://github.com/mihonapp/mihon/compare/v0.19.5...v0.19.6
[v0.19.5]: https://github.com/mihonapp/mihon/compare/v0.19.4...v0.19.5
[v0.19.4]: https://github.com/mihonapp/mihon/compare/v0.19.3...v0.19.4
[v0.19.3]: https://github.com/mihonapp/mihon/compare/v0.19.2...v0.19.3
[v0.19.2]: https://github.com/mihonapp/mihon/compare/v0.19.1...v0.19.2
[v0.19.1]: https://github.com/mihonapp/mihon/compare/v0.19.0...v0.19.1
[v0.19.0]: https://github.com/mihonapp/mihon/compare/v0.18.0...v0.19.0
[v0.18.0]: https://github.com/mihonapp/mihon/compare/v0.17.1...v0.18.0
[v0.17.1]: https://github.com/mihonapp/mihon/compare/v0.17.0...v0.17.1
[v0.17.0]: https://github.com/mihonapp/mihon/compare/v0.16.5...v0.17.0
[v0.16.5]: https://github.com/mihonapp/mihon/compare/v0.16.4...v0.16.5
[v0.16.4]: https://github.com/mihonapp/mihon/compare/v0.16.3...v0.16.4
[v0.16.3]: https://github.com/mihonapp/mihon/compare/v0.16.2...v0.16.3
[v0.16.2]: https://github.com/mihonapp/mihon/compare/v0.16.1...v0.16.2
[v0.16.1]: https://github.com/mihonapp/mihon/compare/v0.16.0...v0.16.1
[v0.16.0]: https://github.com/mihonapp/mihon/compare/a9c7cbf...v0.16.0

## INKVERSE architecture — navigation contract

- Added a framework-agnostic top-level section model for Home, Read, Watch, Discover and Profile.
- Added immutable navigation state, feature destination identifiers and a pure event reducer in `feature:home`.
- Documented the adapter boundary to preserve the existing Navigation 3 graph, manga reader and anime player until each integration is migrated and verified.

## INKVERSE architecture v4

- Added unit tests for the framework-independent INKVERSE navigation reducer.
- Added a transitional mapping from existing Mihon-derived top-level tabs to INKVERSE sections.
- Added unit tests documenting the legacy-tab mapping.
- No existing tab labels, destinations, anime flows, reader screens, or player behavior were replaced in this step.
- Gradle tests could not be executed in the build environment because the Gradle 9.9.4 distribution could not be downloaded (`services.gradle.org` DNS/network unavailable).

## INKVERSE arquitetura — etapa 5

- Adicionados contratos de domínio independentes para Watch: IDs, anime, episódios, pedido de reprodução, progresso e repositório.
- Documentado o inventário real da implementação legada e as regras para integrar catálogo, persistência e player sem duplicar sistemas.
- Nenhuma tela, tabela ou implementação de player foi movida nesta etapa.
- Compilação e testes permanecem pendentes de execução em ambiente com Gradle/Android SDK disponíveis.

## INKVERSE etapa 6 — integração de dados do Watch

- Implementado `WatchRepositoryImpl` no módulo `data`, usando as tabelas SQLDelight de anime já existentes.
- Ligado o contrato `WatchRepository` ao Metro `AppScope`.
- Adicionadas consultas de biblioteca, detalhes e episódios para o módulo Watch.
- Progresso e estado assistido continuam usando as consultas existentes; nenhuma tabela nova ou migração foi criada.
- A compilação permanece pendente porque o ambiente não conseguiu baixar o Gradle 9.9.4 de `services.gradle.org`.

## INKVERSE architecture v7

- Added engine-neutral Watch playback snapshot and resume/completion policy.
- Added unit tests for playback policy and progress conversion.
- Documented the remaining app-layer adapter work; existing MPV persistence is unchanged.

## Etapa 8 — experiência de leitura

- Adicionados contratos de layout e direção de leitura ao módulo `feature:read`.
- Adicionada política pura para normalização de página, progresso e conclusão de capítulo.
- Adicionados testes unitários para as regras de progresso.
- Leitor legado e persistência existentes permanecem inalterados; integração com UI e banco fica para etapa posterior.

## INKVERSE etapa 9 — integração do progresso de leitura

- `ReaderViewModel` usa `ReadProgressPolicy` do módulo `feature:read` pra normalizar o índice da página.
- Numeração visual continua iniciada em 1; conclusão continua na última página e o modo anônimo permanece respeitado.
- Persistência e histórico existentes preservados, sem segundo banco de progresso.

## INKVERSE etapa 10 — domínio da biblioteca de leitura

- Adicionado `ReadLibraryEntry`, snapshot imutável de um título salvo, com progresso agregado por capítulos e indicador de retomada.
- Filtros puros (todos, em andamento, não lidos, concluídos) e ordenação determinística no módulo `feature:read`, com testes unitários.
- Ainda não ligado ao `LibraryViewModel`, às consultas SQLDelight nem à interface; sem mudança de schema nem migração.

## INKVERSE etapa 11 — ponte da biblioteca de leitura

- Adicionado adaptador entre `LibraryManga` e o domínio de biblioteca de leitura do INKVERSE (`ReadLibraryEntryMapper`, no módulo `app`).
- Capítulo/página de retomada não são inventados: ficam nulos até virem do histórico real do leitor; nenhuma tela muda nesta etapa.

## INKVERSE etapa 12 — progresso visual na biblioteca

- Barra de progresso de leitura por obra nos três modos da biblioteca (lista, grade confortável e grade compacta), calculada de `readCount / totalChapters` do agregado existente.
- Barra oculta quando o total de capítulos é zero/desconhecido; progresso por capítulos, sem segunda fonte de verdade.

## INKVERSE etapa 13 — categorias por formato

- Criadas seções de biblioteca para Todos, Mangás, Manhwas, Manhuas e HQs.
- Adicionadas regras puras de filtragem por tipo e resumo de contagens para a UI.
- Adicionado teste de filtragem e contagens.
- Classificação automática e abas visuais ainda dependem de uma fonte confiável do tipo de conteúdo por obra.

## INKVERSE etapa 14 — filtros de formato na biblioteca

- Segunda faixa de abas Todos/Mangás/Manhwas/Manhuas/HQs com contadores na biblioteca, sem substituir as categorias personalizadas.
- Filtro de formato atua sobre a lista exibida, usando o adaptador `ReadLibraryEntryMapper`.
- Classificação editorial continua pendente: o mapper atual marca os itens como `MANGA`, então Manhwas/Manhuas/HQs ficam com contagem zero até existir classificação por metadados ou escolha manual persistida.

## INKVERSE etapa 15 — classificação de conteúdo

- Adicionada política conservadora de classificação por marcadores explícitos nos metadados.
- O adaptador da biblioteca passou a usar título e gêneros para sugerir o formato, aceitando também uma substituição manual explícita.
- Adicionados testes unitários para marcadores, prioridade manual e fallback.
- A persistência e a tela de edição da classificação manual continuam pendentes.

## INKVERSE etapa 16 — classificação manual persistida

- Escolha manual de formato persistida com marcador reservado no campo de anotações existente, sem migração de banco.
- Anotações do usuário preservadas ao definir, trocar ou limpar a classificação.
- Adaptador da biblioteca prefere a classificação manual explícita antes da automática por metadados.
- `LibraryViewModel.setInkverseContentType` como ponto de persistência; diálogo de edição na UI ainda pendente.
- Testes unitários de gravar/ler, trocar e limpar a classificação.

## INKVERSE etapa 17 — editor de formato na biblioteca

- Ação "Classificar N selecionada(s)" na biblioteca quando há obras selecionadas.
- Diálogo para escolher Mangá, Manhwa, Manhua, HQ ou Automático, aplicado em lote às selecionadas.
- Classificação persistida pelo marcador nas anotações existentes, preservando o restante; seleção limpa após salvar.
- Editor em lote; menu individual por capa e esconder o marcador das anotações continuam pendentes.

## INKVERSE etapa 18 — visão geral INKVERSE na tela da obra

- Cartão INKVERSE nos layouts compacto e tablet da tela de detalhes existente, sem segunda tela paralela.
- Exibe o formato calculado pelo classificador existente, respeitando a classificação manual salva nas anotações.
- Exibe capítulos lidos/total e percentual usando os capítulos já carregados pela tela; sem capítulos, informa progresso indisponível.
- Não cria segunda fonte de verdade nem altera o fluxo legado de leitura.

## INKVERSE etapa 19 — contrato de histórico de leitura

- Adicionados `ReadHistoryEntry` e `ReadHistoryPolicy`: página visível (base 1) a partir do índice legado e associação segura da última posição ao item da biblioteca.
- Adaptador `Chapter.toInkverseReadHistory` sobre a entidade persistida existente, ignorando IDs inválidos e sem inventar timestamp.
- Sem segunda base de dados, sem nova tela e sem alterar o fluxo do leitor; testes unitários de normalização e associação por obra.

## INKVERSE etapa 20 — retomada de leitura na biblioteca

- A ação Continuar lendo prioriza capítulo parcialmente lido (`lastPageRead > 0`), retomando a página salva pelo leitor existente.
- Sem capítulo parcial, mantém o comportamento legado de abrir o próximo capítulo não lido.
- Sem armazenamento duplicado; entre vários capítulos parciais a escolha é determinística pelo maior `sourceOrder`, pois não há timestamp de última abertura por capítulo.

## INKVERSE etapa 21 — posição da página no histórico

- O histórico de leitura passa a transportar a última página persistida do capítulo (`chapter.user_last_page_read`) até a tela.
- Itens do histórico com posição salva exibem `Página N` (índice base 0 gravado pelo leitor, exibido base 1), sem total nem percentual.
- Consultas SQL, modelo de domínio, mapper e dados de preview atualizados; sem segunda fonte de dados.

## INKVERSE etapa 22 — numeração correta da página no histórico

- A página exibida no histórico passa a usar `ReadHistoryPolicy.toVisiblePageNumber` (regra da etapa 19), convertendo o índice base 0 salvo pelo leitor para numeração base 1, sem segunda implementação da conversão.
- Índice salvo 7 exibe `Página 8`; valor zero continua oculto, pois não distingue capítulo não iniciado de leitura salva na primeira página.
- Persistência e seleção do capítulo de retomada inalteradas.

## INKVERSE etapa 23 — estado de leitura no histórico

- O histórico passa a transportar o estado persistido do capítulo (`chapter.user_read`) até a tela, sem inferir conclusão apenas pela posição da página.
- Itens do histórico exibem `Concluído`, `Em andamento` ou `Acessado`; a página salva aparece apenas em capítulo não concluído com progresso positivo.
- Consultas SQL, modelo de domínio, mapper e dados de preview atualizados na mesma ordem de colunas.

## INKVERSE etapa 24 — estado confiável da biblioteca

- Estado de leitura da biblioteca consolidado em `ReadLibraryStatus` (não iniciada, em andamento, concluída e desconhecida), derivado só dos contadores persistidos e de página salva conhecida.
- Página salva indica leitura em andamento mesmo antes de um capítulo ser marcado como lido; sem total de capítulos e sem página salva, o estado é desconhecido em vez de inventado.
- Filtros da biblioteca reutilizam o estado derivado; adicionados percentual inteiro de progresso e testes de leitura parcial e de totais indisponíveis.

## INKVERSE etapa 25 — resumo da biblioteca

- A biblioteca exibe cartões de resumo da categoria selecionada (obras, em andamento, concluídas, capítulos lidos/total e progresso geral), com rolagem horizontal, reutilizando os itens já carregados sem segunda fonte de dados.
- Percentual geral indisponível (`—`) quando o total de capítulos é desconhecido, em vez de zero enganoso; obras sem total contam como obras, mas não ampliam o denominador.
- Agregação no domínio (`ReadLibraryOverview`/`ReadLibraryOverviewPolicy`) com teste de agregação e do caso sem total de capítulos.

## INKVERSE etapa 26 — resumo confiável da Home

- A Home resume contagens reais deduplicadas por ID: obras acessadas recentemente (sem sugerir o total da biblioteca) e capítulos novos por ID de capítulo, ignorando identificadores negativos.
- Agregação no domínio (`HomeDashboardSummary`/`HomeDashboardPolicy` em `feature/home`) com testes de deduplicação e ausência de dados; nenhum dado fictício de recomendação.

## INKVERSE etapa 27 — contrato de descoberta

- Contrato neutro de descoberta em `feature/home` (`HomeCatalogFormat`/`HomeCatalogItem`/`HomeDiscoveryFilter`/`HomeDiscoveryPolicy`): formatos mangá, manhwa, manhua, HQ e anime, filtro puro por formato, texto (sem maiúsculas, limite de 120 caracteres) e gêneros normalizados, com testes.
- Nenhuma tela muda e nenhum catálogo remoto é conectado nesta etapa: adaptadores futuros fornecem metadados reais, sem inferir formato pelo título; a busca global existente segue como fluxo operacional.

## INKVERSE etapa 28 — adaptadores de catálogo

- Fronteira de integração da descoberta unificada em `feature/home`: `HomeCatalogSourceEntry` (registro de fonte real, `ALL` rejeitado como formato de conteúdo) e `HomeCatalogAdapter` (`adapt` normaliza texto/gêneros e qualifica o ID com a chave da fonte; `merge` deduplica por ID qualificado preservando a ordem e a primeira ocorrência), com testes.
- Nenhuma tela muda e nenhum repositório de extensões ou serviço externo é conectado nesta etapa: os chamadores fornecem registros reais, sem títulos, gêneros, URLs ou recomendações fabricados.

## INKVERSE etapa 29 — adaptador da biblioteca pro catálogo da Home

- `LibraryHomeCatalogAdapter` no app adapta os `LibraryManga` já persistidos pro modelo de descoberta unificada (`HomeCatalogSourceEntry`/`HomeCatalogAdapter`), com formato pelo `ReadContentClassifier` respeitando o override manual das anotações e ID qualificado por fonte+obra; registros inválidos (ID/fonte não positivos ou título em branco) ficam de fora.
- Nenhuma tela muda: é adaptador da biblioteca local, sem busca remota, sem enumerar catálogos das fontes e sem anime, que precisa de contrato próprio antes de entrar no catálogo unificado.

## INKVERSE etapa 30 — pesquisa unificada

- `HomeDiscoveryPolicy.search` aplica os filtros existentes (formato e gêneros) e ordena por relevância textual: título exato, prefixo do título, ocorrência no título e ocorrência no subtítulo; empates preservam a ordem original e consulta vazia mantém a ordem filtrada.
- Nenhuma tela muda: opera sobre `HomeCatalogItem` dos adaptadores, sem rede, sem paginação e sem anime sem adaptador que forneça esses itens.

## INKVERSE etapa 31 — coordenação de pesquisa em múltiplas fontes

- `HomeCatalogSearchProvider` é a fronteira por fonte e `HomeCatalogSearchCoordinator` consulta os provedores em paralelo com `supervisorScope`: a falha de uma fonte não cancela os resultados das outras, cancelamento propaga, a consulta é normalizada (aparada e limitada) e os resultados são mesclados por ID qualificado pela fonte.
- Nenhuma tela muda: é a camada de orquestração pronta pra provedores; ligar as extensões/fontes concretas na interface é a próxima integração.

## INKVERSE etapa 32 — adaptador de pesquisa para fontes instaladas

- `InstalledSourceHomeSearchProvider` pesquisa uma `HttpSource` instalada pela API nativa `getSearchManga` (rede em `Dispatchers.IO`) e converte os resultados pra `HomeCatalogSourceEntry`, com identidade qualificada pela fonte, gêneros, autoria e formato pelo `ReadContentClassifier`.
- `InstalledSourceHomeSearchProviderFactory` obtém as fontes online carregadas pelo `SourceManager`.
- Nenhuma tela muda: ainda falta injetar o adaptador num ViewModel/rota de descoberta; anime não entra, pois `getOnlineSources()` fornece fontes de mangá.

## INKVERSE etapa 33 — pesquisa na Home

- `DiscoveryViewModel` mantém consulta, carregamento, resultado e erro, criando os provedores a partir das fontes online do `SourceManager` e executando a pesquisa multi-fonte com falhas isoladas por fonte.
- Nova seção `SecaoDescoberta` no Início: campo de pesquisa, resumo das fontes consultadas/que falharam e até 12 resultados (título, formato, fonte e subtítulo).
- Limites: resultados ainda sem navegação pra obra, sem filtros interativos de formato/gênero e só fontes de mangá/quadrinhos (`HttpSource`); anime não entra nesta etapa.

## INKVERSE etapa 34 — filtros e carregamento progressivo

- A seção de descoberta ganha filtros interativos por formato (FilterChips) e por gêneros derivados dos metadados retornados pelas fontes, sem gênero inventado; vários gêneros podem ser selecionados e todos precisam estar presentes no item.
- A lista apresenta 12 resultados inicialmente e revela mais 12 por interação ("Mostrar mais resultados"); a filtragem é local sobre o resultado da pesquisa atual, sem paginação remota das extensões.
- Limites: capas e navegação pra detalhes ainda não ligadas (o `HomeCatalogItem` não transporta rota/capa tipada) e anime fora dos provedores `HttpSource` de mangá.

## INKVERSE etapa 35 — capas na descoberta

- `HomeCatalogSourceEntry`/`HomeCatalogItem` ganham `coverUrl` opcional, normalizado no adaptador (em branco vira `null`); o provedor de fontes instaladas transporta `SManga.thumbnail_url`, sem sintetizar URL de capa.
- Os cartões de resultado da descoberta exibem a capa com Coil 3 `AsyncImage` (76×108, recorte) ou um placeholder neutro quando a fonte não fornece capa, junto de até três gêneros.
- Limites: o cartão ainda não abre a tela de detalhes (falta o payload de navegação tipado); integração de catálogo de anime e paginação remota fora desta etapa.

## INKVERSE etapa 36 — navegação a partir da descoberta

- Os cartões de descoberta agora são acionáveis quando o identificador da fonte pode ser interpretado como ID numérico; ao tocar, abre a tela da fonte (`BrowseSourceRoute`) com o título como consulta inicial, e a interface sinaliza quando a fonte não pode ser resolvida.
- Limite deliberado: abre a busca da fonte pelo título, não a ficha exata da obra, e não insere nada na biblioteca. A rota de detalhe remoto (`sourceId` + URL do conteúdo, `fetchMangaDetails`) é a próxima etapa.

## INKVERSE etapa 37 — detalhes individuais na descoberta

- Adicionada a rota serializável `DiscoveryMangaDetailsRoute` (fonte + URL original da obra + título) e a tela de detalhes da descoberta, registrada no `AppNavGraph`; tocar num cartão agora abre a ficha da obra em vez da busca da fonte.
- A tela resolve a fonte instalada pelo `SourceManager` e consulta detalhes e capítulos em IO pela API suspensa atual (`getMangaUpdate`); exibe capa, título, autor, artista, status, gêneros, sinopse e a lista de capítulos retornada. Falha de fonte aparece como erro na tela; falha nos capítulos mantém os detalhes com lista vazia.
- Limites: a obra ainda não é inserida na base local nem aparece na biblioteca, e os capítulos ainda não navegam para o leitor; adicionar à biblioteca fica pra integração seguinte com `NetworkToLocalManga` e o fluxo de leitura existente.

## INKVERSE etapa 38 — integração da descoberta com a biblioteca

- A tela de detalhes da descoberta ganhou o botão **Adicionar à biblioteca**: converte a obra com `SManga.toDomainManga(sourceId)`, persiste pelo `NetworkToLocalManga`, marca o favorito e navega pra ficha padrão (`MangaRoute`), com estado de carregamento e erro na tela. `AppGraph` expõe `networkToLocalManga` e `updateManga`.
- Limites: duplicata segue o comportamento existente de `insertNetworkManga` (obra já na biblioteca mantém os dados do usuário); a lista de capítulos da descoberta ainda não abre capítulo direto — a leitura começa pela ficha padrão.

## INKVERSE etapa 39 — encaminhamento da descoberta para o fluxo de leitura

- Cada capítulo da lista de descoberta ganhou a ação **Abrir**: prepara/adiciona a obra pelo `NetworkToLocalManga` (marcando o favorito), guarda o ID local no estado da tela e abre a ficha padrão (`MangaRoute`), reutilizando o leitor existente sem criar um segundo. Ações seguintes reutilizam o ID sem repetir a inclusão, e o botão principal vira **Abrir obra na biblioteca** depois da primeira inclusão. A data de publicação do capítulo é exibida formatada.
- Limite explícito: a ação do capítulo ainda encaminha para a ficha padrão, sem selecionar nem abrir aquele capítulo diretamente, e a lista remota ainda não é sincronizada aqui; o próximo passo integra `UpdateMangaFromRemote`/`SyncChaptersWithSource` antes da abertura direta.

## INKVERSE correcao 143 — WatchRepositoryImpl compilando

- O Montar INKVERSE deu vermelho em `:data:compileReleaseKotlin`: `getAnimeIdByEpisode` seleciona uma coluna só, então o SQLDelight gera a consulta sem overload com mapper, e a chamada do pacote 109 passava `{ it }` a mais ("Too many arguments" / "Unresolved reference 'it'"). Removido o lambda, igual ao uso já existente no `AnimeBanco`. Sem mudança de tela nem de comportamento.

## INKVERSE correcao 144 — modulo do app compilando

- O Montar INKVERSE deu vermelho em `:app:compileReleaseKotlin` com 4 erros antigos da leva de anime: escape com barra simples na regex de selos do `AnimeBanco` (o Kotlin nao aceita; barra dobrada, mesma regex), capa personalizada tratando o tipo gerado `GetAnimeCustomCover` como texto (coluna anulavel; agora extrai `custom_thumbnail_url`) e `stringResource` dentro do clique de copiar no `AnimeDiagnostico` (titulo lido antes, no corpo composable). Sem mudanca de tela nem de comportamento.

## INKVERSE etapa 42 — fronteira de dominio do Watch

- Os contratos de anime/reproducao (`WatchAnime`, `WatchEpisode`, IDs, `WatchPlaybackRequest`, `WatchPlaybackProgress`, `WatchRepository`) e as regras puras de retomada/conclusao (`WatchPlaybackSnapshot`/`WatchPlaybackPolicy`), com o teste, saem de `:feature:watch` para `:domain`, no pacote `app.inkverse.domain.watch` (so a linha do pacote muda). `:data` continua implementando `WatchRepository` sem depender de `:feature:watch` — some a dependencia invertida `:data -> :feature:watch` — e `:feature:watch` passa a depender de `:domain`. Sem mudanca de tela, de comportamento, de tabela ou de migracao SQLDelight.

## INKVERSE etapa 43 — progresso unificado

- Contrato puro de progresso unificado no modulo `:domain` (`app.inkverse.domain.progress`), independente de Android, Compose, banco de dados e player: `UnifiedProgressEntry` representa uma unidade retomavel de leitura ou reproducao, com `ProgressMediaType` separando `MANGA` e `ANIME`, IDs opacos em texto (sem colisao entre subsistemas), posicao, total, miniatura e timestamp. A fracao de progresso e limitada a `0..1` e total desconhecido ou zero retorna `0`. `UnifiedProgressFeed.merge` combina mangas e animes, descarta posicao zero, deduplica pela chave tipada mantendo a atualizacao mais recente, ordena por timestamp decrescente com desempate deterministico pela chave e aplica o limite (20 por padrao), com testes unitarios. Sem mudanca de tela, persistencia, migracao ou navegacao; a ligacao com os repositorios de historico/Watch e a lista combinada ficam pra etapas posteriores.

## INKVERSE etapa 44 — integracao do progresso unificado

- Feed unificado de retomada ligado aos dados reais, ainda sem tela: contrato `UnifiedProgressRepository` em `:domain` e adaptador `UnifiedProgressRepositoryImpl` em `:data` com binding Metro em `AppScope`, combinando o historico de leitura (`HistoryRepository`) com a fila de continuar assistindo (`WatchRepository`) pela politica `UnifiedProgressFeed.merge` da etapa 43. IDs tipados pelo `ProgressMediaType`, titulos, miniaturas, posicao e timestamps mapeados para `UnifiedProgressEntry`; manga entra com a pagina visivel (`lastPageRead + 1`, capitulo na primeira pagina entra com posicao 1) e total desconhecido (`0`, sem percentual inventado), e o timestamp de reproducao vem de `anime_history.watched_at`, propagado pelo novo campo `updatedAtEpochMs` de `WatchEpisode` (default `0`, construtores existentes intactos). A tela unica de continuar lendo/assistindo e a navegacao pro leitor/player ficam pra etapa de UI.

## INKVERSE etapa 45 — central de continuidade na Home

- A Home ganha a fileira unica "Continuar lendo e assistindo" (`SecaoContinuarUnificado` + `UnifiedProgressViewModel` em `ui/inicio/continuefeed`, padrao Metro/`metroViewModel` e `collectAsStateWithLifecycle` do projeto, atualizando no `ON_RESUME`): cartoes do feed unificado das etapas 43-44 ordenados por timestamp, com capa ou inicial do titulo, selo Manga/Anime, capitulo/episodio e barra de progresso so quando o total e conhecido (manga nao inventa percentual). Tocar num manga abre o capitulo salvo no leitor (`ReaderActivity.newIntent`); tocar num anime correlaciona o episodio com `AnimeBanco.continuarAssistindo` (limite 50) e retoma pelo caminho existente (`retomarEpisodioSalvo`, agora `internal`), preservando servidores e posicao, com erro em portugues na secao; no modo anonimo os animes somem da fileira, como na secao anterior. Saem da Home a secao antiga "Continuar assistindo", o cartao destaque "Ultima leitura" e a fileira "Continue lendo", substituidos pela fileira unificada; o estado vazio inicial ("Seu proximo universo comeca aqui" + botao "Abrir a biblioteca") foi mantido. Sem tabela nem migracao nova. Textos fixos em portugues (limite do pacote 75).

## INKVERSE etapa 46 — apresentacao consistente da Home

- Politica pura de apresentacao da Home em `:feature:home` (`app.inkverse.feature.home.domain`), sem tela: `HomePresentationPolicy.prepare` valida e normaliza IDs e titulos das secoes, mantem apenas a primeira ocorrencia de cada ID de secao e de cada ID de cartao por secao (ignorando diferencas de caixa), remove cartoes com ID ou titulo em branco, normaliza titulo, subtitulo e URL da arte, limita a quantidade de cartoes por secao (12 por padrao) e remove secoes que ficaram sem cartoes, retornando `HomePresentation` com estado explicito `CONTENT`/`EMPTY` e a contagem exata de cartoes visiveis, com testes unitarios. A politica nao escolhe nem gera recomendacoes personalizadas: ordenacao e relevancia continuam com as fontes/repositorios que fornecem as secoes, e a integracao com a UI consome `HomePresentation` no ponto em que os dados da Home sao preparados. Sem mudanca de tela, persistencia, migracao ou navegacao.

## INKVERSE etapa 47 — recomendacoes explicaveis

- Politica pura de recomendacoes explicaveis em `:feature:home` (`app.inkverse.feature.home.discovery`), sem tela: `HomeRecommendationProfile` recebe pesos de generos, formatos preferidos e IDs excluidos a partir de sinais explicitos do usuario, e `HomeRecommendationPolicy.rank` ranqueia somente itens reais fornecidos pelo catalogo conectado, somando o peso de cada genero correspondente e o bonus de formato preferido (`FORMAT_MATCH_BONUS`), com empates preservando a ordem original do catalogo. Itens excluidos pelo perfil nao aparecem (comparacao sem diferenciar maiusculas/minusculas), itens com pontuacao zero nao sao recomendados e ausencia de sinais compativeis retorna lista vazia em vez de inventar recomendacoes; cada `HomeRecommendation` expoe pontuacao, generos correspondentes e correspondencia de formato, com testes unitarios. A coleta automatica de preferencias do historico, a persistencia de preferencias e a secao visual na Home permanecem integracoes posteriores. Sem mudanca de tela, persistencia, migracao ou navegacao.

## INKVERSE etapa 48 — perfil de recomendacao

- Fabrica pura do perfil de recomendacao em `:feature:home` (`app.inkverse.feature.home.discovery`), sem tela: `HomeRecommendationProfileFactory.fromInteractions` constroi o `HomeRecommendationProfile` da etapa 47 a partir de interacoes ja resolvidas para IDs qualificados do catalogo, normalizando IDs e generos, ignorando IDs de interacao desconhecidos, dando peso basico aos generos dos itens efetivamente abertos (pesos explicitos do usuario tem prioridade), inferindo formatos preferidos pela frequencia das interacoes com desempate deterministico e limite configuravel, e preservando as exclusoes explicitas normalizadas. A fabrica nao equipara IDs internos de historico de leitura/assistindo a IDs do catalogo: a camada de integracao precisa fornecer o mapeamento confiavel entre registros de progresso e IDs qualificados das fontes, sem inferencia automatica de identidade nem sinais fabricados, com testes unitarios. Sem mudanca de tela, persistencia, migracao ou navegacao.

## INKVERSE etapa 49 — aprendizagem de preferências

- Adicionado `HomePreferenceInteraction`, um evento de interação com ID qualificado de catálogo, formato, gêneros, tipo e timestamp.
- Adicionada política pura `HomePreferenceLearning` para agregar sinais de abertura, progresso, conclusão e dispensa.
- A influência diminui em buckets de 30 dias; o instante atual é injetado pelo chamador para manter o cálculo determinístico e testável.
- Preferências explícitas substituem os pesos inferidos para o mesmo gênero; exclusões são normalizadas e preservadas.
- Eventos `DISMISS` reduzem a afinidade, sem criar pesos positivos por si sós.
- Adicionados testes unitários para recência, precedência de preferências explícitas e dispensa.
- Limite: esta etapa fornece o motor de aprendizagem em memória; persistência dos eventos e conexão automática aos repositórios de histórico ainda dependem de adaptadores com IDs de catálogo resolvidos.

## INKVERSE etapa 50 — persistência das interações de recomendação

- Adicionada a interface `HomePreferenceInteractionStore` para registrar, listar, remover e limpar interações de recomendação.
- Adicionado `PersistentHomePreferenceInteractionStore`, usando `PreferenceStore` do aplicativo para persistência local.
- Formato compacto com campos codificados em hexadecimal para proteger IDs e gêneros que contenham delimitadores.
- Retenção limitada aos 500 eventos mais recentes por padrão, configurável pelo construtor.
- Duplicatas exatas de item/tipo/instante são substituídas ao registrar novamente.
- Adicionados testes para gravação/leitura, remoção, limpeza e limite de retenção.
- Limite: o adaptador fornece persistência local, mas a captura automática dos eventos pelos fluxos de leitura e reprodução ainda precisa ser conectada.

## INKVERSE correcao 154 — view do historico no banco existente

- O print do aparelho mostrou "no such column: lastPageRead" na fileira "Continuar lendo e assistindo": os pacotes 124 e 126 mudaram a definicao da view `historyView` (colunas `lastPageRead` e `chapterRead`) sem migracao, entao o banco ja instalado ficou com a view antiga. A migracao nova `29.sqm` apaga e recria a view com a definicao atual na primeira abertura apos atualizar, sem tocar em tabela nem apagar dado. Instalacao nova ja nascia certa. Sem mudanca de tela.

## INKVERSE etapa 52 — provedor do perfil de recomendação

- Adicionado `HomeRecommendationProfileProvider` em `:feature:home`, que lê as interações persistidas do `HomePreferenceInteractionStore` (etapa 50) e delega o cálculo ao motor de aprendizagem `HomePreferenceLearning` (etapa 49), ligando persistência e aprendizagem sem tela nova.
- O chamador informa o instante atual, pesos explícitos de gêneros e IDs excluídos, mantendo o resultado determinístico e testável.
- Limite: o provedor não converte IDs internos do histórico de leitura/anime em IDs de catálogo; essa resolução continua na camada de integração, com IDs qualificados pela fonte, e a seção visual de recomendações na Home ainda depende desse ponto de composição.

## INKVERSE pacote 156 — layout muda o app todo

- Trocar o layout em Configuracoes -> Aparencia agora muda o app inteiro, nao so a barra de baixo: cada layout aplica a paleta dele (fundo, superficies, cartoes, destaque, texto e bordas) e a tipografia dele pelo tema global, valendo em Inicio, Biblioteca, Navegar, Historico, Mais, detalhes, listas e grades. INKVERSE continua o padrao e intocado; Kototoro mantem a cor de destaque do tema de cor escolhido e o terciario continua vindo dele; nos layouts de streaming o fundo e escuro como nos apps de referencia, mesmo com tema claro.
- Inicio ganha gradiente de heroi na identidade do layout, fileiras com capas maiores, titulos de secao maiores nos streamings e borda em gradiente no cartao "Seu universo"; a grade da Biblioteca usa o espacamento e a largura de capa do layout; capas ganham borda sutil nos layouts escuros. A previa do seletor mostra fundo, capas e barra nas cores reais de cada layout, e as descricoes viraram recurso de idioma.
- Inspiracao visual generica (Netflix, Crunchyroll, Kototoro, Prime Video e Disney+), sem logo nem marca; nenhuma funcao muda.

## INKVERSE pacote 157 — baixar os próximos 3 automaticamente (item 36 do PDF)

- Nova opção "Baixar automaticamente os próximos 3 episódios" em Mais -> Downloads de anime, desligada por padrão. Ligada, ao assistir um episódio os 3 seguintes entram na fila de download que já existe, com o servidor e a qualidade lembrados; quem já está baixado, na fila, pausado ou com erro não duplica nem é reativado sozinho. Respeita o "baixar só no Wi-Fi" (sem Wi-Fi, nem busca servidor) e o modo anônimo não dispara. Torrent, servidor local e DASH continuam sem baixar, como no download manual.

## INKVERSE pacote 158 — agendar downloads pra madrugada (item 37 do PDF)

- Nova opção "Agendar downloads pra madrugada" em Mais -> Downloads de anime, desligada por padrão, com janela de horário configurável (padrão das 2h às 7h, toque pra mudar a hora de começo e de fim). Ligada, a fila só baixa dentro da janela: fora dela os episódios ficam "Aguardando o horário" sem perder o lugar, o download em andamento pausa quando a janela fecha e continua de onde parou na próxima, e o agendamento acorda sozinho mesmo com o app fechado. O "baixar só no Wi-Fi", o limite de velocidade e os demais limites continuam valendo.

## INKVERSE pacote 159 — limite de espaço dos downloads (item 38 do PDF)

- Nova opção "Limite de espaço dos downloads" em Mais -> Downloads de anime, sem limite por padrão, com limite configurável em GB (toque pra mudar: 1, 2, 5, 10, 20, 50 ou 100 GB). Ao atingir ou passar do limite, a tela de Downloads avisa com o usado e o limite, enfileirar avisa na hora, e os novos downloads ficam "Aguardando espaço" sem baixar até liberar espaço — nada é apagado sozinho; o caminho é apagar os já assistidos ou por anime, que já existia. Download em andamento pausa no limite e continua de onde parou quando liberar. O "baixar só no Wi-Fi", a janela da madrugada e os demais limites continuam valendo.

## INKVERSE pacote 160 — baixar só carregando (item 39 do PDF)

- Nova opção "Baixar só carregando" em Mais -> Downloads de anime, desligada por padrão. Ligada, a fila só baixa com o aparelho no carregador: fora dele os episódios ficam "Aguardando o carregador" sem perder o lugar nem o parcial, o download em andamento pausa ao desplugar e continua de onde parou ao plugar, e a retomada acontece sozinha mesmo com o app fechado. O "baixar só no Wi-Fi", a janela da madrugada, o limite de espaço e os demais limites continuam valendo.

## INKVERSE pacote 161 — exportar episódio (item 40 do PDF)

- Botão "Exportar episódio" no download concluído, em Mais -> Downloads de anime: abre o seletor de arquivos do Android e copia o episódio pra onde você escolher, com progresso e botão de cancelar, sem apagar o download original. Arquivo direto (mp4, mkv, webm) copia como está; episódio baixado em trechos (HLS) sem proteção e sem áudio separado é juntado num arquivo só (.ts ou .mp4). Episódio protegido pelo servidor ou com áudio separado não vira arquivo único: o app avisa com clareza e ele continua tocando offline dentro do INKVERSE.

## INKVERSE pacote 162 — contador de dados móveis (item 41 do PDF)

- Contador de dados móveis em Mais -> Downloads de anime: mostra quanto o INKVERSE gastou hoje, neste mês e no total em rede medida (dados móveis), com o Wi-Fi separado e botão pra zerar com confirmação. A conta usa os contadores de tráfego do próprio Android pro app, então streaming, downloads de anime e leitura entram juntos; nasce zerado, sem permissão nova, e é uma estimativa — não é a fatura da operadora. Extensões são outros apps e não entram na conta.

## INKVERSE pacote 163 — Início organizado e ajustes dos prints

- Início mais compacto e organizado: saudação menor, sem os botões que repetiam a barra de baixo, ordem limpa (Descobrir conteúdo, Continuar lendo e assistindo, Animes da temporada, Quero assistir depois, Sortear, Novidades e Seu universo), campo de pesquisa do Descobrir conteúdo em uma linha só, capas e cartões menores em todos os layouts e o bloco "Seu próximo universo" compacto, só quando não há nada pra continuar nem novidade.
- "Incluir fontes 18+" saiu da busca global de anime e foi pra Configurações -> Navegar, já ativado; a busca lê essa preferência sem mostrar o interruptor na tela.
- Tocar num anime da temporada (e a lupa de Fontes e o atalho do ícone) abre a busca global de anime em tela própria, igual à de mangá, já com o título buscando — sem empilhar outra lupa embaixo do cabeçalho do Navegar.

## INKVERSE pacote 164 — qualidade automática pela internet (item 46 do PDF)

- Nova opção "Qualidade automática pela internet" em Configurações -> Player, desligada por padrão. Ligada, ao abrir um episódio pela resolução automática (continuar assistindo, histórico) e ao trocar de episódio no player, a qualidade segue a conexão: no Wi-Fi pega a melhor disponível e nos dados móveis (ou rede medida) pega uma econômica, perto de 480p. Qualidade escolhida na mão continua mandando por cima do automático, nada troca no meio do episódio sozinho, e desligada vale a qualidade preferida de sempre.

## INKVERSE pacote 165 — opções de ícone do app (item 50 do PDF)

- Nova opção "Ícone do app" em Configurações -> Aparência, com prévia: a mesma logo INKVERSE com moldura/fundo padrão, roxo, ciano, preto, branco ou gradiente roxo/ciano. O padrão continua sendo o padrão. Tocar troca o ícone da tela inicial (pode levar um instante pra aparecer) e os atalhos ao segurar o ícone continuam os mesmos.

## INKVERSE pacote 166 — tela de boas-vindas (item 51 do PDF)

- Instalação nova abre com uma tela de boas-vindas do INKVERSE: a logo, mangá e anime, fontes e repositórios, layouts e o básico pra começar, com botão de pular, antes das etapas de configuração que já existiam. Quem já usa o app nunca vê essa tela. Dá pra rever quando quiser em Configurações -> Avançado -> Tela de boas-vindas.

## INKVERSE pacote 167 — layout pra tablet (item 52 do PDF)

- Em tela larga (tablet e celular deitado) o app aproveita o espaço: o Início põe as seções lado a lado numa largura útil centralizada, a grade da fonte de anime mostra mais colunas sem esticar a capa, a biblioteca de anime ganha opções de 6 a 8 colunas e os detalhes de anime ficam numa largura útil com a capa maior ao lado das informações. No celular em pé fica tudo como estava.

## INKVERSE pacote 168 — textos e botões maiores no player (item 54 do PDF)

- Nova opção "Tamanho dos textos e botões do player" em Configurações -> Player: Normal (padrão, o tamanho de sempre), Grande ou Muito grande. Botões, textos, barra de tempo, botões customizados, folhas do player e alvos de toque crescem juntos na mesma proporção, sem mudar o vídeo.

## INKVERSE pacote 169 — retrospectiva do ano (item 55 do PDF)

- Novo cartão de retrospectiva do ano nas Estatísticas, logo abaixo do Seu universo: capítulos lidos, episódios assistidos, obras e animes na biblioteca, nível e conquistas, tempo de leitura e tempo assistido, formato mais lido, obra mais lida, anime mais assistido e gêneros mais lidos e assistidos, com botão pra compartilhar como imagem. O tempo assistido é estimativa com teto por episódio, pra duração absurda de backup importado não virar número.

## INKVERSE pacote 170 — histórico único mangá+anime (item 58 do PDF)

- O Histórico ganha a terceira opção "Tudo", ao lado de Mangás e Animes: uma lista só misturando os dois por data, com selo Mangá/Anime, capa, capítulo e página ou episódio e posição. Tocar retoma do ponto certo, a capa abre a obra e a lixeira remove só aquele item. As abas separadas e o limpar de cada lado continuam como eram.

## INKVERSE pacote 171 — busca única mangá+anime (item 59 do PDF)

- A lupa virou busca única: um texto só procura nas fontes instaladas de mangá e de anime ao mesmo tempo, com resultado agrupado por fonte, selo Mangá/Anime, filtro Todos/Mangás/Animes e o filtro dublado/legendado do lado anime. Tocar abre a ficha certa de cada lado. As lupas do Navegar, o atalho do ícone e os animes da temporada abrem esta mesma tela, já no filtro do lado de onde você veio. Com isso acabam os itens viáveis do PDF de sugestões.

## INKVERSE pacote 172 — legendas na internet (item 15 do PDF)

- Nova seção "Legenda da internet" na folha de áudio e legendas do player: busca no OpenSubtitles pelo título do anime e número do episódio, nos idiomas preferidos, lista com idioma, release e downloads, e baixar aplica na hora pelo mesmo caminho da legenda de arquivo. A chave do OpenSubtitles é sua, colada em Configurações -> Player e guardada só neste aparelho, nunca no código; sem chave, a folha explica como pegar a gratuita. Sem entrar na conta são 5 downloads por dia; entrar com a conta gratuita aumenta a cota e a senha não fica guardada.

## INKVERSE 6.0 — versão final

- Fecha a leva completa: anime inteiro no app (fontes de anime
  cadastradas por repositório, biblioteca, histórico, categorias,
  pastas, downloads offline com fila e limites, migração entre
  fontes, busca global e busca única mangá+anime, histórico único,
  monitoramento AniList/MyAnimeList/Kitsu/Shikimori/Bangumi/Simkl,
  calendário, temporada, trailer, ordem pra assistir, personagens,
  sinopse traduzida e retrospectiva do ano), player MPV estilo
  Netflix com pular abertura inteligente, miniatura ao arrastar,
  Anime4K, Chromecast, gestos configuráveis, legenda de arquivo e
  legenda da internet pelo OpenSubtitles com a chave do dono,
  layouts do app inteiro pra escolher (INKVERSE, Netflix,
  Crunchyroll, Kototoro, Prime Video e Disney+), temas, opções de
  ícone, idioma seguindo o sistema, Início organizado com
  Descobrir conteúdo e Continuar lendo e assistindo, biblioteca de
  leitura com abas de formato e classificação, tela de boas-vindas
  pra instalação nova e layout pra tablet. Backup na nuvem,
  Android TV e abrir o mangá do ponto do anime ficam pra depois,
  a pedido do Jefferson.

## INKVERSE pacote 174 — correção do Montar da 6.0

- Corrige os 4 erros de compilação que o Montar da
  release 6.0 mostrou, antigos da leva sem Montar: a
  busca única chamava a lista de fontes de mangá fora
  de corrotina (agora a busca roda inteira no escopo
  da tela), o tempo assistido da retrospectiva voltava
  número decimal do banco e vira inteiro mantendo o
  teto de 6 horas por episódio, e o contador de dados
  móveis comparava os bytes com a constante do Android
  no tipo errado. Nenhuma função muda.

## INKVERSE pacote 175 — layouts com estrutura própria

- Cada layout escolhido agora muda a estrutura do
  Início e da barra de baixo, não só a paleta: nos
  streamings, herói grande com arte, título, sinopse e
  botão de assistir do anime da temporada, carrossel com
  barrinhas ou pontinhos e fileiras no formato de cada
  um; no Kototoro, pesquisar no topo, cartão grande de
  continuar com fundo desfocado, fileira de histórico,
  acesso rápido e mini-cartão flutuante de continuar
  acima da barra. A barra ganha a ordem, os nomes e os
  ícones de cada layout. O INKVERSE padrão fica como
  estava. Herói e fileiras usam dados reais (temporada
  do AniList, continuar unificado); sem dado, a seção
  some. Sem logo nem marca de outro app.

## INKVERSE pacote 176 — extensões todas visíveis

- A lista de extensões de anime mostra todas direto,
  sem o aviso de extensões 18+ ocultas nem o botão
  "Mostrar todas as extensões". A causa era um estado
  próprio da tela nascendo desligado, separado da
  escolha "Incluir fontes 18+" de Configurações →
  Navegar (pacote 163); agora a lista lê e grava a
  mesma escolha, ligada por padrão. Só esconde se
  desligar nas configurações (ou no filtro da tela,
  que grava a mesma escolha). O lado mangá já
  mostrava todas.

## INKVERSE pacote 177 — WebView nas extensões de anime

- Pedido do Jefferson: "Tbm colocar um webview na parte
  das extensoes do anime". Na lista de extensões de
  anime, toda extensão ganha o globo, instalada ou
  não, abrindo a WebView de dentro do app igual ao
  lado mangá. Antes só a não instalada tinha globo, e
  ele abria o navegador de fora; a instalada só tinha
  a engrenagem.
- O endereço vem da fonte carregada (getHomeUrl, com o
  domínio atual dela); sem fonte carregada, vale o
  endereço do catálogo. Endereço sem http/https ou sem
  host não abre nada: aviso em português.
- A fonte de anime aberta ganha o globo na barra de
  cima, igual à fonte de mangá aberta, e o "Abrir
  site da fonte" da engrenagem também abre a WebView
  interna no domínio atual, em vez do navegador.

## INKVERSE pacote 178 — novidades automáticas na release

- Pedido do Jefferson: cada atualização já sai dizendo o
  que tem de novo e o que melhorou, sem ele colar texto
  ao montar o APK. Entram dois arquivos na raiz:
  NOVIDADES.md, onde cada pacote anota o que muda pra
  quem instala em português e inglês (semeado com os
  pacotes 175 a 177, que entraram depois da 6.0), e
  gerar-novidades.py, que monta o texto final: texto
  colado no campo do Montar manda; campo vazio usa o
  NOVIDADES.md; sem pendência, usa os títulos das
  seções do CHANGELOG depois da última versão fechada.
- O Montar passa a usar o gerador e limpa a lista de
  pendências depois de publicar: isso é edição manual
  dele no workflow (arquivo completo entregue junto),
  porque pacote não altera .github/workflows/.

## INKVERSE pacote 179 — versão automática no Montar

- Pedido do Jefferson: a versão também automática ao
  montar o APK, junto das novidades automáticas do
  pacote 178. Campo "versao" vazio = próximo número
  sozinho, pelo script novo escolher-versao.py na raiz:
  se a versão do código ainda não virou release, ela
  mesma sai (nada pula número, nem se uma montagem
  falhar no meio); se já virou, sobe o segundo número
  da maior release existente (depois da 6.0 sai 6.1).
  O versionCode acompanha como já fazia. Campo
  preenchido continua mandando, pra fechar versão
  grande quando ele quiser (ex.: 7.0), com as recusas
  de sempre pra número menor ou release repetida. O
  texto automático de novidades usa a versão gerada
  no título.
- O Montar usar o escolher-versao.py é edição manual
  dele no workflow (arquivo completo final entregue
  junto, novidades + versão automáticas num colar só,
  substituindo o do pacote 178), porque pacote não
  altera .github/workflows/.

## INKVERSE pacote 180 — versão em três números com virada

- Pedido do Jefferson: o esquema da versão automática
  passa a ser três números com virada — sobe o último
  até 9, depois zera e sobe o do meio (exemplo dele:
  0.6.9 vira 0.7.0); do meio e último em 9, sobe o
  primeiro e zera os outros (0.9.9 vira 1.0.0). A
  sequência continua de onde está, no mesmo desenho:
  o código em 6.1 vira 6.1.0, depois 6.1.1 até 6.1.9,
  vira 6.2.0, e 6.9.9 vira 7.0.0. Não volta pra
  0.6.x, que seria menor que a release 6.0 já
  publicada e confundiria a atualização do app.
- O escolher-versao.py do pacote 179 passa a
  incrementar com virada e ler versão antiga de dois
  números como x.y.0 (release v6.1 conta como 6.1.0,
  sem repetir). O versionName do código vira 6.1.0;
  o versionCode não muda neste pacote. Campo "versao"
  preenchido no Montar continua mandando.
- O workflow aceitar três números no campo e na
  comparação é edição manual dele (arquivo completo
  atualizado entregue junto, substituindo o anterior),
  porque pacote não altera .github/workflows/.

## INKVERSE pacote 181 — correção do teste da biblioteca

- O Build & Test falhava num teste antigo da
  arquitetura: `ReadLibraryTest` "clamps counters
  and identifies continuation" caía com
  `IllegalArgumentException`. O teste monta uma
  obra com contadores fora da faixa (5 capítulos,
  9 lidos, -1 não lidos) pra conferir a limitação
  dos contadores, mas o `init` de
  `ReadLibraryEntry` exigia lidos/não lidos
  não negativos e derrubava a construção antes
  da limitação.
- Correção no código, mantendo o comportamento:
  o `init` só exige `totalChapters >= 0`; lidos e
  não lidos fora da faixa continuam limitados por
  `safeReadChapters`/`safeUnreadChapters`, sem
  quebrar com dado persistido fora da faixa. O
  teste também passa a conferir o lido limitado.

## INKVERSE pacote 182 — correção do crash das boas-vindas

- Crash ao abrir a tela de boas-vindas na 6.1.1
  (`IllegalStateException`: componente rolável
  vertical medido com altura infinita). O
  `InfoScreen` que envolve o fluxo já rola a tela
  e a etapa de boas-vindas do pacote 166 tinha o
  próprio `verticalScroll` dentro do
  `AnimatedContent` — rolagem dentro de rolagem.
- Correção sem mudar o visual: o `WelcomeStep`
  perde a rolagem própria e quem rola é a tela de
  fora, igual às outras etapas do fluxo.

## INKVERSE pacote 183 — layout principal igual aos prints

- O Jefferson mandou os prints do que vai ser o layout
  principal do aplicativo e confirmou: app igual aos
  prints, tela por tela, sem desenho diferente. Onde
  havia duas variantes da mesma tela, vale a mais
  completa/colorida em gradiente roxo/ciano. Os outros
  layouts escolhíveis do pacote 175 continuam existindo
  e não mudam: tudo aqui só vale no layout INKVERSE.
- Início: topo com avatar (foto do perfil ou logo),
  sino de atualizações e lupa da busca única; campo
  "Pesquisar mangás e quadrinhos" com borda em
  gradiente e lupa dentro, buscando pelo teclado;
  chips Todos/Mangás/Quadrinhos/Animes/Favoritos/
  Novidades filtrando as seções; "Continuar lendo e
  assistindo" com "Ver tudo >", percentual e barra em
  gradiente; capas da temporada numeradas e Atualizar
  em pílula. Cartão Sortear já estava igual ao print.
- Biblioteca: cartões de resumo com borda em gradiente
  e ícone; formatos Todos/Mangás/Manhwas/Manhuas/HQs
  em pílula com contador, selecionado em gradiente;
  progresso sob o título em gradiente e play escuro no
  canto da capa. Divisão Mangás|Animes, título com
  contagem, categorias com contadores e selo de não
  lidos já estavam iguais aos prints.
- Histórico de animes em linha do tempo por dia
  ("Hoje · 28 de dezembro"), miniatura em paisagem,
  "Continuar de mm:ss • HH:mm", progresso e play em
  gradiente, busca e lixeira (limpar tudo, com
  confirmação) no topo; chips Histórico/Atualizações/
  Calendário de lançamentos com ícone e selecionado em
  gradiente. Consulta nova `deleteAllAnimeHistory` no
  `anime.sq`, sem migração.
- Navegar (extensões com nome, repositório, idioma,
  versão, selo 18+/Misto e engrenagem), tela Mais
  (logo grande, interruptores e itens na ordem do
  print; logo de 128dp pra 160dp) e barra de baixo
  flutuante com selecionado em gradiente já estavam
  iguais aos prints e não foram refeitos.
- Ícone novo `notifications.svg` (Material Symbols,
  Apache 2.0) pro sino; texto novo `ink_quadrinhos`
  em inglês, português e pt-BR. Contagens, tempos e
  capas continuam vindo dos dados reais; nenhum número
  inventado.

## INKVERSE pacote 184 — Histórico de Mangás igual ao de Animes

- O Jefferson mandou de novo o print do Histórico de
  Animes em linha do tempo e disse: "Na parte de manga
  pode ser igual". Só muda o layout principal INKVERSE;
  os outros layouts escolhíveis continuam como estavam.
- Histórico de Mangás igual ao de Animes do print:
  chips Histórico/Atualizações/Calendário de
  lançamentos com ícone e selecionado em gradiente
  (Atualizações é a tela de atualizações de mangá que
  já existe e Calendário abre os próximos lançamentos
  que já existem; nenhum chip morto), título com ícone,
  busca e lixeira de limpar tudo no topo com a
  confirmação e a limpeza que já existiam, linha do
  tempo por dia ("Hoje · 28 de dezembro"), cartões com
  miniatura em paisagem, título, capítulo e página ou
  concluído, hora, barra de progresso em gradiente
  roxo/ciano, botão de continuar em gradiente,
  coração de favoritar quando a obra não está na
  biblioteca e lixeira por item (diálogo que já
  existia). Tocar no cartão continua a leitura e tocar
  na miniatura abre a obra.
- O total de páginas do capítulo não fica salvo, então
  não há fração real de progresso pra mostrar:
  capítulo concluído enche a barra em gradiente e
  capítulo em andamento mostra o gradiente suave, sem
  inventar percentual. Dados reais, nada inventado.
- A aba Tudo segue misturando mangá e anime, agora na
  mesma linha do tempo por dia e nos mesmos cartões em
  paisagem com progresso e continuar em gradiente e
  hora no item; selo Mangá/Anime, tocar pra retomar,
  capa pra abrir a obra e lixeira por item mantidos.
  Item sem data conhecida cai num grupo próprio.
- Textos reaproveitados dos recursos de idioma que já
  existiam (histórico, atualizações, calendário,
  capítulo, página, concluído, em andamento, hoje,
  buscar, continuar lendo, sem data conhecida); nenhum
  texto novo. Sem migração e sem consulta nova.

## INKVERSE pacote 185 — v53 visual neon nas cinco telas

- O Jefferson mandou o conceito visual v53 (cinco
  prints + documento mestre, v52 de referência) e
  disse que pode mudar algumas coisas, tem que ficar
  top. Evolução visual sobre os pacotes 183/184, só no
  layout principal INKVERSE; os outros layouts do
  pacote 175 continuam. Nada de função apagada,
  biblioteca, histórico, progresso e banco intactos,
  sem migração. Arte de personagem dos prints não
  entra como imagem fixa: herói usa capa real.
- Identidade: fundo preto azulado com brilho roxo no
  topo do Início, borda neon nas capas, capas de
  fileira e da grade maiores.
- Início: cabeçalho INKVERSE com o lema "LER •
  ASSISTIR • DESCOBRIR"; banner "Em alta" com capa,
  título e capítulo reais do mangá que ele está
  lendo, trocando sozinho pro mais recente quando ele
  lê outro (sem reiniciar o app), botão Continuar
  lendo abrindo o capítulo de onde parou e pontinhos
  trocando entre os recentes; sem leitura em
  andamento, cai pras novidades reais da biblioteca; atalhos Mangás/Animes/Favoritos/
  Histórico/Calendário abrindo telas que já existem;
  "Para você" com marcador na capa e Ver mais;
  "Animes Recomendados" (a mesma lista da temporada
  do AniList) com gêneros, marcador e play em
  gradiente; cartão "Descubra ainda mais!" com
  Explorar abrindo o Navegar.
- Biblioteca: cartões de resumo com ícone em círculo
  em gradiente; grade confortável em cartão neon com
  marcador, play em gradiente e gêneros reais da
  obra sob o título.
- Histórico: grupos relativos Hoje/Ontem/N dias
  atrás/Mais antigo com contagem real, subtítulo
  "Continue de onde parou" e Limpar em pílula no
  mangá; status colorido (concluído verde com 100%
  na capa, em andamento ciano com página, acessado
  agora roxo) sem inventar percentual de mangá;
  anime com percentual real posição/duração (teto
  100%) na capa; aba Tudo com a mesma contagem.
- Navegar: cabeçalho INKVERSE com "Navegar •
  Descobrir • Ler", divisão Mangás|Animes|Tudo com
  ícone, Fontes/Extensões/Migrar em pílula com ícone
  e selecionada em gradiente; fontes de mangá em
  cartões neon com ícone redondo, Recentes em pílula,
  pin em círculo e cartão "Fontes Disponíveis" com a
  contagem real das instaladas.
- Mais: logo ao lado do nome com "Sua jornada, do
  seu jeito!" e itens em cartões neon com ícone em
  círculo e seta (interruptores mantidos). Barra de
  baixo já tinha borda e selecionado em gradiente.
- Textos novos como recurso de idioma em inglês,
  português e pt-BR. Dados reais, nada inventado.

## INKVERSE pacote 186 — cabeçalho sem lema

- O Jefferson disse que não quer o lema
  "LER • ASSISTIR • DESCOBRIR" do pacote 185.
  Removido do cabeçalho do Início e as variantes do
  mesmo estilo nas outras telas: "Navegar • Descobrir
  • Ler" no Navegar e "Sua jornada, do seu jeito!"
  na tela Mais. Fica só o nome INKVERSE no cabeçalho,
  resto do visual neon intacto, só no layout
  principal; os outros layouts continuam como estavam.
- Strings dos três lemas removidas dos recursos de
  idioma (inglês, português e pt-BR), sem referência
  quebrada. Sem migração.

## INKVERSE pacote 187 — v54 recomendações inteligentes

- "Para você" do Início ranqueado de verdade no layout
  principal, usando o motor de recomendações que já
  existia no código (v47-v52): perfil aprendido dos
  gêneros do histórico real de leitura e de anime
  assistido, com peso por gênero, decaimento de 30 dias
  e formato preferido. Coleta automática ligada: cada
  leitura/assistido recente vira interação persistida
  limitada (500), sem duplicar a mesma leitura.
- Novidades ranqueadas primeiro, com os gêneros que
  combinaram no cartão e o subtítulo com os gêneros do
  perfil; o que já está no Continuar não repete. Sem
  perfil (primeiro uso) ou em modo anônimo, nada é
  coletado e a seção volta à ordem normal.
- Consulta nova limitada no anime.sq (200 históricos
  recentes), sem migração e sem varrer a biblioteca
  inteira; cálculo fora da thread da tela. Texto novo
  como recurso de idioma nos três idiomas.

## INKVERSE pacote 188 — v55 biblioteca e organização

- Biblioteca de Mangás (layout principal): os cartões
  de resumo viraram filtro de verdade — Obras limpa,
  Em andamento, Concluídas e o novo Não iniciadas
  filtram a grade combinando com o formato escolhido;
  tocar de novo no cartão ativo desfaz. Contagens de
  formato memorizadas (antes cada recomposição
  refiltrava a categoria cinco vezes) e filtro de
  formato+status numa passada só.
- Biblioteca de Animes (layout principal): ganhou os
  cartões de resumo neon que só o mangá tinha —
  Animes, Continuar, Em andamento, Concluídos, Não
  visto e Episódios assistidos/total — tocáveis como
  filtro, contados numa passada memorizada e sem
  vazar anime de categoria protegida fechada.
  Categorias e pastas em pílula com gradiente igual
  ao mangá; capa da grade com borda neon e play em
  gradiente. Agrupamento e lista de fontes da folha
  memorizados (antes reagrupava a biblioteca inteira
  a cada recomposição).
- Sem migração, sem apagar função, biblioteca,
  histórico ou progresso; outros layouts intactos.

## INKVERSE pacote 189 — v56 histórico e estatísticas

- "Próximo" do Jefferson: a v56 do documento mestre
  dele (evolução do histórico e estatísticas). Só
  layout principal; sem migração, sem apagar função,
  biblioteca, histórico ou progresso.
- Tempo assistido das Estatísticas de anime com o
  mesmo teto de 6h por episódio da retrospectiva
  (pacote 169): a consulta getAnimeStats somava a
  duração salva sem limite e mostrava número
  impossível vindo do backup importado (6076 dias).
  Agora cada episódio conta no máximo 6h, quantos
  foram limitados vem contado e a tela avisa em
  português e inglês; nenhum dado é apagado ou
  mudado.
- Estatísticas e Retrospectiva no padrão neon do
  layout principal: cada número vira cartão com borda
  em gradiente roxo/ciano e ícone em círculo em
  gradiente; nos outros layouts fica como estava.
  Tocar na obra mais lida ou no anime mais assistido
  da retrospectiva abre a busca única pelo título, no
  lado certo (mangá ou anime).
- Histórico de Animes e aba Tudo: a posição exibida
  em "Continuar de" nunca passa da duração do
  episódio, igual ao percentual e à barra que já
  tinham teto; posição salva e retomada não mudam.
- Texto novo ink_stats_duracoes_limitadas nos três
  idiomas. Dados reais, nada inventado.

## INKVERSE pacote 190 — migrar anime e filtro de idiomas

- Prints do Jefferson (referência AniZen, Apache 2.0,
  comportamento adaptado sem copiar arte nem marca):
  no Migrar de anime, fonte não instalada aparecia só
  com o número; e o filtro de idiomas das extensões
  era pra mudar que nem o AniZen.
- Nome da fonte não instalada resolvido pelo catálogo
  das lojas cadastradas: o índice (index.min.json e
  index.pb) agora guarda id/nome/idioma de cada fonte
  da extensão, e sem id no índice vale o id gerado do
  nome/idioma (mesma conta da API). Sem catálogo,
  rótulo legível "Fonte não instalada" com idioma e
  contagem, nunca o número cru. Ícone do catálogo na
  linha. Os animes da fonte continuam todos lá.
- Migração em lote igual ao fluxo de referência:
  selecionar vários animes da fonte (caixa de seleção,
  selecionar todos, limpar), selecionar a fonte de
  destino instalada (busca, fonte selecionada e
  fontes disponíveis em português/inglês) e migrar
  todos de uma vez, com progresso e cancelar. Cada
  anime é buscado pelo título e só migra com título
  igual ou resultado único; o resto fica onde está e
  entra na lista de pulados. Assistidos, posição e
  categorias mantidos pelo mesmo migrarAnime de um em
  um. Capas da lista vêm do banco (customizada ou da
  fonte); sem capa salva, inicial do título. Consulta
  da lista limitada a 2000.
- Filtro de idiomas das extensões de anime igual ao
  AniZen: um interruptor por idioma que existe nas
  lojas dele, com contagem, busca e ligar/desligar em
  massa, escolha salva no aparelho. Padrão de quem
  nunca mexeu: Múltiplos, English, Português e
  Português (Brasil) ligados, como a escolha dele;
  nada é resetado. Instaladas continuam aparecendo.
  Idioma fora da lista curta mostra o nome de verdade.
- Textos dessa área como recurso de idioma: menu
  "Lojas de extensões", selo "Sem repositório" na
  instalada fora das lojas (o "Orphaned" da
  referência), título e explicação do Migrar.
- Sem migração de banco, sem apagar dado, função,
  biblioteca, histórico ou progresso.

## INKVERSE pacote 191 — atualizar animes sem limite e puxar pra atualizar

- Print do Jefferson (Biblioteca de Animes com 94197
  animes, diálogo com "Limite desta vez" 50/100/200/
  500): "é pra não ter limite de quantos animes eles
  atualizar normal que nem no manga e AniZen e quando
  puxa a aba pra baixo ele tbm atualizar".
- Atualização manual de animes sem teto de itens: o
  diálogo mantém o escopo (Que estou assistindo /
  Biblioteca toda) e avisa quantos serão verificados,
  sem limite, podendo demorar; progresso
  verificados/total e cancelar no banner, fonte não
  instalada pulada com aviso e no máximo 3 fontes ao
  mesmo tempo, um anime por vez em cada fonte.
- A atualização automática agendada continua como
  estava (desligada por padrão, com o limite dela):
  o sem limite é só da manual.
- Puxar pra baixo na Biblioteca de Animes atualiza a
  biblioteca toda (PullRefresh do presentation-core,
  o mesmo do mangá, que já tinha o gesto). Indicador
  gira enquanto atualiza e o gesto fica desligado
  durante a rodada.
- String ink_limite_desta_vez removida dos três
  idiomas; textos novos ink_verificar_todos_assistindo
  e ink_verificar_biblioteca_toda nos três idiomas.
  Sem migração, sem apagar dado, função, biblioteca,
  histórico ou progresso.

## INKVERSE pacote 192 — ocultar na biblioteca também no anime

- Jefferson ativou "Ocultar títulos que já estão na
  biblioteca" e não funcionava no anime: a opção
  (browse_hide_in_library_items, Configurações →
  Navegar) só era lida pelo BrowseSourceViewModel do
  mangá.
- Helper ocultarNaBibliotecaAnime() em
  AnimeSeloBiblioteca.kt lê a mesma preferência ao vivo
  (changes()), sem opção duplicada: ligar/desligar nas
  configurações reflete na tela aberta.
- Vale na fonte de anime aberta (grade e lista), na
  busca global de anime, no Feed de buscas salvas e na
  busca única (nos dois lados do grupo). A consulta é a
  mesma do selo "na biblioteca": índice fonte+url, só
  as urls da tela, fora da thread principal — não pesa
  com a biblioteca de 94 mil itens.
- Página toda oculta na fonte mostra aviso com botão
  Carregar mais quando há próxima página; grupo todo
  oculto nas buscas e no Feed mostra o mesmo aviso em
  vez de "nenhum resultado".
- Textos novos ink_todos_ocultos_na_biblioteca e
  ink_carregar_mais nos três idiomas. Sem migração,
  sem apagar dado, função, biblioteca, histórico ou
  progresso.

## INKVERSE pacote 193 — paridade mangá x anime (leva 1)

- Jefferson (2026-12-30 23:25): "Tudo que pega na
  parte de manga faça tbm pegar no anime tudo mesmo".
  Auditoria completa dos dois lados feita e fila das
  próximas levas registrada no roteiro do projeto
  (pacotes 194 a 208). Esta leva fecha as correções
  pequenas de maior impacto, reusando a mesma
  configuração do mangá, sem interruptor duplicado.
- Restaurar backup antigo não regride mais o anime:
  restoreAnimeEpisodeProgress mantém assistido
  (max) e só aceita posição/duração de backup tão
  novo quanto o aparelho; upsertAnimeHistory ignora
  registro mais antigo que o atual. O player grava
  sempre com a hora atual, então assistir não muda.
  (Reassistir já não desmarcava: o SQL do progresso
  já tinha o CASE que preserva seen.)
- Atualizações de anime só de anime da biblioteca e
  episódio ainda não assistido (getAnimeEpisodeUpdates
  ganha favorite = 1 AND seen = 0), igual ao mangá.
- Interruptor global "Somente disponíveis offline"
  (BasePreferences.downloadedOnly, em Mais) filtrando
  a Biblioteca de Animes ao vivo, somado ao filtro
  "Só baixados" da folha, sem apagar a escolha dele.
- Aviso de conteúdo MIXED (1) não é mais 18+ no
  loader de extensões de anime: adulta é só NSFW (2),
  igual ao catálogo das lojas e ao mangá. Fonte mista
  para de sumir da busca com o 18+ desligado.
- Feed de buscas salvas respeita "Incluir fontes
  18+" ligado: busca de fonte 18+ roda sem pedir
  liberação a cada abertura; desligado, o aviso fica.
- Fila de downloads de anime com Pausar todos,
  Retomar todos e Cancelar todos (com confirmação;
  episódio já baixado não é apagado), igual à fila
  do mangá. Textos novos ink_pausar_todos,
  ink_retomar_todos, ink_cancelar_todos e
  ink_cancelar_todos_confirmar nos três idiomas.
- Sem migração, sem apagar dado, função, biblioteca,
  histórico ou progresso.

## INKVERSE pacote 194 — paridade mangá x anime (leva 2)

- Seleção em lote na Biblioteca de Animes, igual à de
  mangás: segurar entra na seleção, tocar alterna,
  segurar de novo marca o intervalo na ordem visível,
  selecionar todos e inverter valem pro filtro atual.
  Capa/linha selecionada ganha borda/fundo e selo de
  marcado. O diálogo antigo de um anime só (Categorias
  ou Pastas) saiu; as duas ações vivem na barra da
  seleção, somando sem tirar o que cada um já tem.
- Ações em lote: categorias, pastas, marcar
  assistidos/não assistidos (consultas novas
  markAnimeEpisodesSeen/UnseenForAnimes, tracker
  vinculado acompanha até 200 de uma vez), apagar
  downloads (confirmação; reusa apagarDownloads),
  migrar (reusa a migração em lote do pacote 190,
  origem mista) e remover da biblioteca
  (confirmação; removeAnimesFromLibrary só desliga o
  favorito, histórico e downloads ficam).
- Tudo em lotes de 400 ids fora da thread da tela,
  pra biblioteca de ~94 mil não travar. Textos novos
  ink_selecionados_contagem, ink_remover_da_biblioteca,
  ink_remover_da_biblioteca_confirmar,
  ink_apagar_downloads_selecionados e
  ink_apagar_downloads_confirmar nos três idiomas.
- Sem migração, sem apagar dado, função, biblioteca,
  histórico ou progresso.

## INKVERSE pacote 195 — paridade mangá x anime (leva 3)

- Seleção em lote de episódios nos detalhes do
  anime, igual aos capítulos do mangá: segurar entra
  na seleção, tocar alterna, segurar de novo marca o
  intervalo na ordem visível, selecionar todos e
  inverter valem pro filtro atual. Episódio
  selecionado ganha fundo/borda e selo de marcado
  nos dois modos de lista.
- Ações em lote: marcar assistidos/não assistidos
  (consultas novas markAnimeEpisodesSeen/Unseen por
  ids de episódio, tracker vinculado acompanha uma
  vez), marcar anteriores como assistidos (com um
  episódio selecionado, igual ao mangá), baixar os
  selecionados e apagar downloads com confirmação e
  contagem (reusa apagarDownloads).
- Baixar próximos deixa de ser "5" fixo: diálogo com
  1/5/10/25 e todos os não assistidos, contagem real
  de cada opção, já baixado ou na fila não entra de
  novo. A fila existente respeita Wi-Fi, janela da
  madrugada, limite de espaço e só carregando (quem
  não pode baixar agora entra aguardando); download
  em modo anônimo continua ação manual, igual ao
  baixar um episódio.
- Textos novos nos três idiomas, incluindo
  ink_limpar_selecao e ink_selecionar_todos, que a
  barra do pacote 194 já usava.
- Sem migração, sem apagar dado, função, biblioteca,
  histórico ou progresso.

## INKVERSE pacote 196 — paridade mangá x anime (leva 4)

- Atualizações de anime completas, igual às do mangá:
  filtros baixados/iniciados/não iniciados e por
  categoria (escolha guardada; categoria protegida
  fora do filtro), agrupadas por dia (Hoje/Ontem/data)
  com contagem, puxar pra baixo atualiza a biblioteca
  toda e aviso quando a lista corta nas 500 mais
  recentes (total real em getAnimeEpisodeUpdatesCount;
  comecado vem de EXISTS na consulta, sem migração).
- Tocar na linha ou no play assiste direto pelo mesmo
  caminho do retomar; capa abre a tela do anime; botão
  de baixar resolve o servidor e enfileira na fila
  existente, sem abrir o anime. Selo de baixado na
  linha.
- Selo de novidades no chip Atualizações (contagem
  guardada no aparelho, zera ao abrir a tela, igual ao
  newUpdatesCount do mangá).
- Notificação de episódio novo com ações (ver
  atualizações abrindo Histórico/Animes/Atualizações,
  marcar como assistidos e baixar, por ids no
  NotificationReceiver), valendo pra rodada manual e
  pra automática sem avisar duas vezes. Modo anônimo
  não soma selo nem avisa; categoria protegida não
  entra na contagem nem nos títulos; "ocultar conteúdo
  das notificações" do mangá também vale aqui.
- Textos novos nos três idiomas. Sem migração, sem
  apagar dado, função, biblioteca, histórico ou
  progresso.

## INKVERSE pacote 197 — paridade mangá x anime (leva 5)

- Backup de anime completo, igual ao do mangá: vínculos
  de tracker (serviço + fonte/url + id remoto + título,
  sem token), preferências próprias do anime, do player
  e dos downloads (arquivos inkverse_anime,
  inkverse_player, inkverse_anime_downloads,
  inkverse_busca_anime e inkverse_monitoramento; cache
  fora) e fila de downloads pendente só com a identidade
  do episódio (link e headers fora do backup; restaurar
  resolve o servidor de novo na fonte e não duplica o
  que já está baixado ou na fila). Campos novos 113-116
  no Backup; backup antigo restaura sem eles e versão
  antiga ignora.
- Segredo só com configurações privadas: chave/token/
  senha/cookie/usuário de serviço vão pra lista privada
  (campo 115), escrita só com a opção ligada, igual ao
  mangá. Restaurar vínculo não sobrescreve o do
  aparelho; preferência só volta pra arquivo conhecido.
- Opções granulares na criação e na restauração, iguais
  às do mangá: histórico, monitoramento, fila de
  downloads e configurações do anime com interruptor
  próprio (nascem ligados, dependem do interruptor de
  animes). Textos novos nos três idiomas. Sem migração,
  sem apagar dado, função, biblioteca, histórico ou
  progresso; restaurar não regride assistido/posição
  (pacote 193 mantido).

## INKVERSE pacote 198 — paridade mangá x anime (leva 6)

- Baixar episódio novo automaticamente, igual ao
  downloadNewChapters do mangá: opção em Mais ->
  Downloads de anime, nasce desligada; categorias
  incluir/excluir (excluída manda, sem incluir vale
  todas, sem categoria é a Padrão 0), só não
  assistidos (ligado por padrão, pelo episódio e pelo
  número já assistido) e teto por rodada
  (5/10/20/50, padrão 10). Gancho no fim da rodada do
  AnimeAtualizador (manual e agendada), só episódios
  visíveis da rodada: categoria protegida não entra
  na fila e modo anônimo não baixa sozinho. Respeita
  Wi-Fi, madrugada (podeBaixarAutomaticoAgora agora
  confere a janela), limite de espaço e só
  carregando; quem já está baixado/na fila/pausado/
  com erro não duplica nem reativa. Arquivo novo
  BaixarNovosAutomaticoAnime.kt; preferências no
  inkverse_anime_downloads (backup do 197).
- Apagar depois de assistir mantendo os últimos N,
  igual ao removeAfterReadSlots do mangá: a opção que
  já existia ganha manter 0/1/2/3/5 (padrão 0, como
  antes) e proteger categorias/pastas. Só apaga com
  a opção ligada, fora do anônimo, episódio anterior
  não assistido nunca é apagado e anime protegido
  nunca é apagado sozinho. Player grava o progresso
  e depois chama apagarDepoisAssistirMantendo.
- Correção: atualizarUm do pacote 196 devolvia
  ids.size onde o retorno é List<Long>; agora devolve
  ids. Textos novos nos três idiomas. Sem migração,
  sem apagar dado, função, biblioteca, histórico ou
  progresso.

## INKVERSE pacote 199 — paridade mangá x anime (leva 7)

- Extensões de anime igual às do mangá: seção
  Atualizações pendentes no topo com botão Atualizar
  tudo (uma por vez pelo instalador do Android, só
  mesma assinatura; versão maior só em outra loja
  continua na Instalada com o aviso de conflito),
  selo com a contagem de pendentes na aba Extensões
  guardado no aparelho, puxar pra baixo atualiza o
  catálogo sem apagar a lista e busca rica (nome,
  pacote, loja, idioma, fonte, site e id, várias
  consultas separadas por vírgula).
- Segurar uma extensão igual ao mangá: instalada
  desinstala com confirmação (biblioteca, histórico
  e downloads ficam), disponível instala e conflito
  de assinatura avisa.
- Lojas de anime nas Configurações -> Navegar, com
  contagem igual à das lojas de mangá, reusando a
  lista da aba Extensões; excluir loja agora pede
  confirmação e a contagem de extensões da loja
  virou texto de idioma. Textos novos nos três
  idiomas. Sem migração, sem apagar dado, função,
  biblioteca, histórico ou progresso.

## INKVERSE pacote 200 — paridade mangá x anime (leva 8)

- Detalhes da extensão de anime igual aos do mangá:
  tocar na extensão instalada abre a tela com ícone,
  nome e pacote (tocar no cabeçalho copia o debug),
  versão instalada e do catálogo, idioma, loja, selo
  18+, fontes da extensão com ativar/desativar e
  engrenagem pras configurações de cada uma, ativar e
  desativar todas no menu, limpar cookies, abrir o
  site na WebView interna, informações do app e
  desinstalar com confirmação (biblioteca, histórico
  e downloads ficam).
- Anônimo por extensão de anime reusando a mesma
  preferência do mangá (incognitoExtensions, chave =
  pacote): ligado, assistir não grava histórico,
  assistido nem posição dos animes dessa extensão e a
  última fonte não é registrada.
- Itens do INKVERSE (qualidade desta fonte, site,
  cookies e desinstalar) também embaixo das
  configurações próprias da fonte configurável, sem
  duplicar os itens.
- WebView da fonte de anime com os cabeçalhos e o
  User-Agent dela, igual à de mangá: a rota ganhou
  campo próprio pro id de anime, então não confunde
  com mangá de mesmo id, e a tela continua só
  enviando cabeçalho pro host da página aberta.
  Textos novos nos três idiomas. Sem migração, sem
  apagar dado, função, biblioteca, histórico ou
  progresso.

## INKVERSE pacote 201 — paridade mangá x anime (leva 9)

- Busca global de anime e busca única com os controles
  da busca global de mangá: Fixadas/Todas (escolha
  guardada, nasce em Todas, fixadas primeiro no
  resultado) e Com resultado escondendo grupo pronto
  sem item, na mesma preferência do mangá
  (globalSearchFilterState), sem interruptor duplicado.
  Na busca única, Fixadas vale pros dois lados.
- Abrir fonte da busca global e da busca única leva o
  termo buscado: a rota da fonte de anime ganhou
  buscaInicial, igual ao listingQuery do mangá, e a
  fonte abre já buscando.
- Gênero tocado nos detalhes do anime busca na fonte,
  igual ao mangá: se a fonte tem filtro com esse
  gênero (grupo TriState/CheckBox ou Select), ele
  entra ligado e a busca vai sem texto; sem filtro,
  busca o nome do gênero. Antes o toque só copiava.
- Ocultar na biblioteca (192), incluir fontes 18+ e
  filtro dublado/legendado continuam valendo nas duas
  buscas. Textos reusados dos recursos de idioma do
  mangá (Fixadas/Todas/Com resultado). Sem migração,
  sem apagar dado, função, biblioteca, histórico ou
  progresso.

## INKVERSE pacote 202 — paridade mangá x anime (leva 10)

- Biblioteca de Animes fina igual à Biblioteca de
  mangás: filtros tri-estado (desligado, só esses,
  esconder esses) em não vistos, iniciados, continuar,
  concluídos, em andamento e só baixados, com a
  escolha antiga liga/desliga virando "só esses".
- Ordenação por categoria (cada categoria guarda a
  sua ordem) e categoria padrão: anime novo que entra
  na biblioteca vai pra ela sozinho, sem categoria
  escolhida na seleção em lote; categoria excluída
  não recebe nada.
- Busca da biblioteca por título, autor, artista e
  gêneros, sem acento e por palavras, com índice
  montado fora da thread da tela; filtrar, buscar e
  ordenar também fora da thread da tela, com a lista
  anterior visível enquanto calcula.
- Selos configuráveis de baixados e de idioma da
  fonte, colunas separadas pra retrato e paisagem
  (a escolha antiga vale pros dois), rolagem rápida
  na grade e na lista e botão continuar na capa e na
  lista, abrindo o episódio em andamento ou o próximo
  não assistido na posição salva pelo caminho do
  Histórico. Textos novos nos três idiomas. Sem
  migração, sem apagar dado, função, biblioteca,
  histórico ou progresso.

## INKVERSE pacote 203 — paridade mangá x anime (leva 11)

- Detalhes do anime: filtros e ordenação de episódios
  salvos por anime e como padrão (usar como padrão /
  voltar ao padrão na folha), swipe no episódio com as
  mesmas ações configuradas pros capítulos (marcar
  assistido e baixar; favoritar episódio não existe),
  confirmar remover da biblioteca oferecendo apagar os
  downloads, aviso de duplicado com ação de migrar pra
  fonte aberta, zoom de pinça na capa ampliada e
  intervalo de atualização por obra (menu, só na
  biblioteca) valendo na rodada automática — a manual
  continua sem limite e verifica tudo.
- Histórico de anime completo em todos os layouts
  (busca, limpar e agrupamento por dia), coração de
  favoritar pelo histórico, confirmar remoção de um
  item, retomar pelo download quando o episódio já
  está no aparelho e botão Próximo episódio quando o
  episódio do histórico já terminou.
- Navegar → Animes → Fontes igual ao print dele:
  campo Pesquisar... com botão 18+ ao lado logo abaixo
  das abas Fontes/Extensões/Migrar, fonte em cartão
  arredondado com Recentes, engrenagem e pin, seções
  Última utilizada/Fixado/idiomas; chips da busca
  global com ícone (Fixado/Todas/Há resultados).
  Arquivo novo AnimeDetalhesFinos.kt; 7 textos novos
  nos três idiomas; NOVIDADES pt/en anotado.

## INKVERSE pacote 204 — paridade mangá x anime (leva 12)

- Fila de downloads de anime fina, igual à do mangá:
  reordenar e priorizar pelo menu da linha (mover o
  episódio ou todos os do anime pro topo ou pro fim,
  ordem salva na fila em ordemFila; fila antiga lê a
  ordem como a data de criação), downloads simultâneos
  como opção (1 a 4, nasce em 1; limite de velocidade
  dividido entre quem está baixando) e baixar adiantado
  com número à escolha (0, 1, 2, 3, 5 ou 10; quem tinha
  os próximos 3 ligados continua com 3, nada nasce
  ligado).
- Notificação da fila com ações, igual à do mangá:
  Pausar todos na de progresso e notificação de
  pausado com Retomar todos e Cancelar todos. Título
  do anime só aparece com o ocultar conteúdo das
  notificações desligado, fora do modo anônimo e com o
  anime fora de categoria protegida; sem a conferência
  de protegidos pronta e com categoria bloqueada, o
  título fica oculto. Wi-Fi, madrugada, limite de
  espaço, só carregando e anônimo continuam valendo
  pro lote inteiro. 11 textos novos nos três idiomas;
  NOVIDADES pt/en anotado. Sem migração, sem apagar
  dado, função, biblioteca, histórico ou progresso.

## INKVERSE pacote 205 — paridade mangá x anime (leva 13)

- Abrir o anime certo, igual ao mangá: URL compartilhada
  ou de deeplink resolve na fonte de anime instalada que
  sabe resolver o endereço (ResolvableAnimeSource) e abre
  os detalhes do anime; URL com título junto também
  resolve, e o que não resolve cai na busca global como
  antes. Compartilhar anime agora manda o endereço da
  página na fonte, igual ao mangá.
- Toque na linha do widget de próximos episódios abre o
  anime certo (fonte e endereço na consulta do widget,
  pedido único por anime); tocar fora continua abrindo o
  app. Categoria protegida e bloqueio do app continuam
  fora do widget.
- Notificação de episódios novos por obra, igual à do
  mangá: resumo agrupado mais uma por anime (teto de 25
  por rodada) abrindo o anime certo, com Ver episódios,
  Marcar assistidos e Baixar só daquele anime. Com
  ocultar conteúdo ligado só aparece o resumo sem
  título; modo anônimo e categoria protegida continuam
  fora do aviso.
- Link de adicionar repositório de anime
  (aniyomi://add-repo?url=... e
  inkverse://add-anime-repo?url=...) cai nas lojas de
  anime com o endereço preenchido pra confirmar, igual
  ao do mangá; os formatos do mangá não mudaram.
- Atalhos de Atualizações e Histórico de anime ao
  segurar o ícone, igual aos de mangá. 5 textos novos
  nos três idiomas; NOVIDADES pt/en anotado. Sem
  migração, sem apagar dado, função, biblioteca,
  histórico ou progresso.

## INKVERSE pacote 206 — paridade mangá x anime (leva 14)

- Estatísticas/perfil contando anime: o Seu universo soma
  capítulos lidos e episódios assistidos na mesma curva de
  nível (função única nivelInkverse, reusada pela
  retrospectiva no lugar da cópia dela; só soma, então o
  nível nunca cai — com 12.707 capítulos ele segue no
  nível 39 e os episódios só aproximam do próximo).
- Sequência atual/melhor e calendário de 28 dias juntam
  dias de leitura e dias assistindo (consulta nova
  getAnimeWatchedDays, dia distinto no banco no fuso
  atual), sem contar o mesmo dia duas vezes.
- Conquistas: tempo e sequência somados (tempo assistido
  com o teto de 6h por episódio dos pacotes 169/189) e
  conquistas novas de episódios (1/100/1.000/5.000),
  animes concluídos (1/10) e coleção de animes
  (100/1.000/10.000).
- Compartilhar progresso: texto e imagem com episódios
  assistidos, animes na biblioteca e sequência somada.
- Aba Animes das Estatísticas ganha bloco de trackers
  (animes monitorados e serviços usados, só contagem das
  chaves de vínculo, sem token e sem nota inventada) e
  bloco de atualização automática (animes na rodada pelo
  escopo escolhido, ligada a cada quantas horas e limite
  por rodada), igual aos blocos do mangá. 12 textos novos
  nos três idiomas; NOVIDADES pt/en anotado. Sem
  migração, sem apagar dado, função, biblioteca,
  histórico ou progresso.

## INKVERSE pacote 207 — paridade mangá x anime (leva 15)

Desempenho com ~94 mil animes, sem mudar comportamento:
consulta da Biblioteca de Animes agregada numa passada
só (LEFT JOIN + GROUP BY) em vez de 6 subconsultas por
linha, com índices novos (migração 30.sqm, só índice,
nenhum dado muda); resumo, agrupamento e lista de
fontes calculando fora da thread da tela (filtro,
busca e ordenação já estavam fora desde o 202);
atribuições de categorias/pastas só lidas quando há
categoria/pasta; capas personalizadas da fonte, busca
global e Feed em lote numa consulta só em vez de uma
por capa; atualizador paginado (páginas leves já na
ordem certa, sem carregar a biblioteca inteira com
contagens), sem reler os episódios salvos duas vezes
por anime e contagem do diálogo de atualizar direto
no banco. Manual continua sem limite (191), limite só
onde já existia, nada automático nasce ligado.
NOVIDADES pt/en anotado. Sem apagar dado, função,
biblioteca, histórico ou progresso.

## INKVERSE pacote 208 — paridade mangá x anime (leva final)

Limpar banco de anime igual ao do mangá: a tela
Limpar banco ganha divisão Mangás | Animes, o lado
anime lista as fontes com a contagem prévia do que
sairia, selecionar tudo/inverter e confirmação com o
total antes de apagar. Só sai anime fora da
biblioteca sem histórico, progresso, categoria,
pasta, assistir depois, anotação, capa
personalizada, download ou vínculo de monitoramento;
a exclusão confere as proteções de novo e nada é
apagado sozinho. Backup do Navegar anime: fontes
desativadas, buscas salvas do Feed e preferências de
cada fonte de anime em campos novos (117 a 120),
restaurando somando sem apagar o que já está no
aparelho; preferência sensível de fonte só com
"configurações privadas" ligado, igual ao mangá.
Backup antigo restaura como antes. Com o 208 fecha a
auditoria de paridade mangá × anime (193 a 208).
NOVIDADES pt/en anotado.

## INKVERSE pacote 209 — descoberta: sincronizar capítulos e abrir direto

Fecha o limite da etapa 39: **Abrir** num capítulo da
descoberta agora sincroniza os capítulos com a fonte
pelo `UpdateMangaFromRemote` (que usa o
`SyncChaptersWithSource`, preservando lido, progresso
e histórico) quando o capítulo ainda não existe no
banco, acha o capítulo local pelo endereço igual ao
deeplink e abre aquele capítulo direto no leitor,
igual ao fluxo normal. Capítulo já sincronizado abre
sem buscar de novo; falha mostra o motivo e não abre
obra errada. Botão principal segue abrindo a ficha
padrão. Sem migração, sem apagar dado, biblioteca,
histórico ou progresso. Doc em
`docs/architecture/DISCOVERY-CHAPTER-SYNC-209.md`,
com a fila das fatias restantes da arquitetura.
NOVIDADES pt/en anotado.

## INKVERSE pacote 210 — marcador de formato escondido e classificar individual

O marcador `[[INKVERSE_CONTENT_TYPE:...]]` do override
manual de formato não aparece mais nas anotações: a
descrição da obra e o editor de anotações mostram só
o texto do usuário (`visibleNotes`), salvar a nota
regrava o marcador por fora sem perder a
classificação, e a busca por anotações procura só no
texto visível. O cartão INKVERSE da obra ganhou
**Classificar: <formato>**, abrindo o mesmo diálogo
do lote da biblioteca pra classificar aquela obra
(Mangá/Manhwa/Manhua/HQ/Automático). O marcador
continua guardado em `notes`, então backup, migração
e abas de formato seguem como antes. Sem migração,
sem apagar dado, biblioteca, histórico ou progresso.
Doc em `docs/architecture/CONTENT-TYPE-MARKER-210.md`,
com a fila das fatias restantes da arquitetura.
NOVIDADES pt/en anotado.

## INKVERSE pacote 211 — último capítulo e retomada com horário real

Consulta agregada do último capítulo lido por obra da
biblioteca (`getLatestReadChapterPerLibraryManga`, maior
`read_at` real do histórico, sem data inventada e sem
migração), biblioteca mostrando "Último: Cap. N • pág. P •
dd/MM HH:mm" na lista e na grade confortável, Continuar
lendo escolhendo o capítulo parcial pelo horário real da
última leitura (sem histórico, ordem da fonte como antes) e
mapper da biblioteca de leitura com capítulo/página/horário
reais. Itens da biblioteca montados fora da thread da tela.
Doc em `docs/architecture/LAST-CHAPTER-211.md`, com a fila
das fatias restantes. NOVIDADES pt/en anotado.

## INKVERSE pacote 212 — motor de recomendações personalizadas (arquitetura v53)

Zip `INKVERSE-arquitetura-v53` diferenciado da v52: só o
`HomePersonalizedRecommendationEngine` novo, o teste dele e
o doc da etapa 53 (o resto do zip é snapshot antigo e não
subiu). O engine compõe o perfil aprendido das interações
persistidas com o ranking existente, preservando IDs
qualificados por fonte, exclusões e limite, sem inventar
catálogo. O `RecomendacoesInicioViewModel` (pacote 187)
passou a usar o engine como entrada única, sem mudar o que
a seção Para você mostra. Teste adaptado de `kotlin.test`
pra JUnit Jupiter. Sem migração, sem apagar dado. Doc em
`docs/architecture/HOME-PERSONALIZED-RECOMMENDATIONS-STEP-53.md`.
NOVIDADES pt/en anotado.

## INKVERSE pacote 213 — adaptador player Watch + roadmap SuperApp registrado

Zip `Inkverse-roadmap` conferido: snapshot do repo com um
documento novo, `docs/architecture/SUPERAPP-ROADMAP.md`
(etapas 0 a 6 do SuperApp), registrado como veio; o resto
é código já no main e não subiu. Fatia 4 da fila da
arquitetura: MPV e Chromecast gravam posição, assistido e
histórico pelo `WatchRepository`, via
`AdaptadorPlayerWatch`, fora da thread da tela e
preservando modo anônimo global e por extensão, ponto de
marcar como visto configurável, zerar a posição ao
terminar, sincronizar trackers, avanço de episódio e
limpeza de download. `WatchPlaybackProgress` ganhou
`completionPercent`/`isFinished` e o repositório passou a
zerar a posição ao terminar, igual ao caminho antigo.
Sem migração, sem apagar dado. Doc em
`docs/architecture/WATCH-PLAYER-ADAPTER-213.md`.
NOVIDADES pt/en anotado.

## INKVERSE pacote 214 — plano SuperApp registrado + inventario Watch

Documento `Plano_Completo_INKVERSE_SuperApp` recebido
em 2026-12-31, copia datada guardada fora do repo,
conferido contra o main, o roadmap do pacote 213 e a
fila das fatias: ele detalha o roadmap em etapas 0 a 8
sem mudar a direcao. Registrado em
`docs/architecture/SUPERAPP-PLAN-214.md` com o
mapeamento etapa x estado (0/1/2/7/8 em andamento ou em
parte feitos; 3 conta/sincronizacao, 4 IA, 5 comunidade
e 6 filmes/series esperando decisao/backend/provedor
do proprietario, sem comecar). Fatia 5 da fila:
inventario das entradas de anime em
`docs/architecture/WATCH-INVENTORY-214.md` — contrato
Watch e secao WATCH ja existem, anime entra por todas
as telas principais com paridade, e a recomendacao
registrada e nao criar aba WATCH dedicada agora, pra
nao duplicar a divisao Mangas | Animes. Somente
documentacao: sem migracao, sem apagar dado, nenhuma
tela ou rota mudou. NOVIDADES pt/en anotado.

## INKVERSE pacote 215 — adaptadores em app (HOME) + auditoria Etapa 0

Fatia da arquitetura: adaptadores em `app` traduzindo
destinos do contrato de navegacao pras rotas atuais,
uma secao de cada vez, comecando pela HOME. O
mapeamento rota->secao ja existia sem uso na UI; o 215
pos o caminho inverso (`InkverseDestination.
toTopLevelRoute()`, HOME -> Inicio, secao nao adaptada
devolve null) e ligou o `TabEvent.Inicio` nele, sem
mudar tela nem rota visivel, com testes. Tambem
registra a auditoria da Etapa 0 recebida em zip em
`docs/architecture/ETAPA-0-AUDITORIA.md`, conferida
contra o main e o plano do pacote 214: documento novo,
nenhum codigo do zip subiu; build nao validado no
ambiente da auditoria (validacao e Montar + aparelho),
regressao manual e revisao de servicos externos
(incluindo `google-services.json` do projeto
`mihonapp`) seguem pendentes de validacao/decisao do
proprietario, sem trocar credencial. Doc em
`docs/architecture/APP-ADAPTERS-215.md`. Sem migracao,
sem apagar dado. NOVIDADES pt/en anotado.

## INKVERSE pacote 216 — adaptadores de anime do catalogo unificado

Fatia da arquitetura: a descoberta unificada do Inicio
(pacotes 129-142) so buscava fontes de manga; o formato
ANIME existia no catalogo sem adaptador. O 216 liga as
fontes de anime instaladas ao mesmo catalogo
(`InstalledAnimeSourceHomeSearchProvider`, chave
`anime:<id>`, selo Anime, capa e generos, no maximo 4
fontes ao mesmo tempo), com toque abrindo a ficha de
anime e o campo virando "Pesquisar mangas e animes".
Regras da busca global reaproveitadas sem duplicar:
fonte desativada fora, 18+ so com "Incluir fontes 18+"
ligado, ocultar ja-na-biblioteca escondendo o salvo;
busca sem gravar historico/ultima fonte (anonimo sem o
que pausar). Doc em
`docs/architecture/ANIME-CATALOG-ADAPTERS-216.md`. Sem
migracao, sem apagar dado. NOVIDADES pt/en anotado.

## INKVERSE pacote 217 — Etapa 1: reduzir animacoes e skeleton

Zip `Inkverse-etapa1-pacote-para-implementacao`
recebido em 2026-12-31, copia datada guardada fora do
repo, diferenciado do snapshot da Etapa 0 e conferido
contra o main e o plano do pacote 214: snapshot
anterior aos pacotes 209-216, unico conteudo novo e o
documento de orientacoes da Etapa 1 (registrado em
`docs/implementation/ETAPA-1-ORIENTACOES-PARA-
IMPLEMENTACAO.md` com a conferencia; nenhum codigo do
zip subiu). Identidade premium, barra flutuante e
layouts ja existem (74/156/163/175/183-189) e nao foram
refeitos. A fatia que faltava do plano entrou:
interruptor "Reduzir animacoes" em Configuracoes ->
Aparencia (`reduceAnimations`, nasce desligado, textos
nos tres idiomas) e cartoes de espera (skeleton) na
descoberta do Inicio no lugar da rodinha, parados com
o interruptor ligado. Sem migracao, sem apagar dado.
NOVIDADES pt/en anotado.

## INKVERSE pacote 218 — UI consumindo HomePresentation + Etapa 2 registrada

Ultima fatia da fila da arquitetura: a secao Para
voce / Novidades pra voce do Inicio consome a
`HomePresentation` do pacote 149 de verdade — a lista
exibida e a da apresentacao normalizada (sem
duplicado, sem titulo em branco, limite por secao) e o
estado vazio vem de `HomeContentState.EMPTY`. Ordem,
ranking por generos, exclusao do Continuar, visual e
toques sao os mesmos dos prints aprovados; nada e
inventado. Doc em
`docs/architecture/HOME-PRESENTATION-UI-218.md`. O zip
da Etapa 2 (conta e sincronizacao) foi diferenciado
do snapshot da Etapa 1: unico conteudo novo e o
documento de orientacoes, registrado em
`docs/implementation/ETAPA-2-ORIENTACOES-PARA-IMPLEMENTACAO.md`
com a conferencia — a pre-condicao do documento (Etapa
1 integrada e compilando) nao estava cumprida e a
decisao de backend e do Jefferson, entao nenhum
backend, login ou sincronizacao entrou. Sem migracao,
sem apagar dado. NOVIDADES pt/en anotado.

## INKVERSE pacote 219 — Etapa 3 registrada, bloqueio informado

O zip da Etapa 3 (Inkverse AI) foi diferenciado do
snapshot da Etapa 2: unico conteudo novo sao o
documento de orientacoes, o prompt e o indice de
etapas; nenhum codigo do zip subiu. A pre-condicao
do documento nao esta cumprida: a Etapa 2 (conta e
sincronizacao) nao esta concluida e nao ha
backend/gateway aprovado, entao, como o documento
manda, nenhuma chamada real de IA, tela, SDK,
provedor ou chave entrou. O documento ficou
registrado em
`docs/implementation/ETAPA-3-ORIENTACOES-PARA-IMPLEMENTACAO.md`
com a conferencia e o bloqueio, junto da auditoria
e dos tres documentos exigidos:
`docs/architecture/INKVERSE-AI-ARCHITECTURE.md`,
`docs/architecture/INKVERSE-AI-PRIVACY-COSTS.md` e
`docs/architecture/INKVERSE-AI-THREAT-MODEL.md`.
Sem codigo de producao, sem migracao, sem apagar
dado e sem mudanca visivel para quem instala.

## INKVERSE pacote 220 — Etapa 2: fundacao Supabase

O Jefferson decidiu o backend da Etapa 2 em
2026-12-31: Supabase. A fundacao entrou sem conectar
nada de verdade, como o documento da etapa manda:
contrato neutro de conta e sincronizacao
(`eu.kanade.domain.account.ContaRepositorio`,
`EstadoConta`, `ContaLocalRepositorio`), configuracao
vazia por padrao guardada so no aparelho
(`ContaPreferences`: URL do projeto e chave publica
anon coladas pelo dono em Configuracoes > Conta
INKVERSE; URL sem https e chave service_role sao
recusadas antes de guardar), secao de conta mostrando
o estado real (nao configurada ou desconectada) sem
tela falsa de login, e os entregaveis da etapa:
`docs/architecture/ACCOUNT-SYNC-DECISION.md`,
`ACCOUNT-SYNC-DESIGN.md`, `ACCOUNT-SYNC-THREAT-MODEL.md`
e o passo a passo
`docs/implementation/ETAPA-2-SUPABASE-PASSO-A-PASSO.md`.
Decisao registrada tambem nos documentos das Etapas 2
e 3. Local-first: sem conta o app funciona inteiro;
nenhum SDK, login, sincronizacao, migracao ou segredo
entrou.

## INKVERSE pacote 221 — adaptadores em app (READ)

Segunda secao dos adaptadores em `app` (fila do pacote
215), sem mudar tela nem rota visivel: destino READ
resolve pela chave ("library" pra Biblioteca, "history"
pro Historico, chave desconhecida devolve null) e
`TabEvent.Library`/`TabEvent.History` passaram a
resolver pelo adaptador, com os mesmos efeitos de
antes e testes. Decisao do Jefferson em 2026-12-31
registrada: "deixa a conta por ultimo" — conta/
sincronizacao (Etapa 2, Supabase) fica por ultimo, sem
login, tabelas ou sincronizacao agora e sem cobrar a
criacao do projeto; a Etapa 3 segue bloqueada atras
dela. Doc em `docs/architecture/APP-ADAPTERS-221.md`.
Sem migracao, sem apagar dado, sem mudanca visivel
pra quem instala (sem NOVIDADES).

## INKVERSE pacote 222 — adaptadores em app (DISCOVER) + Etapa 4 registrada

Terceira secao dos adaptadores em `app` (fila do pacote
215), sem mudar tela nem rota visivel: destino DISCOVER
resolve pela chave ("updates" pra Atualizacoes, "browse"
pro Navegar, chave desconhecida devolve null) e
`TabEvent.Updates`/`TabEvent.Browse` passaram a resolver
pelo adaptador, com os mesmos efeitos de antes e testes.
Etapa 4 (Comunidade) registrada com o bloqueio: as
pre-condicoes (Etapas 1, 2 e 3 integradas e validadas;
autenticacao, backend, autorizacao e moderacao
aprovadas) nao estao cumpridas e a conta segue por
ultimo, por decisao do Jefferson em 2026-12-31 — nenhum
recurso social, tela, feed ou dado social entrou; so os
documentos `ETAPA-4-ORIENTACOES-PARA-IMPLEMENTACAO.md`,
`INKVERSE-COMMUNITY-ARCHITECTURE.md` e
`INKVERSE-COMMUNITY-SAFETY-PRIVACY.md`. Doc do adaptador
em `docs/architecture/APP-ADAPTERS-222.md`. Sem migracao,
sem apagar dado, sem mudanca visivel pra quem instala
(sem NOVIDADES).

## INKVERSE pacote 223 — adaptadores em app (PROFILE)

Quarta secao dos adaptadores em `app` (fila do pacote
215), sem mudar tela nem rota visivel: destino PROFILE
resolve pela chave ("more" pro Mais, chave desconhecida
devolve null) e `TabEvent.More` passou a resolver pelo
adaptador, com o mesmo efeito de antes (abrir downloads
quando pedido) e testes. Conta/sincronizacao segue por
ultimo, por decisao do Jefferson em 2026-12-31 — nada de
login, tabelas ou sincronizacao agora. Doc em
`docs/architecture/APP-ADAPTERS-223.md`. Sem migracao,
sem apagar dado, sem mudanca visivel pra quem instala
(sem NOVIDADES).

## INKVERSE pacote 224 — adaptadores em app (WATCH)

Ultima secao dos adaptadores em `app` (fila do pacote
215), sem mudar tela nem rota visivel e sem criar aba
WATCH dedicada (inventario do pacote 214): destino
WATCH resolve pela chave pras rotas atuais que ja
hospedam o anime ("discover"/"library"/"history"/
"updates", chave desconhecida devolve null) e a
Biblioteca de Animes (`TabEvent.Library` com anime)
passou a resolver pelo adaptador, com os mesmos
efeitos de antes e testes. Com o 224 fecham as cinco
secoes do adaptador. Conta/sincronizacao segue por
ultimo, por decisao do Jefferson em 2026-12-31 — nada
de login, tabelas ou sincronizacao agora. Doc em
`docs/architecture/APP-ADAPTERS-224.md`. Sem migracao,
sem apagar dado, sem mudanca visivel pra quem instala
(sem NOVIDADES).

## INKVERSE pacote 225 — correcao da compilacao do Montar

Log do Montar de 2026-12-31 (11:23 UTC, versao
automatica 6.1.4): `:app:compileReleaseKotlin` falhou
com 20 erros de codigo em 8 arquivos, acumulados das
levas sem Montar desde a 6.1.3 — nao foi rede nem push
recusado. Correcoes: import de `dp` no TabbedScreen
(185); parametro `onSetContentType` que faltava no
MangaScreenLargeImpl (210); `estadoMidia` inexistente
no ClearDatabaseScreen, a variavel e `midia` (208);
texto de compartilhar lido no contexto composable, fora
do clique (206); `LongArray` sem `isNullOrEmpty` no
NotificationReceiver (196/205); `ensureActive()` via
`currentCoroutineContext()` no atualizador paginado
(207); `@Composable` duplicado removido do
SeloSemRepositorioAnime (resto do 190b); e `coverData`
do banner tipado com o MangaCover do dominio (185).
Varredura do mesmo tipo sem outro caso. Conta/
sincronizacao segue por ultimo, por decisao do
Jefferson em 2026-12-31. Sem migracao, sem apagar
dado, sem mudanca visivel pra quem instala (sem
NOVIDADES; a lista acumulada segue pra proxima
release).

## INKVERSE pacote 226 — Etapa 5 Play + Extensions (compatibilidade)

Primeira fatia da Etapa 5 revisada, na ordem do
documento (auditar, compatibilidade primeiro):
`WatchContentType` ganhou DRAMA, completando filmes,
series, animes e doramas sem mudar os tipos atuais, e
`:feature:watch` ganhou contratos por capacidade
(`PlayCapability`, `PlaySourceCapabilities`) — a fonte
declara tipos/capacidades e quem chama valida antes;
extensao de anime atual vale como `LEGACY_ANIME`, sem
presumir filme/serie/dorama. Auditoria registrada no
documento da etapa e em
`docs/architecture/INKVERSE-PLAY-EXTENSIONS-226.md`.
Nenhuma extensao existente substituida, nenhuma fonte
embutida, nenhuma tela falsa, nenhum dado tocado.
Conta/sincronizacao segue por ultimo (decisao do
Jefferson em 2026-12-31), entao listas do Play seguem
locais e sync nao e simulado. Sem migracao, sem
mudanca visivel pra quem instala (sem NOVIDADES).

## INKVERSE pacote 227 — Etapa 5 central de extensões

Segunda fatia da Etapa 5 (fila do pacote 226): a
lista de extensões de anime e os detalhes da extensão
mostram tipo e capacidades do contrato do Play
(`LEGACY_ANIME`: Anime + catálogo, busca, detalhes,
episódios e reprodução), sem presumir filme, série ou
dorama. Nenhuma extensão existente substituída,
nenhuma fonte embutida, nenhum scraping, nenhuma tela
falsa, nenhum dado tocado. Conta/sincronização segue
por último (decisão do Jefferson em 2026-12-31). Sem
migração; textos novos nos três idiomas e NOVIDADES
anotado pt+en.

## INKVERSE pacote 228 — Etapa 5 pesquisa Play por categoria

Terceira fatia da Etapa 5 (fila do pacote 227):
pesquisa unificada por categoria na busca global
existente, com chips Todos/Filme/Série/Anime/Dorama.
Só entra fonte instalada e habilitada que declara o
tipo e a capacidade SEARCH no contrato do pacote 226;
a extensão de anime atual declara `LEGACY_ANIME`, então
entra em Anime/Todos e nunca em Filme, Série ou Dorama
por presunção, e categoria sem fonte compatível mostra
aviso honesto, sem tela falsa. Concorrência limitada,
timeout, cancelamento, 18+, ocultar na biblioteca e
fonte identificada no grupo seguem como já valiam.
Nenhuma extensão existente substituída, nenhuma fonte
embutida, nenhum scraping, nenhum dado tocado.
Conta/sincronização segue por último (decisão do
Jefferson em 2026-12-31). Sem migração; texto novo nos
três idiomas e NOVIDADES anotado pt+en.

## INKVERSE pacote 229 — Etapa 5 catálogo/detalhes Play por tipo

Quarta fatia da Etapa 5 (fila do pacote 228): o
catálogo da fonte e a ficha do conteúdo mostram o
tipo do Play pelo contrato declarado pela fonte
(pacote 226), reusando os selos do pacote 227.
Biblioteca, histórico, downloads e player são os do
anime, reusados sem duplicar. A extensão de anime
atual declara `LEGACY_ANIME`, então o selo diz Anime,
sem presumir filme, série ou dorama. Nenhuma extensão
existente substituída, nenhuma fonte embutida, nenhum
scraping, nenhuma tela falsa, nenhum dado tocado.
Conta/sincronização segue por último (decisão do
Jefferson em 2026-12-31). Sem migração; NOVIDADES
anotado pt+en.

## INKVERSE pacote 230 — Etapa 5 listas locais por tipo

Ultima fatia da Etapa 5 (fila do pacote 229): tela
Minhas listas no Mais agrupando quero assistir
(status planejado do monitoramento + assistir
depois, sem duplicar), assistindo, pausado,
concluido e abandonado, com chips por tipo
(Todos/Filme/Serie/Anime/Dorama), mover de lista e
tirar preservando a nota, e tocar abrindo a ficha
existente. Regra por tipo: filme so quero assistir
e assistido; serie, anime e dorama as cinco listas.
Tipo sem fonte que o declare mostra o aviso honesto
existente, sem lista inventada — a extensao de anime
atual declara `LEGACY_ANIME`. Tudo local, sem
simular sincronizacao com a conta por ultimo
(decisao do Jefferson em 2026-12-31). Nenhuma
extensao existente substituida, nenhuma fonte
embutida, nenhum scraping, nenhuma tela falsa,
nenhum dado tocado. Sem migracao; NOVIDADES anotado
pt+en. Com o 230 fecha a Etapa 5.

## INKVERSE pacote 231 — Etapa 7 perfil local editavel

Primeira fatia da Etapa 7 (documento registrado em
docs/implementation/ETAPA-7-PERFIL-PERSONALIZACAO.md;
a Etapa 6 foi dispensada pelo Jefferson em
2026-12-31 e nao deve ser implementada). Perfil do
Seu universo editavel no aparelho: nome de exibicao
e biografia opcional com previa, salvar e cancelar,
reusando o nome local ja guardado pela saudacao e o
avatar com foto existentes. Conta por ultimo
(decisao dele de 2026-12-31): nada de login, e-mail
exposto ou sincronizacao simulada; Etapas 3/4 seguem
bloqueadas atras da conta e nenhuma IA e fingida.
Temas, 6 layouts, atalhos e reduzir animacoes ja
existiam e nao foram refeitos. Fila da etapa: Home
configuravel, preferencias de conteudo,
personalizacao visual fina e recomendacoes
controladas. Sem migracao, sem apagar dado;
NOVIDADES anotado pt+en.

## INKVERSE pacote 232 — Etapa 7 Home configuravel

Segunda fatia da Etapa 7, na fila do pacote 231
(documento em
docs/architecture/INKVERSE-HOME-CONFIGURAVEL-232.md;
a Etapa 6 foi dispensada pelo Jefferson em
2026-12-31 e nao deve ser implementada). Inicio
configuravel no layout principal: mostrar/ocultar e
subir/descer secoes (banner, atalhos, Descobrir
conteudo, Continuar, temporada, Quero assistir
depois, Sortear, Novidades/Para voce, Seu universo
e Descubra ainda mais) e atalhos (Mangas, Animes,
Favoritos, Historico e Calendario) em Configuracoes
> Aparencia, com Restaurar padrao. Padrao identico
ao visual aprovado nos prints; chips de filtro
continuam valendo; outros layouts e tablet seguem
como estavam. Conta por ultimo (decisao dele de
2026-12-31): ordem guardada so neste aparelho, sem
sincronizacao simulada. Fila da etapa: preferencias
de conteudo, personalizacao visual fina e
recomendacoes controladas. Sem migracao, sem apagar
dado; NOVIDADES anotado pt+en.

## INKVERSE pacote 233 — Etapa 7 preferencias de conteudo

Terceira fatia da Etapa 7, na fila do pacote 232
(documento em
docs/architecture/INKVERSE-CONTEUDO-PREFERENCIAS-233.md;
a Etapa 6 foi dispensada pelo Jefferson em
2026-12-31 e nao deve ser implementada).
Configuracoes > Aparencia > Preferencias de
conteudo: generos e categorias preferidos
(separados por virgula) e tipos preferidos
(manga, manhwa, manhua, HQ e anime), com Limpar
preferencias. A secao Para voce do Inicio sobe
candidato com genero, categoria da biblioteca ou
tipo preferido, sem esconder o resto; preferencia
declarada ranqueia mesmo sem perfil aprendido, e
sem preferencia a ordem e a de antes. Conta por
ultimo (decisao dele de 2026-12-31): guardado so
neste aparelho, sem sincronizacao simulada. Fila
da etapa: personalizacao visual fina e
recomendacoes controladas. Sem migracao, sem
apagar dado; NOVIDADES anotado pt+en.

## INKVERSE pacote 234 — Etapa 7 personalizacao visual fina

Quarta fatia da Etapa 7, na fila do pacote 233
(documento em
docs/architecture/INKVERSE-VISUAL-FINO-234.md;
a Etapa 6 foi dispensada pelo Jefferson em
2026-12-31 e nao deve ser implementada).
Configuracoes > Aparencia > Personalizacao
visual: densidade da interface de 85% a 115% e
tamanho do texto de 85% a 130%, em passos de 5%,
com previa ao vivo e restaurar padrao. O padrao
dos dois e 100%, entao quem nao mexer ve
exatamente o visual aprovado nos prints; a
densidade multiplica a densidade da tela e o
texto multiplica a escala de fonte do sistema,
valendo nas telas do app pelo tema global (o
player mantem o controle proprio de tamanho).
Conta por ultimo (decisao dele de 2026-12-31):
guardado so neste aparelho, sem sincronizacao
simulada. Fila da etapa: recomendacoes
controladas. Sem migracao, sem apagar dado;
NOVIDADES anotado pt+en.

## INKVERSE pacote 235 — Etapa 7 recomendacoes controladas

Ultima fatia da Etapa 7, na fila do pacote 234
(documento em
docs/architecture/INKVERSE-RECOMENDACOES-CONTROLADAS-235.md;
a Etapa 6 foi dispensada pelo Jefferson em
2026-12-31 e nao deve ser implementada).
Configuracoes > Aparencia > Recomendacoes:
interruptor de personalizacao do Para voce,
ligado por padrao como ja era; desligado, nada e
coletado e a secao volta a ordem normal, igual ao
modo anonimo. Limpar dados de recomendacao, com
confirmacao, apaga so as interacoes locais
aprendidas e marca o instante da limpeza, entao o
historico antigo nao e recoletado sozinho; so
leitura e episodio novos alimentam o perfil de
novo. Biblioteca, historico, progresso e
preferencias de conteudo nao sao tocados. Conta
por ultimo (decisao dele de 2026-12-31): guardado
so neste aparelho, sem sincronizacao simulada.
Com este pacote a Etapa 7 fecha. Sem migracao;
NOVIDADES anotado pt+en.

## INKVERSE pacote 236 — Etapa 7 personalizar menu inferior

Material novo do Jefferson em 2026-12-31
(INKVERSE-Etapa7-Personalizacao-Menu), diferenciado
do zip anterior da Etapa 7: o requisito novo e o
item 4, personalizar o menu inferior (documento em
docs/architecture/INKVERSE-MENU-INFERIOR-236.md; a
Etapa 6 foi dispensada por ele e nao deve ser
implementada). Configuracoes > Aparencia >
Personalizar menu inferior: destinos reais (Inicio,
Biblioteca, Historico, Navegar, Atualizacoes e
Mais), mostrar/ocultar e reordenar com
subir/descer, pre-visualizacao da barra e botoes
Salvar, Cancelar e Restaurar padrao; nada muda na
barra ate salvar. Essenciais travados (Inicio,
Biblioteca e Mais), minimo de 3 e maximo de 5
itens visiveis, limite do componente atual. Padrao
identico aos prints; destino oculto continua
acessivel pelo Inicio e pelas notificacoes, sem
mudar rota, deep link nem back stack. Vale no
layout principal; os outros layouts mantem a
estrutura do pacote 175. Icones alternativos nao
entraram: nao ha conjunto alternativo consistente
no app. Conta por ultimo: guardado so neste
aparelho, sem sincronizacao simulada. Sem
migracao; NOVIDADES anotado pt+en.

## INKVERSE pacote 237

Correcao da compilacao do Montar de 2026-12-31
(versao automatica 6.1.5): os 19 erros de
:app:compileReleaseKotlin eram todos do mesmo trecho
do pacote 233 em RecomendacoesInicioViewModel.kt. O
mapper da consulta getCategoriesByMangaIds estava
passado ao awaitAsList(), que nao aceita argumento; no
SQLDelight o mapper vai na chamada da consulta, como
ja faz a consulta de generos de anime no mesmo arquivo.
A correcao move o mapper pra consulta e tipa o mapa
de categorias explicitamente. Varredura nos pacotes
226-236: so o 233 tinha awaitAsList com mapper, nenhum
outro caso. Conta por ultimo; sem migracao, sem apagar
dado e sem mudanca visivel pra quem instala.

## INKVERSE pacote 238

Numero da versao na sequencia do Jefferson: ele
corrigiu em 2026-12-31 que era pra comecar 0.6.4 em
vez de 6.1.4 (esquema 0.6.x -> 0.7.0 ... 0.9.9 ->
1.0.0). Estado conferido: ultima release v6.1.4,
codigo em 6.1.5 com versionCode 89 (bump do Montar
que falhou na compilacao, corrigido no pacote 237).
O pacote renomeia o codigo pra 0.6.5 subindo o
versionCode pra 90: o Android instala por cima pelo
versionCode, nao pelo nome, entao o nome menor
instala normal sobre a 6.1.4 e o codigo interno
continua sempre subindo. O escolher-versao.py mapeia
as releases antigas (1.2 ate 6.1.4) pra posicao
equivalente na sequencia nova (6.1.4 -> 0.6.4) antes
de escolher, com a virada 0.6.9 -> 0.7.0 e 0.9.9 ->
1.0.0; campo versao vazio automatico e preenchido
mandando, como antes. Workflow do Montar sem mudanca
(a trava de versao menor que a do codigo passa com o
codigo ja renomeado). NOVIDADES anotado pt+en. Sem
migracao, sem apagar dado, conta por ultimo.

## INKVERSE pacote 239

Preto absoluto em qualquer layout: o Jefferson mandou
print de Configuracoes -> Aparencia em 2026-12-31 com
o interruptor ligado, layout Disney+ e tema Padrao, e
disse que o modo absoluto parecia nao pegar - o fundo
continuava azul-marinho. Causa conferida no main
pos-238: o AMOLED entra no esquema base do tema de
cor, mas a paleta do layout (pacotes 156/175) era
aplicada depois e sobrescrevia background, surface e
containers com o fundo da paleta; so o layout
INKVERSE, sem paleta propria, mostrava preto de
verdade. O aplicarLayout agora recebe pretoAbsoluto:
ligado, fundo, superficie e containers baixos sao
preto puro em qualquer layout e o container da barra
vira cinza quase preto neutro, mantendo destaque,
cartoes, texto e bordas da paleta; desligado, volta
exatamente ao que era. O TachiyomiTheme le o
interruptor de forma reativa (collectAsState), entao
muda na hora sem reiniciar, valendo no tema escuro do
sistema e nos layouts de streaming (escuros mesmo com
tema claro); INKVERSE com tema claro continua claro.
NOVIDADES anotado pt+en. Sem migracao, sem apagar
dado, conta por ultimo.

## INKVERSE pacote 260

Servico em primeiro plano recusado pelo Android nao
derruba tarefa em segundo plano (log dele via
Copilot de 2027-01-01, Xiaomi Android 16:
ForegroundServiceStartNotAllowedException no
EHentaiUpdateWorker, sem falha fatal). Conferencia:
esse worker nao existe no codigo do INKVERSE (vem
de extensao, nao se corrige daqui); os workers do
app ja passavam por setForegroundSafely capturando
IllegalStateException. Agora processo em segundo
plano de verdade nem tenta o foreground no Android
12+ e a tarefa continua sem notificacao de
progresso; instalador de extensao recusado mostra
motivo claro. Aviso de extensao nao confiavel e
protecao esperada do loader de manga, registrado
no doc sem afrouxar nada. Texto novo nos tres
idiomas, doc novo
INKVERSE-FOREGROUND-SEGUNDO-PLANO-260.md,
NOVIDADES anotado pt+en. Sem migracao.

## INKVERSE pacote 259

Episodio entra direto no play na maior qualidade e
troca de servidor/qualidade dentro do player pelo
botao HQ (pedido dele de 2027-01-01 com prints da
folha de servidores, do HQ e da folha Qualities;
"ja entrasse direto no play", maior qualidade
primeiro). Toque normal nao para mais na folha dos
detalhes (ela continua pro baixar e pro erro sem
video); alternativas vao junto pro player ou sao
buscadas na fonte; folha HQ lista maior primeiro
com resolucao/bitrate e atual destacada, trocar
mantem a posicao; servidor que falha cai pra
proxima alternativa sem repetir as tentadas.
Textos novos nos tres idiomas, doc novo
INKVERSE-PLAY-DIRETO-QUALIDADE-259.md, NOVIDADES
anotado pt+en. Sem migracao, nada apagado.

## INKVERSE pacote 258

Recentes da fonte de anime vazio com motivo claro
(print dele de 2027-01-01 02:45, AniBunker em
Recentes vazia; "So Recentes vem vazio", Popular e
busca funcionando). Conferencia: chip so com
supportsLatest e chamada getLatestUpdates(1) certa;
quem devolveu vazio foi a extensao/site da fonte, e
pagina toda oculta ja tinha aviso do pacote 192.
Agora Recentes vazio diz o motivo provavel com
Tentar de novo e Ver Popular, fonte sem suporte a
recentes tem mensagem propria e pagina toda oculta
ganha Mostrar so nesta listagem, ao lado do
Carregar mais. Textos novos nos tres idiomas, doc
novo INKVERSE-RECENTES-FONTE-258.md, NOVIDADES
anotado pt+en. Sem migracao, nada apagado.

## INKVERSE pacote 257

Instalar extensao de manga: motivo real da recusa
(prints dele de 2026-12-31 23:17-23:20, permissao de
instalar apps desconhecidos ja ligada no Xiaomi e a
extensao recusando mesmo assim). No Xiaomi o instalador
e o legado (ACTION_INSTALL_PACKAGE); a intent nao
levava ClipData nem concessao explicita de leitura ao
instalador da MIUI, e conflito de assinatura de outra
loja (Keiyoushi x Project Nox Manga) ou versao mais
antiga recusava sem motivo. Agora a conferencia antes
de instalar diz o motivo real, o caminho legado leva
ClipData e concessao explicita (anime tambem, paridade)
e o aviso de recusa nao culpa mais a permissao.
Protecoes dos pacotes 243-247 intactas.

## INKVERSE pacote 256

Correcao da compilacao do Montar (log dele de
2026-12-31 22:56, Montar da 0.6.8 parando em
:app:compileReleaseKotlin com 5 erros no
ExtensionInstaller.kt do pacote 255). Causa:
stringResource e extensao de Context e as quatro
chamadas novas ficaram sem receptor dentro da
corrotina, onde o receptor implicito e CoroutineScope;
o erro de ambiguidade do Exception era cascata.
Agora context.stringResource(...) nos quatro pontos.
Varredura do mesmo tipo no 255 sem outro caso. Sem
NOVIDADES novo: o item do 255 continua pendente.

## INKVERSE pacote 255

Instalar extensao de manga volta a abrir o instalador
(relatos dele de 2026-12-31 22:39-22:42: "Baixa mas
nao instala"). Causa: o APK de manga baixava pra raiz
do cache e o FileProvider estreito do pacote 245
tirou a raiz dos caminhos, entao getUriForFile falhava
e a excecao virava so erro no log. Agora o APK nasce
em cache/manga-extensions/, so essa subpasta entra no
FileProvider, https continua, e falha mostra o motivo
na tela; sem a permissao de instalar apps
desconhecidos, avisa e abre a tela da permissao.
Textos novos nos tres idiomas. NOVIDADES pt+en.

## INKVERSE pacote 254

Selo "Sem repositorio" oferecendo cadastrar a loja
conhecida (prints dele de 2026-12-31 17:10 e 21:21,
ja depois da 0.6.6 com o 249). O caminho que o 249
nao cobria e a loja de origem nao cadastrada no
aparelho: tocando no selo, o app procura a extensao
nas lojas conhecidas nao cadastradas (Project Nox,
Yuzono, SalmanBappi) e, achando, oferece "Cadastrar
loja" com um toque, validando o indice antes de
salvar; nada e cadastrado sozinho. Selo tambem nao
aparece durante o carregamento do catalogo. Textos
novos nos tres idiomas. NOVIDADES anotado pt+en.

## INKVERSE pacote 253

Correcao da fila 251/252 (logs do Aplicar pacote de
2026-12-31 20:50 e 21:01 UTC). O 251 ancorou as
notas dele no primeiro item do NOVIDADES.md de
quando foi montado; o 250 aplicou antes, pos o item
dele no topo e a ancora sumiu nos dois idiomas,
entao o 251 saia com exit 1 e o 252 nem rodava.
Este pacote, com nome ordenando antes do 251, move
o item do 250 pra depois do item do 249 no
NOVIDADES.md e restaura a ancora, sem apagar item
nem pacote. Doc novo
`docs/architecture/INKVERSE-CORRECAO-253.md`. Sem
codigo do app e sem NOVIDADES novo.

## INKVERSE pacote 250

Fonte escondida facil de descobrir e mostrar (pedido
dele). Aviso discreto so quando algo esta escondido
por escolha dele, com quantas, o motivo e botao
Mostrar por motivo, mangas e animes iguais: loja
oculta, filtro de idioma e 18+ nas extensoes de
anime; fonte desativada nas fontes de anime (aviso
que ja existia ganhou o Mostrar); filtro de idioma e
aviso de conteudo nas extensoes de manga (dominio
contando, escolha de conteudo ao vivo, aviso mesmo
com a lista vazia); fonte desativada nas fontes de
manga. Nada esconde por padrao e o botao antigo do
pacote 176 nao volta. Textos novos nos tres idiomas.
NOVIDADES anotado pt+en.

## INKVERSE pacote 249

Selo "Sem repositorio" so quando a extensao instalada
nao esta em nenhuma loja mesmo (prints dele: AniBunker,
Anikyuu e Rede Canais, que existem no catalogo do
Project Nox). Loja oculta volta a valer pras ja
instaladas dela (selo fora, atualizacao de volta) sem
mostrar o resto do catalogo; com loja falhando ao ler,
o selo nao aparece; deduplicacao por nome e idioma
nunca descarta instalada. Selo que sobra e tocavel,
explicando e levando pra tela de lojas. Texto novo
ink_sem_repositorio_texto nos tres idiomas. NOVIDADES
anotado pt+en.

## INKVERSE pacote 247

Etapa 11, ultima fatia de codigo: procedimento de
incidente documentado no repositorio
(`docs/architecture/ETAPA-11-INCIDENTE-247.md`) - conter,
revogar, avisar, corrigir, publicar e registrar se uma
release, loja ou extensao for comprometida, sem trocar
assinatura/applicationId no susto e sem segredo em aviso
publico. A auditoria de dependencias/analise estatica do
pipeline vai como workflow colavel de edicao manual do
proprietario, fora do pacote. Com o 247 verde, a parte de
codigo da Etapa 11 fecha; restam a validacao no aparelho
e ele colar o workflow. Sem chave/token no app, conta
por ultimo, Etapa 6 dispensada.

## INKVERSE pacote 248

Banner Em alta do Inicio com rotacao automatica e
arrastar pro lado, pedido do proprietario com print: o
conteudo virou pager horizontal entre os 5 recentes (o
mais recente primeiro, lendo um novo volta pro primeiro),
rotacao a cada 5 segundos pausando enquanto ele arrasta
ou troca na mao e desligada com "Reduzir animacoes"
ligado, pontinhos acompanhando e clicaveis, Continuar
lendo abrindo o capitulo do item mostrado. NOVIDADES
anotado pt+en.

## INKVERSE pacote 246

Etapa 11, quarta fatia: WebView e logs com URL. Os
cabecalhos da fonte ja so iam pro host da pagina aberta;
agora a WebView tambem nao abre arquivo local nem conteudo
de outro app, navegacao interna so aceita http/https e os
logs da WebView registram so o host, sem caminho nem
parametro. Login de fonte e Cloudflare continuam iguais.
Sem chave/token no app, conta por ultimo, Etapa 6
dispensada. NOVIDADES anotado pt+en.

## INKVERSE pacote 245

Etapa 11, terceira fatia: caminhos do FileProvider
estreitos. Antes o provedor de arquivos compartilhados
expunha cache inteiro, armazenamento externo inteiro e a
raiz de armazenamento; agora so as pastas que compartilhar
progresso/retrospectiva/backup, instalar atualizacao e
extensao de anime, abrir episodio baixado em outro player e
compartilhar captura/GIF realmente usam, com os arquivos
temporarios movidos pra subpastas proprias. Exportar
episodio e abrir backup nao mudam. Sem chave/token no app,
conta por ultimo, Etapa 6 dispensada.
NOVIDADES anotado pt+en.

## INKVERSE pacote 244

Etapa 11, segunda fatia: endereco do APK da extensao so
https. O anime ja recusava APK sem https e redirecionamento
que sai do https; o manga baixava de qualquer endereco e so
conferia a assinatura depois. Agora instalar e atualizar
extensao de manga recusa APK sem https antes de baixar e
redirecionamento que sai do https antes de gravar, igual ao
anime e as lojas do pacote 243. Loja antiga salva nao e
apagada e extensao ja instalada nao e tocada. Sem
chave/token no app, conta por ultimo, Etapa 6 dispensada.
NOVIDADES anotado pt+en.

## INKVERSE pacote 243

Etapa 11, primeira fatia: seguranca avancada. Modelo de
ameacas e inventario documentados a partir do codigo real
(dados locais, segredos so no aparelho, extensoes, deep
links, FileProvider, cleartext das fontes, atualizacao pelo
GitHub), com riscos classificados e fila da etapa. Correcao:
loja de extensoes de manga so por https, igual ao lado anime
ja fazia - indice http pode ser trocado no caminho junto da
chave de assinatura confiada; salto pro indice novo e lista
de extensoes separada tambem exigem https. Loja ja salva nao
e apagada. Sem chave/token no app, conta por ultimo, Etapa 6
dispensada. NOVIDADES anotado pt+en.

## INKVERSE pacote 242

Etapa 10, segunda fatia: historico de versoes dentro do app.
Sobre -> Historico de versoes (e "O que ha de novo") abre tela
propria com a lista das releases publicas do GitHub, notas em
markdown expansivel, data, canal beta, numeracao antiga mapeada
pra sequencia 0.6.x (6.1.4 aparece v0.6.4) e selo na versao
instalada, sem sair pro navegador. Somente leitura da API
publica, sem token/chave no app. Fila no documento da etapa.

## INKVERSE pacote 241

Etapa 10, primeira fatia: atualizacoes proprias via GitHub
Releases, sem Play Store. Comparacao na sequencia 0.6.x mapeando
a numeracao antiga (6.1.4 vale 0.6.4); detalhes antes de baixar
(origem, canal, data, tamanho, SHA-256); download so apos aceitar;
integridade conferida (SHA-256, pacote e assinatura) antes de
instalar pelo Android; links so do repositorio oficial; historico
de versoes na tela Sobre. Sem token/chave no app, assinatura e
applicationId intactos. Fila no documento da etapa.

## INKVERSE pacote 240

Etapa 8, primeira fatia: auditoria objetiva das etapas
anteriores e checklist QA/release, a partir dos
documentos enviados pelo Jefferson em 2026-12-31 (o zip
so traz especificacao e prompt). Classificacao sem
presumir: Etapa 1 implementada com aparelho pendente;
Etapa 2 so fundacao, conta por ultimo por decisao dele;
Etapas 3 e 4 bloqueadas atras da conta; Etapa 5 Play e
Etapa 7 personalizacao implementadas com compilacao e
aparelho pendentes; Etapa 6 dispensada e nao
implementada. Bloqueios registrados: Gradle nao baixa
no ambiente de trabalho, validacao real e Aplicar
pacote verde + Montar + aparelho; revisao do
google-services do projeto mihonapp e politica de
privacidade propria pendentes de decisao dele. Fila da
Etapa 8 registrada no documento de auditoria. Sem
funcionalidade nova, sem publicar nada, sem mexer em
assinatura, banco, IDs ou navegacao. Sem NOVIDADES:
nada muda pra quem instala.

## INKVERSE pacote 252

Video vertical (9:16) em pe automatico (pedido dele;
entre tela cheia e sem cortar, "pode ser os 2 tipos").
O player le dwidth/dheight do MPV no ciclo de estado;
video mais alto que largo gira pra retrato sozinho no
tipo das Configuracoes do Player (sem cortar, padrao;
tela cheia preenchendo; ou desligado). Video deitado
igual ao de antes e voltando pra um deitado restaura
orientacao e proporcao sem gravar a temporaria. Botao
girar ganha do automatico no episodio. PiP com a
proporcao real do video. Textos novos nos tres
idiomas, doc novo
docs/architecture/INKVERSE-VIDEO-VERTICAL-252.md,
NOVIDADES anotado pt+en.

## INKVERSE pacote 251

Play do torrent mais rapido (pedido dele: "Pode
melhorar o play do torrent" / "Deixe a velocidade
mais rapido"). O motor TorrServer subia sem ajuste
nenhum, nos padroes dele; agora, uma vez por
abertura do app e antes de adicionar o torrent:
conexoes 25 -> 60, cache 64 MB -> 256 MB, preload
50% -> 10%, leitura adiantada 95% -> 100%, modo
responsivo ligado, sem limite de baixar/subir, DHT
ate 1000, desconexao 30s -> 60s e trackers publicos
14 -> 22. Espera dos metadados consultando a cada
0,8s (antes 3s) mostrando fontes, velocidade e
tempo na tela. MPV com cache maior so no stream do
torrent (demuxer 256 MiB, volta 64 MiB, 120s
adiantado); link direto e download iguais. Escolha
do arquivo sem sample/trailer/proof e index= so
valendo pra video. Doc novo
`docs/architecture/INKVERSE-TORRENT-RAPIDO-251.md`,
NOVIDADES anotado pt+en. Limite honesto: torrent
sem fontes nao tem conserto por pacote.

## INKVERSE pacote 261

Conta comecando agora por decisao dele de 2027-01-01
("Comecar a conta agora, pra destravar a
Comunidade"), substituindo o "deixa a conta por
ultimo" de 2026-12-31. Primeira fatia sobre a
fundacao do 220: login e criar conta por e-mail e
senha no Supabase Auth por REST com OkHttp, sem SDK
novo, so com a URL e a chave publica coladas no
aparelho, sessao so no aparelho com renovacao e
sair da conta, estado conectado de verdade.
Local-first intacto, nenhuma chave privada no
codigo. Textos novos nos tres idiomas, doc novo
INKVERSE-CONTA-LOGIN-261.md, NOVIDADES anotado
pt+en. Sem migracao. Falta ele criar o projeto no
Supabase e colar URL e chave anon public; tabelas,
RLS, sincronizacao e Comunidade vem atras.

## INKVERSE pacote 263

Pesquisar extensoes acha, relato dele de
2027-01-01. Causa: a busca so comparava com o que
ja tinha passado pelos filtros de idioma/18+
(manga removia do catalogo antes da busca; anime
tirava idioma, 18+, loja oculta e fonte desativada
da lista) e comparava com acento/espaco exatos.
Agora busca explicita atravessa idioma, 18+, loja
oculta e fonte desativada nos dois lados, pra
instalada e catalogo, comparando sem acento, caixa
nem espaco e casando pacote, idioma, loja e fonte.
Sem busca, lista e aviso de escondidas do 250
iguais. Doc novo INKVERSE-PESQUISA-EXTENSOES-263.md,
NOVIDADES anotado pt+en. Sem migracao.

## INKVERSE pacote 264

Migrar em tela cheia, pedido dele de 2027-01-01
com print ("deixa tela cheia"). A tela "Migrar de
<fonte>" do anime era AlertDialog com lista fixa
de 320dp e corte nos primeiros 200; virou Dialog
de tela cheia com a lista rolando na altura
inteira, mantendo busca, selecionar todos, selecao
em lote, botao i e Fechar. Corte de 200 removido
(LazyColumn so monta o visivel) e aviso saiu.
Manga ja era tela cheia (MigrationListScreen),
conferido. Doc novo
INKVERSE-MIGRAR-TELA-CHEIA-264.md, NOVIDADES
anotado pt+en. Sem migracao.

## INKVERSE pacote 265

Pagina toda oculta carrega a proxima sozinha,
pedido dele de 2027-01-01 com print da MissAV
("Era pra mostra as que nao coloquei na
biblioteca"). Fonte de anime (Popular, Recentes e
busca) busca paginas seguintes enquanto tudo
estiver salvo, teto de 10 paginas seguidas, aviso
com Mostrar/Carregar mais so se nao achar nada ou
bater no teto. Busca global, Feed e busca unica
de anime pelo ajudante buscarAnimesAteVisivel,
mesmo teto; busca unica de manga com o mesmo
laco. Fonte de manga: ocultar dentro do
BaseSourcePagingSource buscando paginas seguintes
no mesmo carregamento, teto de 10, e espera em
vez de tela vazia enquanto a proxima carrega.
Opcao e padrao intactos. Doc novo
INKVERSE-OCULTOS-CARREGA-PROXIMA-265.md,
NOVIDADES anotado pt+en, texto novo nos tres
idiomas. Sem migracao.

## INKVERSE pacote 266

Voltar dos detalhes nao reinicia a fonte aberta,
relato dele de 2027-01-01 ("quando volto dps que
clicei ele reiniciar e preciso colocar o filtro
de novo"). Causa: a tela da fonte de anime
guardava listagem, busca, filtros, animes e
pagina em remember local, descartado ao abrir os
detalhes. Correcao: estado num AnimeFonteEstado
segurado por ViewModel da entrada de navegacao,
igual ao manga (BrowseSourceViewModel ja
sobrevivia, conferido), cargas no viewModelScope
sem cancelar ao sair da tela. Voltar mantem
busca, filtros, paginas carregadas e rolagem;
sair da fonte descarta. Busca global de anime e
busca unica com o mesmo padrao registradas pra
proxima leva. Doc novo
INKVERSE-FONTE-MANTEM-FILTRO-266.md, NOVIDADES
anotado pt+en. Sem texto novo, sem migracao.

## INKVERSE pacote 267

Plano completo de atualizacoes 2027 (PDF dele
de 2027-01-01) registrado e conferido item a
item: WorkManager ja corrigido no 260, seguranca
na Etapa 11 (243-247), interface/biblioteca nos
pacotes 156-239, desempenho no 207 e QA no 240
— o que ja existe nao se refaz. Conflito
registrado e nao executado: cores dinamicas
brigariam com a identidade roxo/ciano e o preto
absoluto dele. Decisoes dele por cima do
documento: conta agora pra destravar a
Comunidade, Etapa 6 dispensada, sem Play Store,
sem fonte embutida/scraping/tela falsa, chave
privada nunca no app. Fila do que falta de
verdade, na ordem do PDF: estado da atualizacao
automatica e backoff, origem/assinatura no
dialogo de extensao nao confiavel, busca global
de anime e busca unica mantendo estado (classe
do 266), auditoria de acessibilidade, medicoes
antes/depois e validacao no aparelho pelo
checklist. Doc novo
INKVERSE-PLANO-2027-267.md. Sem codigo, sem
texto novo, sem NOVIDADES, sem migracao.

## INKVERSE pacote 268
- Conta INKVERSE aceita a chave Publishable nova
  do Supabase (sb_publishable_) alem da anon
  antiga, recusa Secret/service_role com motivo
  na tela e o dialogo de URL/chave explica
  quando o OK esta cinza.

## INKVERSE pacote 269
- Fonte nao fica carregando infinitamente: prazo
  de 90s em todo carregamento de fonte do manga
  (fonte aberta, busca global, detalhes/capitulos,
  descoberta do Inicio), igual ao anime, virando
  erro com tentar de novo; paginacao dos dois
  lados para quando a fonte repete a pagina ou
  devolve vazia com proxima pagina.

## INKVERSE pacote 270
- Pular no player nao trava: todo seek (toque
  duplo, setas, +85s, barra, capitulos, pular
  abertura, busca horizontal, midia) passa por
  um caminho so, fora da thread da tela, com
  toques seguidos juntados num destino, posicao
  e carregando na hora, prazo de 15s e volta pro
  ponto de antes se o destino nao carregar;
  salvamento durante o pulo grava a posicao de
  antes; stream/HLS ganha cache maior no MPV.

## INKVERSE pacote 271
- Velocidade, primeira fatia: Biblioteca de
  Animes nao rele ~94 mil linhas ao voltar pra
  tela quando nada mudou (carimbo agregado
  barato antes da leitura); catalogo de
  extensoes de anime le as lojas em paralelo,
  instaladas e assinaturas numa passada so do
  PackageManager; Inicio decodifica o avatar reduzido
  pro tamanho de exibicao e memoriza as
  derivacoes de novidades/recentes.

## INKVERSE pacote 272
- Torrent conforme a memoria do aparelho e com
  envio limitado, do arquivo dele de outra
  ferramenta conferido e adaptado: cache do
  motor e do MPV 64/128/256 MB pela RAM (antes
  256 fixo do pacote 251), envio 64 KB/s em
  rede medida e 1024 KB/s fora dela (baixar sem
  teto), reaplicacao ao trocar de rede so sem
  torrent ativo, checagem com cliente rapido e
  leitura de rede/memoria com falha macia.

## INKVERSE pacote 273
- Criar conta nao para no erro cru de DNS:
  URL do projeto normalizada ao salvar e ao
  usar (aspas da colagem fora, sem esquema
  ganha https, caminho fora, link do painel
  vira o endereco do projeto), validacao de
  host de verdade, endereco salvo visivel na
  tela da conta com previa no dialogo, nova
  tentativa com DNS seguro quando o DNS do
  aparelho nao resolve e erro em portugues
  dizendo o que conferir.

## INKVERSE pacote 274
- Correcao de compilacao do Montar de
  2027-01-01: cria a classe LeituraLoja que o
  pacote 271 usava mas nao criou (a guarda da
  criacao colidiu com o uso e pulou em
  silencio). Sem mudanca de comportamento.

## INKVERSE pacote 275
- Navegar de anime igual ao print dele e ao
  lado manga: sem busca duplicada no topo da
  aba Fontes, campo de pesquisa de fonte
  salva em pilula com botao 18+ da mesma
  altura, titulos de secao pelo idioma,
  toque longo com Fixar/Desativar e, no
  layout principal, cartao neon com Recentes
  em pilula, alfinete em circulo e cartao
  Fontes Disponiveis com a contagem.

## INKVERSE pacote 276
- Busca global de anime e busca unica no
  formato da busca de manga (prints dele):
  barra de pesquisa do manga no topo, linha
  de progresso prontas/total com Cancelar,
  chips Fixado/Todas/Ha resultados logo
  abaixo com divisor, grupo da fonte com
  seta, carregando no centro e erro com
  icone. Erro do lado manga da busca unica
  nao sai mais cru em ingles: mesma mensagem
  em portugues do lado anime. Estado das
  duas buscas segurado pelo ViewModel da
  entrada (padrao 266): voltar dos detalhes
  mantem busca, filtros, resultados e
  posicao.

## INKVERSE pacote 277
- Primeira fatia do Yugen (zip dele de
  2027-01-01, GPLv3, so comportamento):
  progresso do tracker de anime nunca anda
  pra tras na sincronizacao automatica.
  Desmarcar episodio nao baixa mais o
  progresso no AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl; manda o maior
  entre local e conta, igual ao manga.
  Editor manual continua mandando o valor
  escolhido. Fila do Yugen registrada no
  doc INKVERSE-YUGEN-PROGRESSO-TRACKER-277.

## INKVERSE pacote 278
- Primeira fatia do Zangetsu (zip dele de
  2027-01-01, GPL-3.0, so comportamento):
  busca por voz na barra de pesquisa
  compartilhada, valendo na biblioteca,
  historico, fonte aberta, busca global e
  busca unica, manga e anime. Usa o
  reconhecimento do proprio Android, sem
  permissao nova; sem reconhecimento no
  aparelho, falha macia. Icone mic novo na
  colecao rounded. Fila do Zangetsu
  registrada no doc
  INKVERSE-ZANGETSU-BUSCA-VOZ-278.

## INKVERSE pacote 279
- Primeira fatia dos zips Shinyomi (GPLv3,
  app de computador) e NyanTV (AGPLv3,
  Android TV) conferidos contra o app: quase
  tudo ja existia; TV e nuvem seguem adiados
  por ele. Entra a ideia dos tempos de pular
  offline do NyanTV, com codigo proprio: os
  intervalos de abertura/encerramento do
  AniSkip ficam guardados no aparelho por
  anime/episodio/duracao e valem sem rede,
  atualizando quando a rede responde.

## INKVERSE pacote 280
- Primeira fatia dos zips OtakuWorld (Apache
  2.0), NHApp (sem licenca) e AniHyou (GPLv3)
  conferidos contra o app: quase tudo ja
  existia; fonte embutida, TV e cor dinamica
  ficam fora/adiados. Entra a ideia da previa
  ao vivo da legenda do OtakuWorld, com
  codigo proprio: Configuracoes -> Player
  mostra a legenda sobre fundo escuro mudando
  na hora com tamanho, cor, borda, fundo,
  fonte e posicao, lendo as mesmas
  instancias de preferencia das opcoes.
  Fila das tres referencias no doc.

## INKVERSE pacote 281
- Primeira fatia do zip anikku-master.zip
  conferido contra o app: Anikku e player
  de anime baseado no Aniyomi, licenca
  GPLv3 (corrige o registro Apache 2.0 de
  2026-12-27), so comportamento com codigo
  proprio. Quase tudo ja existia; TV, cor
  pela capa e nuvem seguem fora/adiados.
  Entra o filtro de tracking dele, que e
  tambem paridade com o manga: Biblioteca
  de animes filtra por "Com tracker
  vinculado" em tres estados, lendo os
  vinculos ja guardados no aparelho.

## INKVERSE pacote 282
- Primeira fatia do link do AniZen
  conferido contra o app: referencia
  principal de anime desde 2026-12-27,
  licenca Apache 2.0, adaptar com credito.
  Quase tudo ja existia; cor pela capa e
  assistente de IA seguem fora/adiados.
  Entra a interpolacao de movimento dele:
  opcao desligada por padrao em
  Configuracoes -> Player, modos
  oversample/mitchell/catmull-rom, valendo
  na proxima abertura do episodio.

## INKVERSE pacote 283
- Registro da conferencia do link do Anikku
  (github.com/komikku-app/anikku) mandado em
  2027-01-01: e o mesmo Anikku do zip
  conferido no pacote 281, sem nada novo.
  Licenca GPLv3, so comportamento com codigo
  proprio. Sem codigo novo; a fila do Anikku
  segue no doc do 281. Este registro destrava
  o gate do pacote 284, que abortou sem
  escrever por falta desta secao.

## INKVERSE pacote 284
- Primeira fatia do link do Animetail
  conferido contra o app: player e leitor
  baseado no Mihon/Aniyomi, licenca
  Apache 2.0, adaptar com credito. Quase
  tudo ja existia; TV e cor dinamica seguem
  fora/adiados. Entra a ideia do changelog
  atual dele, que e tambem paridade com o
  manga: na atualizacao da Biblioteca de
  animes, as fontes com mais animes da
  pagina comecam primeiro, pra maior nao
  segurar a rodada inteira no fim.

## INKVERSE pacote 285
- Primeira fatia do link do Animiru
  conferido contra o app: fork do
  Mihon/Aniyomi, licenca GPLv3, so
  comportamento com codigo proprio. Quase
  tudo ja existia; nuvem e TV seguem
  adiados. Entra a opcao dele de nao
  mostrar o video sobre o recorte da
  tela: "Evitar recorte da camera" em
  Configuracoes -> Player, desligada por
  padrao; ligada, a janela do player fica
  fora da area do recorte (pode criar
  tarja preta).

## INKVERSE pacote 286
- Primeira fatia do Aniyomi (Apache 2.0,
  referencia desde 2026-12-28) conferido no
  estado atual v0.18.2.1: torrent, previa,
  hosters/temporadas e servidor HTTP da fonte
  ja existiam; extensions-lib v17 e entradas
  relacionadas ficam na fila, conferidas
  contra as lojas reais antes de mexer. Entra
  o escurecer alem do minimo (brilho negativo
  do Aniyomi, codigo proprio): o gesto de
  brilho desce ate -70% com camada preta sobre
  o video, controles legiveis por cima e o
  valor lembrado guarda o escurecimento.

## INKVERSE pacote 287
- Primeira fatia do AnymeX (MIT) conferido:
  trackers em todos os vinculados, continuar
  assistindo, elenco/trailer/ordem, downloads
  e calendario ja existiam; fonte propria e
  presenca no Discord ficam na fila. Entra a
  secao de aberturas e encerramentos nos
  detalhes do anime (musica, artista e
  episodios, tocar abre o video), casando no
  AniList igual ao elenco e buscando na base
  publica do AnimeThemes, com cache no
  aparelho e falha macia.

## INKVERSE pacote 288
- Primeira fatia do editotsu (link dele de
  2027-01-01; fork do Dantotsu, licenca UPL
  baseada na GPLv3: so comportamento,
  codigo proprio). Quase tudo ja existia:
  layouts, Inicio e menu configuraveis,
  player MPV com legenda e pular abertura,
  trackers, calendario e widgets. Entra a
  forma da capa escolhivel: Configuracoes
  -> Aparencia -> Layout do app ganha Forma
  da capa (do layout, reta, suave, redonda),
  valendo na hora em manga e anime pelo
  canto unico das capas; padrao continua o
  canto de cada layout e a previa do
  seletor mostra o canto proprio dele.
  Fila do editotsu no doc.

## INKVERSE pacote 289
- Primeira fatia do link do Foxlations
  conferido contra o app: leitor Flutter
  de manga/novel/video com fontes
  cadastradas, licenca Apache 2.0,
  adaptar com credito. Quase tudo ja
  existia; traducao por IA segue na
  Etapa 3 atras da conta. Entra a
  contagem ao vivo dele no botao Pular
  abertura/encerramento: com tempo
  conhecido, o rotulo mostra os segundos
  que faltam pro fim do trecho.

## INKVERSE pacote 290
- Registro da conferencia do Hikari
  (github.com/codegeasse1/hikari) mandado em
  2027-01-01: combina em parte, um app so com
  varios ecossistemas de fonte cadastrada,
  mas plugins Stremio/Nuvio/CloudStream ja
  estao na fila do Zangetsu (278). Licenca
  GPLv3, so comportamento com codigo proprio;
  o player Media3 dele nao entra, o MPV fica.
  Sem codigo novo; fila registrada no doc.
  Este registro destrava o gate do pacote
  291, igual o 283 destravou o 284.

## INKVERSE pacote 291
- Primeira fatia do Kiroku (fork do
  Dantotsu, licenca UPL/GPLv3: so
  comportamento, codigo proprio) conferido
  contra o app: fontes cadastradas, trackers
  sem andar pra tras, pular offline e toque
  direto na maior qualidade ja existiam;
  presenca no Discord e desfoque visual ficam
  na fila. Entra o carregamento progressivo
  de servidores: na folha de baixar, cada
  servidor aparece assim que responde, do
  mais rapido pro mais lento, com aviso de
  que o resto continua buscando, sem esperar
  o servidor pior. O toque direto continua
  esperando todos pra maior qualidade (259).

## INKVERSE pacote 292
- Primeira fatia do link do Kitsu X conferido
  contra o app: continuacao do Aniyomi com
  visual proprio, licenca Apache 2.0, adaptar
  com credito. Quase tudo ja existia. Entra o
  filtro por genero do Descobrir dele na
  fileira de animes da temporada/recomendados
  do Inicio: chips Todos + generos da lista
  filtram na hora, sem buscar de novo, com a
  posicao do ranking original mantida.

## INKVERSE pacote 293
- Link do Kototoro conferido contra o app:
  manga, novel e video num so, OCR local,
  DLNA e espacos, licenca Apache 2.0, adaptar
  com credito. Quase tudo ja existia,
  inclusive o layout Kototoro confirmado no
  aparelho. Entra o suporte a teclas do
  player: espaco, play/pause, centro do
  direcional e botao A pausam e retomam;
  setas, L1/R1 e voltar/avancar pulam
  10 segundos, pelas mesmas funcoes da tela.

## INKVERSE pacote 294
- Primeira fatia do link do Moku conferido
  contra o app: leitor de computador
  (Tauri) de manga/novel/anime com fontes
  cadastradas, licenca Apache 2.0, adaptar
  com credito. Quase tudo ja existia;
  sincronizar pela rede de casa e o backup
  na nuvem adiado. Entra a automacao por
  obra dele: nos detalhes do anime, baixar
  automaticamente os proximos 3 episodios
  so daquele anime, mesmo com o automatico
  geral desligado, nascendo desligado.

## INKVERSE pacote 295
- Primeira fatia do link do Nekoyomi
  conferido contra o app: player de anime
  e leitor de manga baseado no Aniyomi,
  licenca Apache 2.0, adaptar com credito.
  Quase tudo ja existia. Entra o destaque
  dele de ordenar por vezes lido e
  assistido: Biblioteca de mangas ganha
  "Contagem de lidos" e a de animes ganha
  "Contagem de assistidos", com contagens
  que as consultas ja trazem.

## INKVERSE pacote 296
- Relato do Jefferson: pesquisar fonte pra
  instalar so achava a que ele ja tinha, e
  a folha Filtrar nao mostrava as fontes
  de cada idioma nem todos os idiomas.
  Causa no anime: copias de mesmo nome e
  idioma de outra loja eram descartadas
  ao montar o catalogo quando uma ja
  estava instalada. Agora a busca usa o
  catalogo inteiro por pacote; catalogo
  que nao carregou ganha aviso fixo com
  Tentar de novo nos dois lados; a folha
  Filtrar lista todo idioma das lojas
  cadastradas com contagem e expansivel
  mostrando as fontes do idioma,
  instaladas marcadas.

## INKVERSE pacote 297
- Busca na fonte sem resultados nao e erro:
  fonte que sinaliza "sem resultados" por
  excecao (ex.: "No more results found")
  agora vira estado vazio claro nos dois
  lados (tela da fonte, busca global e busca
  unica de anime; fonte aberta de manga),
  sem detalhe tecnico cru. A busca tenta
  variantes do texto (sem acento, hifen
  virando espaco, tudo junto) e uma vez sem
  os filtros padrao da fonte antes de
  desistir. Erro de verdade continua erro
  com tentar de novo.

## INKVERSE pacote 298
- Prints de outro app (2027-01-01): servidor
  preferido por fonte na engrenagem da fonte, com
  os servidores que a fonte ja mostrou; a
  preferencia manda no toque direto e na escolha
  automatica, sem preferencia continua a maior
  qualidade (259). Organizacao: trackers extras
  do torrent saem do Player interno pro grupo
  proprio Torrent, mesma chave e mesmo valor.
  Resto dos prints e da organizacao na fila do
  roteiro.

## INKVERSE pacote 299
- Pedido do Jefferson: atualizacao automatica
  funcionando pra manga e anime, e backup
  tambem. Ao abrir o app, os tres agendamentos
  sao garantidos sem reiniciar o relogio;
  rodada atrasada entra na hora; worker de
  anime em primeiro plano igual ao manga;
  tela explica notificacao e bateria. Nada
  liga sozinho.

## INKVERSE pacote 300
- Pergunta do Jefferson: o backup funciona no
  Mihon e no AniZen? Manga ja ia nos campos
  padrao e restaura no Mihon; o anime so ia
  nos campos proprios e sumia no AniZen.
  Agora o anime tambem e escrito espelhado
  nos campos 501/502/505 do AniZen/Aniyomi.
  Restaurando aqui, o formato proprio manda
  e o espelho e ignorado, sem duplicar.

## INKVERSE pacote 301
- Print do Jefferson: detalhes com titulo so
  "Anime", capa vazia e autor desconhecido
  em fonte que nao preenche os detalhes.
  A tela trocava o anime da lista pelo objeto
  cru da fonte e o banco gravava o vazio por
  cima do nome salvo. Agora os detalhes sao
  mesclados com o que ja se sabia (nome do
  episodio/sinopse como reserva) e o upsert
  nunca apaga nome/capa/autor/estado salvos
  por vazio/generico, igual ao manga.

## INKVERSE pacote 302
- Play de torrent demorando minutos com
  internet rapida. Adicionar/consultar
  usavam o cliente longo (uma chamada podia
  segurar a tela por minutos sem progresso),
  preload era 10% de ate 256 MB antes do
  primeiro quadro e o envio era limitado
  mesmo no Wi-Fi. Agora adicionar tem prazo
  curto e a espera segue pelo hash do magnet
  com fontes/velocidade na tela, consultas
  sao rapidas, preload e 2%, conexoes 100,
  busca de fontes ligada, envio sem teto no
  Wi-Fi e o MPV comeca sem encher o cache.
  Sem trocar o motor: nao precisa de outro
  servidor torrent.

## INKVERSE pacote 303
- Correcao do Montar de 2027-01-01 16:43,
  que parou compilando com 2 erros: escape
  ilegal barra-ponto no Regex do pacote 301
  (AnimeExtensionLoader) e leitura de
  LocalAppLayout.current dentro do escopo
  da LazyColumn (AnimeFontesTab, pacote
  275). Barra dobrada no Regex e leitura
  do layout movida pro corpo da tela.
  Varredura da leva 276-302 pelo mesmo
  tipo nao achou outro caso no modulo app.

## INKVERSE pacote 304
- Busca unica so no lado do chip: print dele
  de 2027-01-01 17:12 com progresso 41/559
  pesquisando anime. Fonte nao instalada
  nao entrava (manga das extensoes
  carregadas, anime dos pacotes instalados;
  catalogo do 296 ficou na aba Extensoes);
  as 559 eram manga + anime somados, porque
  a busca consultava os dois lados sempre e
  o chip so escondia grupo. Agora consulta
  e conta so o lado escolhido (Todos = os
  dois), trocar o chip refaz a busca e o
  total inicial e o do lado.

## INKVERSE pacote 305
- Traducao automatica da Biblioteca, pedido
  dele de 2027-01-01 17:14 ("so tem em
  outras coisas"). Ja existia o tradutor
  do pacote 24 chamado nos itens dos dois
  lados, mas cada item pedia sozinho ao
  aparecer e rolando o pedido era cancelado
  ao sair da tela; categoria, genero e
  grupo nao traduziam. Agora os primeiros
  160 titulos da categoria/lista filtrada
  traduzem em lote em segundo plano pelo
  mesmo traduzirVarios/cache/interruptor
  (sem traducao nem configuracao nova),
  categoria/genero/grupo pelo mesmo
  textoTraduzido e titulo original como
  descricao acessivel do traduzido.

## INKVERSE pacote 306
- Episodio sem servidor com motivo e saida:
  prints dele de 2027-01-01 17:16 (Jav
  Guru buscando, JavGG folha sem servidor
  sem motivo nem caminho manual). Servidor
  preferido (298) e qualidade preferida
  (54) so ordenam, nao filtram; prazo ja
  existia (chamarFonte 90s, paralelo). O
  erro de cada servidor era engolido em
  silencio e video sem link tocavel
  contava como encontrado. Agora a busca
  devolve o motivo em portugues, so video
  tocavel entra, fonte que respondeu vazia
  tenta de novo uma vez sozinha e a folha
  oferece Tentar de novo, Abrir na
  WebView e Procurar em outra fonte
  (texto novo nos tres idiomas).

## INKVERSE pacote 307
- Conta, projeto inexistente no DNS: print
  dele de 2027-01-01 17:18, Criar conta
  com "Nao achei o endereco do projeto"
  cortado. Codigo conferido: URL
  normalizada ao usar (273), DNS seguro
  tentado, erro de verdade. Fora do app,
  o host responde NXDOMAIN no DNS publico
  da Cloudflare e do Google (A, AAAA e
  CNAME): endereco nao existe - URL
  diferente da do painel, projeto pausado
  no FREE ou apagado; quem resolve e o
  painel do Supabase. Agora o app
  consulta o DNS publico (so o host, sem
  chave nem dado pessoal) e diz isso em
  portugues, com o erro inteiro dentro do
  dialogo (texto novo nos tres idiomas).

## INKVERSE pacote 308
- Conta, tabelas e primeira sincronizacao
  (Etapa 2): ele confirmou em 2027-01-01
  17:28 a conta conectada e autorizou o
  proximo passo. SQL entregue ao dono pra
  colar no painel do Supabase cria
  ink_perfis, ink_preferencias e
  ink_progresso com RLS (cada conta so as
  linhas dela; anon nada). App ganha
  Sincronizacao na tela da conta: grava o
  perfil dele e le de volta, so o dele,
  sessao + Publishable key ja salvas;
  nada da biblioteca sobe; sem conta o
  app segue local. Tabela ausente vira
  mensagem em portugues (texto novo nos
  tres idiomas). Proximas fatias:
  preferencias, listas, progresso em
  lotes, perfil editavel, Comunidade.

## INKVERSE pacote 309
- Traducoes que faltavam em portugues,
  achadas lendo o zip que ele mandou em
  2027-01-01 17:33: o zip era foto do
  main no 305, atras do 306 (diferenca de
  8 arquivos, todos do 306), nada novo
  nele e nada subiu dele. No codigo
  atual, 46 textos da base sem traducao
  em pt-rBR e pt apareciam em ingles;
  traduzidos os 46 nos dois portugueses,
  sem mexer em codigo nem na base.
  Registrado: pt com outros 84 textos
  sem traducao que o pt-rBR ja tem.

## INKVERSE pacote 310
- Pesquisa nao some ao clicar e voltar,
  em tudo que e pesquisar (relato dele de
  2027-01-01 18:02, fonte na aba Animes).
  Causa: estado do Navegar de animes em
  remember local do BrowseTab, descartado
  ao abrir a fonte; mesmo remember local
  na busca da Biblioteca e do Historico
  de animes e na busca de anime do
  Migrar. Correcao no padrao 266/276:
  ViewModel da entrada segurando o
  estado; filtro de fonte do Migrar (um
  e em lote) com rememberSaveable; campo
  do Historico de manga abrindo com o
  texto que ja estava no ViewModel. Ja
  certos sem mudanca: fonte de anime
  (266), busca global/unica (276) e o
  manga em ViewModel (Biblioteca,
  Historico, Extensoes, global, fonte,
  Migrar).

## INKVERSE pacote 311
- Notificacao de progresso igual a do
  print que ele mandou em 2027-01-01
  18:30 (porcentagem, barra, titulos
  passando e Cancelar), na atualizacao
  da biblioteca e no backup. Manga ja
  tinha; entrou o titulo no texto
  fechado. Anime nao tinha notificacao
  de progresso: agora manual e
  automatica mostram, com Cancelar de
  verdade e sem vazar categoria
  protegida. Backup era so barra
  girando: agora porcentagem por etapa
  contando titulo a titulo nos mangas e
  nos animes, ultimas linhas passando e
  Cancelar no manual e no automatico
  sem apagar o agendamento; cancelar
  apaga o parcial e nao avisa erro. So
  os ultimos 5 titulos na memoria.
  Textos novos nos tres idiomas.

## INKVERSE pacote 312
- Conta, preferencias sincronizando (Etapa
  2): ele confirmou no aparelho em
  2027-01-01 19:19 o perfil sincronizado e
  autorizou as proximas fatias. A tabela
  ink_preferencias do 308 passa a guardar
  aparencia e personalizacao (tema, layout,
  forma da capa, densidade, texto, Inicio,
  menu, conteudo, recomendacoes), lista
  fechada sem URL, chave, sessao, login de
  tracker nem segredo; nada da biblioteca
  sobe. Conflito pelo instante maior por
  chave com foto local da ultima
  sincronizacao; primeira vez num aparelho,
  a conta vence o padrao. Sem SQL novo.
  Proximas: listas, progresso em lotes,
  perfil editavel, Comunidade.

## INKVERSE pacote 313
- Conta pronta pra todo mundo, sem colar
  nada: ele escolheu em 2027-01-01 19:22.
  O endereco do projeto INKVERSE vem no
  app (CONTA_URL_PADRAO) e a Publishable
  dele entra em CONTA_CHAVE_PUBLICA_PADRAO;
  quem instala so cria a conta com e-mail
  e senha. Valor salvo no aparelho manda
  por cima do padrao e apagar volta pro
  padrao, sem apagar sessao. Secret/
  service_role nunca no app. FALTA ele
  mandar a Publishable uma vez: a
  constante nasce vazia e marcada, e ate
  la aparelho novo segue nao configurado.
  Contas de todo mundo ficam no projeto
  dele, no limite do plano gratuito.

## INKVERSE pacote 314
- Conta e sincronizacao retiradas do app:
  ele decidiu em 2027-01-01 19:27, depois
  de saber do custo do plano. Sai a tela
  Conta INKVERSE inteira (criar conta,
  entrar, Sincronizacao, URL do projeto e
  chave publica), a entrada no menu e na
  busca de Configuracoes, a navegacao, a
  injecao das preferencias da conta, os
  arquivos de dominio da conta e os
  textos ink_conta_* nos tres idiomas.
  Fica o rotulo Conta da barra inferior,
  nome da aba Mais nos layouts. O app
  continua inteiro sem conta. Nada foi
  apagado do aparelho nem do painel do
  Supabase: tabelas e conta dele continuam
  la, sem uso. Comunidade e Inkverse AI
  ficam sem a base da conta ate ele
  decidir de novo; nao cobrar.

## INKVERSE pacote 315
- Comunidade pelo Discord, sem conta no
  app: ele escolheu em 2027-01-01 19:28,
  depois de tirar a conta (314). Entra a
  entrada Comunidade no fim da tela Mais,
  com o icone do Discord. O convite
  permanente ainda nao foi enviado: o
  lugar do link e a constante
  URL_COMUNIDADE_DISCORD, nascendo vazia;
  sem link, a entrada diz que abre em
  breve, sem quebrar. Quando ele mandar,
  um pacote de uma linha preenche, e o
  mesmo link entra no Miyomi e no README.
  O Discord do Mihon que ja existia ficou
  como estava. Textos novos nos tres
  idiomas.

## INKVERSE pacote 316
- Tela Torrent completa, primeira fatia da
  fila do 298: o grupo Torrent em
  Configuracoes -> Player ganhou motor
  ligado/desligado (padrao ligado;
  desligado para o motor e o player diz o
  motivo), porta (vazia = automatica,
  fixa 1024-65535 validada) e proxy
  Nenhum/Completo com endereco socks5 ou
  http validado, junto dos trackers
  extras. Conferido na biblioteca real do
  motor: API com start/stop e ajustes com
  PeersListenPort e ProxyURL; proxy
  separado tracker/peers o motor nao tem,
  fica na fila sem botao morto. Porta e
  proxy reaplicam sem torrent tocando.
  Textos novos nos tres idiomas.

## INKVERSE pacote 317
- Banner do Inicio em resolucao mais alta:
  a temporada do AniList pedia so a capa
  media (large) pro heroi de tela cheia
  dos layouts de streaming. Agora pede a
  maior (extraLarge, large de reserva) e
  a imagem larga (bannerImage), usada
  nos cartoes paisagem; cache antigo sem
  a capa maior busca de novo, com o
  antigo de reserva. Heroi e cartoes
  pedem ao Coil com tamanho de tela e
  precisao exata, so o banner pede
  grande, com cache. Limite honesto: a
  maior capa do AniList ainda e menor
  que a tela cheia, melhora sem virar
  Full HD de verdade; fonte pequena
  continua pequena. Banner Em alta do
  layout INKVERSE ja decodifica no
  tamanho do cartao e nao muda.

## INKVERSE pacote 318
- Ocultar titulos da biblioteca sem mentir:
  o teto de 10 paginas do pacote 265 fazia
  a fonte parar no meio e avisar que todos
  ja estavam na biblioteca sem conferir o
  resto (print dele: depois do Mostrar,
  titulo sem selo na grade). Sem teto na
  fonte de anime, Feed, busca global, busca
  unica e fonte de manga: procura ate achar
  titulo de fora ou a fonte acabar, pagina
  repetida/vazia para (269). Aviso de todos
  ocultos so no fim, com contagem, texto
  novo nos tres idiomas; enquanto procura,
  diz que esta procurando. Consulta segue
  fonte+url favorito, igual nos dois lados.

## INKVERSE pacote 319
- Fonte de anime carrega o resto: print dele
  da MissAV com um titulo so na grade. Nao era
  o teto do ocultar (318 so procura com zero
  visivel): com poucos visiveis a grade nao
  enche e o gatilho de rolagem com
  distinctUntilChanged pedia uma pagina e
  bloqueava as seguintes, sem erro nem aviso.
  Gatilho da grade e da lista sem distinct,
  reiniciando a cada pagina/visiveis, sem
  repetir com erro de paginacao aberto;
  pagina repetida/vazia para (269). Poucos
  visiveis ganham Carregar mais e o fim da
  fonte diz que a lista acabou, com Atualizar,
  texto novo nos tres idiomas. Manga ja
  pagina pelo Paging e nao muda.

## INKVERSE pacote 320
- Play comecando mais rapido: toque direto
  demorava uns 40s porque esperava todos os
  servidores responderem (prazo de 90s por
  chamada) pra entrar na maior qualidade, e
  os videos de um servidor resolviam em fila.
  Janela curta de decisao mirando uns 10s:
  preferido ou 1080p entra na hora, outro
  tocavel espera ate 2,5s por um melhor com
  teto de 8s e entra no melhor que respondeu,
  cancelando o resto. Videos do mesmo servidor
  em paralelo; carregando diz buscando, fonte
  demorando ou servidor respondeu, textos
  novos nos tres idiomas. Folha HQ, posicao e
  baixar nao mudam. Fonte que nao responde
  continua dependendo dela e da internet.

## INKVERSE pacote 321
- Contador de coisas novas na barra de baixo:
  o selo contava so capitulo novo de manga
  nao visto e so na aba Atualizacoes;
  episodio novo tinha selo so no chip do
  Historico, somando no fim da atualizacao,
  e layout sem aba Atualizacoes nao mostrava
  contador. Agora soma os dois lados nao
  vistos, respeitando o interruptor de
  mostrar a contagem, em Atualizacoes ou no
  Historico conforme a barra, sem duplicar,
  exato ate 999 e 999+ depois. Episodio novo
  soma na hora com trava; protegido e anonimo
  fora. Chip do manga ganha o mesmo selo.
  Dois numeros guardados, sem varrer a
  biblioteca. Texto novo nos tres idiomas.

## INKVERSE pacote 322
- Atualizacoes mostra e o numero some ao
  ver: tela de animes vazia com selo 68 na
  barra, porque o selo soma os dois lados
  (321), abrir a tela zerava so a parte de
  anime e os 68 eram capitulos de manga
  nao vistos, sem nada dizer isso. Agora
  tela vazia avisa quantos esperam no outro
  lado e o botao leva direto pras
  Atualizacoes dele, nos dois lados; filtro
  que esconde tudo ganha Mostrar todos nos
  dois lados; ver zera a parte do lado ao
  abrir e, no anime, ao terminar a
  atualizacao com a tela aberta; Limpar
  tudo zera o selo. Lista nao apaga, so o
  numero de nao vistos. Textos novos nos
  tres idiomas.

## INKVERSE pacote 323
- Atualizacao da biblioteca mais rapida:
  print dele com 3716 de 94960 animes. O
  manga ja andava com 5 fontes sem
  barreira e gravacao por diferenca; o
  anime tinha 3 fontes, barreira a cada
  pagina de 500, regravacao de todos os
  episodios de todo titulo sem transacao
  mesmo sem episodio novo, verificacao
  gravada nas preferencias a cada titulo
  e consulta de categorias por titulo.
  Agora anime anda com 5 fontes igual ao
  manga, um titulo por vez por fonte,
  pagina nova entra quando uma fonte
  libera, lista igual a salva nao regrava
  nada, gravacao em transacao unica,
  verificacao so pra titulo com intervalo
  e categorias protegidas carregadas uma
  vez. Cancelar, notificacao, contador e
  manual sem limite nao mudam.

## INKVERSE pacote 324
- Capa na atualizacao da biblioteca:
  print dele com cartoes sem capa na
  Biblioteca de animes atualizando. No
  anime a atualizacao pedia so episodios
  (fetchDetails = false) e titulo sem
  capa ficava sem capa pra sempre; no
  manga os detalhes ja vinham, mas a
  capa era descartada com a opcao de
  metadados desligada. Agora anime sem
  capa pede os detalhes junto e grava so
  a capa onde faltava, com nova tentativa
  so de episodios se os detalhes
  falharem, e manga sem capa aproveita a
  capa que ja veio. Quem ja tem capa nao
  busca nada a mais; capa personalizada
  nao e tocada. Consulta nova sem
  migracao.

## INKVERSE pacote 325
- Notificacao de progresso e aba
  Atualizacoes: prints dele com a
  notificacao de outro app na tela de
  bloqueio e a aba Atualizacoes de outro
  app. A notificacao do 311 existia, mas
  some em silencio sem a permissao de
  notificacao do Android, so pedida nas
  boas-vindas. Agora as Atualizacoes dos
  dois lados avisam com botao Ativar
  pedindo a permissao na hora ou abrindo
  as configuracoes do app, e a aba de
  animes mostra a ultima atualizacao da
  biblioteca no topo igual a de manga,
  com o horario gravado ao fim da
  rodada. Lista de hoje e baixar em cada
  item ja existiam; contador, aviso do
  outro lado e filtros nao mudam.

## INKVERSE pacote 326
- Kanji da abertura nas notificacoes de
  backup e atualizacao, pedido dele em
  2027-01-01. Antes: backup com icone
  antigo do Mihon e icone do app, manga
  com seta girando, anime com icone
  generico do Android sem icone grande.
  Agora os tres trabalhos mostram o kanji
  da splash: grande neon roxo/ciano
  recortado de ink_splash_uchu.png e
  pequeno em silhueta branca, porque o
  Android pinta o pequeno de uma cor so.
  Progresso e fim/erro, manual e
  automatico, dos dois lados; alerta de
  biblioteca grande nao muda.

## INKVERSE pacote 327
- Descobrir conteudo rapido: print dele
  no Inicio com Mushuko digitado, botao
  Buscar cinza e cartoes de espera. A
  busca consultava todas as fontes dos
  dois lados e so mostrava resultado
  depois que todas respondiam; manga sem
  limite de simultaneas com prazo de
  60s, anime 4 por vez com 90s. Agora o
  resultado parcial aparece a cada fonte
  que responde, com texto e barra de
  quantas responderam, no maximo 8 ao
  mesmo tempo, manga e anime
  intercalados, prazo de 20s por fonte
  nesta busca e teto de 30 por fonte de
  manga igual ao anime. Fonte lenta
  continua lenta e fica na busca global;
  os primeiros resultados nao esperam
  mais todas as fontes.

## INKVERSE pacote 328
- Correcao do Montar vermelho de
  2027-01-01: erro de codigo em
  AnimeHistorico.kt, context declarado
  duas vezes na mesma funcao (linhas
  167 e 192), a segunda vinda do pacote
  321 junto do selo de novos. Sai a
  segunda declaracao e o selo usa o
  context que ja existia. Nada muda na
  tela e nenhuma funcao sai. Lint e R8
  ainda nao rodaram atras do erro.

## INKVERSE pacote 329
- Torrent com menos travamentos, do
  arquivo de outra ferramenta que ele
  mandou em 2027-01-01 22:39, conferido
  contra o main: as quatro mudancas
  ainda nao existiam e o arquivo nao
  subiu como veio. Envio no Wi-Fi com
  teto de 512 KB/s (antes sem teto,
  pacote 302; dados moveis seguem em
  128), retomada depois de pausar
  esperando peca juntando 8s de video
  em vez de 2s, e cache do MPV no
  torrent com teto de 128 MiB e 32 MiB
  pra tras, igual ao stream comum.
  Torrent continua dependendo de fontes
  e da internet; 0 fontes e torrent
  morto.

## INKVERSE pacote 330
- Atualizacoes mostra manga e anime na
  mesma tela, pedido dele em 2027-01-01
  23:14 depois do print da tela de anime
  vazia com 89 capitulos no outro lado:
  era pra mostrar ali, sem outro lugar,
  igual ao manga. Lista junta agrupada
  por dia na tela de anime e secao de
  anime na tela de manga, selo em cada
  item, mesmo filtro, aviso de outro
  lado fora, ver zera os dois numeros.

## INKVERSE pacote 331
- Play Protect bloqueando a v0.7.6
  (print de 2027-01-01 23:14): o
  manifesto declarava UPDATE_PACKAGES_
  WITHOUT_USER_ACTION e o instalador
  de extensoes pedia USER_ACTION_NOT_
  REQUIRED. Permissao fora do
  manifesto, extensao sempre com
  confirmacao do Android, atualizacao
  propria pedindo a permissao de
  instalar so na hora com aviso em
  portugues e ClipData, e a tela da
  nova versao explicando o aviso do
  Play Protect (Mais detalhes >
  Instalar mesmo assim, sem desligar
  a protecao). REQUEST_INSTALL_
  PACKAGES continua: sem ela nao
  instala extensao nem atualizacao.

## INKVERSE pacote 332
- Kanji da notificacao sem fundo preto,
  pedido dele em 2027-01-01 com o print
  da notificacao atualizando. O pacote
  326 recortou o kanji da splash como
  imagem opaca; agora a mesma imagem, da
  mesma splash, tem fundo transparente,
  so o kanji e o anel com o brilho neon,
  conferido legivel sobre fundo escuro e
  claro. Icone pequeno segue a silhueta
  branca transparente. Backup e
  atualizacao dos dois lados; nenhum
  codigo muda, so as duas imagens.

## INKVERSE pacote 333
- Atualizacoes 100% igual ao AniZen, correcao
  dele em 2027-01-01 com o link do AniZen
  (LICENSE conferido: Apache 2.0, adaptado
  com credito). A tela de anime era desenho
  inventado; agora cabecalho com filtro,
  calendario e atualizar, filtro em dialogo,
  ultima atualizacao dentro da lista, dia sem
  contagem, item do AniZen agrupado por
  anime/manga com expandir, selecao no toque
  longo com menu embaixo, vazio igual e selo
  do lado como texto pequeno. Fora o
  cabecalho inventado Animes (n) do manga.
  Contador e zerar ao ver nao mudam.

## INKVERSE pacote 334
- Busca na fonte de anime igual ao AniZen,
  pedido dele em 2027-01-01 23:24 com prints
  da fonte aberta e da busca (LICENSE do
  AniZen conferido: Apache 2.0, adaptado com
  credito). O anime tinha campo proprio
  embaixo da barra com botao Buscar; agora usa
  o SearchToolbar igual ao manga/AniZen, com
  o campo Pesquisar trocando o titulo no topo,
  chips embaixo, resultado na mesma tela e
  grade de cartoes de carregamento igual ao
  print. Estado e busca nao mudam (310, 297,
  318 continuam).

## INKVERSE pacote 335
- Historico e Atualizacoes em abas separadas na
  barra, pedido dele em 2027-01-01 23:28 com
  print do Historico com selo 92 e quatro prints
  de como ele quer (Biblioteca, Atualizacoes,
  Historico, Navegar, Mais). Atualizacoes sai de
  dentro do Historico e vira aba propria depois
  da Biblioteca em todos os layouts, mantendo o
  Inicio na frente no layout principal; Historico
  volta a ser so historico e a aba Atualizacoes
  mostra a lista junta do pacote 330 igual ao
  AniZen (333) nos dois lados. Contador de novos
  mora na aba Atualizacoes e some ao abrir; no
  menu personalizavel as duas viram essenciais.

## INKVERSE pacote 336
- Correcao do Montar vermelho de
  2027-01-02: erro de codigo em
  AnimeAtualizacoes.kt, linhas 2367 e
  2538, fillMaxHeight usado nos itens
  do pacote 333 sem o import no
  arquivo. Entra o import que faltava.
  Nada muda na tela e nenhuma funcao
  sai. Varredura da leva 330-335 sem
  outro nome sem import; lint e R8
  ainda nao rodaram atras do erro.

## INKVERSE pacote 337
- Fonte de anime nao reinicia ao voltar
  pra ela, print dele de 2027-01-02 na
  tela Procurando titulos fora da sua
  biblioteca. O estado da fonte aberta
  (266) morava so no ViewModel da
  entrada: sair descartava tudo e
  reabrir comecava da pagina 1,
  revarrendo as paginas ja adicionadas
  na procura por titulo fora da
  biblioteca (265/318). Estado guardado
  por fonte fora da entrada (ultimas
  fontes, so em memoria): reabrir
  continua listagem, busca, filtros,
  paginas e rolagem, e a procura retoma
  da pagina carregada. Pedido de busca
  ou Recentes diferente comeca listagem
  nova. Manga fica como esta (Pager do
  BrowseSourceViewModel preso ao escopo
  dele).

## INKVERSE pacote 338
- Procurar a versao nova sem dar HTTP
  error 403, print dele de 2027-01-02 na
  tela Sobre. A procura usava so a API do
  GitHub, que sem conta aceita 60
  consultas por hora por endereco de
  rede; na rede movel o endereco e
  compartilhado, o limite estoura e volta
  403. Consulta com os cabecalhos que o
  GitHub pede e, no 403/429, rota sem
  API: redirecionamento de
  releases/latest diz a versao, a lista
  de arquivos da release traz nome,
  tamanho, data e SHA-256, e as notas
  vem do NOVIDADES.md da propria versao.
  Origem/canal/data/tamanho/SHA-256
  mostrados antes de baixar, download so
  depois de aceitar, integridade e mesma
  assinatura conferidas, sem token no
  app. Se as duas rotas falharem, aviso
  em portugues com o limite e os minutos
  pra liberar.

## INKVERSE pacote 339
- Navegar igual ao AniZen, primeira fatia
  do pedido dele de 2027-01-02 de usar
  tudo do AniZen, de preferencia o mesmo
  Navegar. AniZen 1.2.1 conferido no
  repositorio, Apache 2.0 com credito.
  Feed vira aba propria do Navegar de
  animes, entre Fontes e Extensoes, na
  ordem dele, reusando o Feed de buscas
  salvas que ja existia escondido atras
  de icone; segurar a fonte ganha Salvar
  no Feed, sem duplicar. Lado manga sem
  Feed de buscas salvas fica como esta.
  Fila do resto da varredura registrada
  no doc INKVERSE-ANIZEN-TUDO-339 e no
  ROTEIRO.

## INKVERSE pacote 340
- Capas das fontes carregando mais rapido
  e com menos falhas, print dele de
  2027-01-02 com a grade da fonte sem
  capa nenhuma. AniZen conferido no
  repositorio, Apache 2.0 com credito: la
  a capa de anime baixa com cliente e
  cabecalhos da fonte e cache em disco de
  500 MB; aqui o manga ja fazia e o anime
  passava a URL crua pro Coil. Capa de
  anime da fonte vira modelo proprio
  reusando o buscador do manga (cliente,
  cabecalhos, cache, pedidos iguais
  juntos) na fonte aberta, busca global,
  Feed e busca unificada; manga da busca
  unificada usa o modelo de capa dele.
  Buscador ganha nova tentativa em falha
  passageira e resolve endereco relativo
  e sem protocolo dos dois lados. Cache
  de imagem de 500 MB aquecido na
  abertura, igual ao AniZen.

## INKVERSE pacote 341
- Atualizacao de animes achando os novos
  e barra de baixo cabendo, print dele
  de 2027-01-02 com 12054 de 96618 e 0
  novo(s). Causa: anime adicionado em
  lote entra sem episodio salvo e a fila
  ordenava pela data do episodio mais
  novo, jogando quem nao tinha episodio
  pro fim da biblioteca; quando chegava,
  a primeira sincronizacao era so base e
  contava 0. Fila fotografada em ids no
  comeco, quem nunca foi verificado
  primeiro; primeira sincronizacao conta
  o episodio mais novo, 1 por anime;
  lista recarrega durante a rodada;
  verificado sem mudanca marca a data.
  Barra com 6 abas encolhe margem, icone
  e rotulo e usa rotulo curto, sem tirar
  aba nem sobrepor vizinho. AniZen
  conferido, Apache 2.0 com credito.

## INKVERSE pacote 342
- Tela da fonte sem piscar e contagem
  de adicionar em lote certa, video
  dele de 2027-01-02 na MissAV:
  selecionar 660 dizia 14 adicionados
  e 646 ja na biblioteca. Causas: o
  selecionar tudo pegava tambem os
  ocultos ja salvos acumulados pela
  procura, que ele nem via; e titulo
  de pagina nova aparecia na grade
  antes de a consulta da biblioteca
  voltar e sumia depois, trocando a
  grade pela tela de procura pagina a
  pagina. Consulta devolve as urls
  conferidas, so consulta as pendentes
  e atualiza de uma vez; visivel so
  depois de conferido; procura espera
  conferir a pagina; selecionar tudo
  e inverter so nos visiveis, igual
  ao AniZen (Apache 2.0 com credito).

## INKVERSE pacote 343
- Contador da selecao so com os novos,
  print dele de 2027-01-02 com 418
  selecionados e o botao prometendo
  adicionar os 418: a pessoa vai
  achar que adicionou tudo sem ter
  adicionado. Ele pediu so quantos
  vao ser adicionados de verdade, sem
  dizer quantos ja estao salvos, e
  lembrou que no AniZen nao tem isso
  (conferido: botao sem numero e aviso
  sem contar ja salvos, Apache 2.0
  com credito). Contador da barra e
  do botao so com selecionado
  conferido e fora da biblioteca
  (consulta do 342), botao desligado
  com zero novo, aviso so com quantos
  entraram. Textos novos nos tres
  idiomas. Manga sem selecao em lote
  na fonte, nao muda.

## INKVERSE pacote 344
- Atualizacoes sem sobrepor os lados,
  video dele de 2027-01-02 trocando
  de chip durante a atualizacao:
  cartoes de anime por cima das
  linhas de manga, tela piscando e
  progresso aparecendo e sumindo.
  AniZen conferido (Apache 2.0,
  credito): lista unica, sem
  animacao de posicao nos itens.
  Causas: animateItem nas linhas de
  manga com cartao alto de anime
  entrando depois na mesma lista e
  animacao recomecando a cada
  recarga; lista do outro lado
  voltando vazia ao trocar de chip;
  recarga gravando em pedacos;
  rodinha de puxar girando por cima
  a rodada inteira. Entrou: sem
  animacao de posicao, listas
  guardadas fora da tela nos dois
  lados, chave por lado, recarga de
  uma vez so e progresso so na
  faixa. Lista junta e contador
  sumindo ao abrir nao mudam.

## INKVERSE pacote 345
- Feed por categorias, arrastando pra
  reordenar, proximo dele de 2027-01-02
  continuando a fila registrada do AniZen
  (339). AniZen conferido (Apache 2.0,
  credito): categorias em abas com a
  Global, criar, renomear e excluir,
  mover a busca salva e reordenar
  arrastando pela alca. Aqui o Feed era
  lista unica, sem categoria e sem
  reordenar. Entrou: categoria em cada
  busca salva no mesmo JSON (vazia =
  Geral, antiga cai nela), chips Todas,
  Geral e as criadas, mover pelo menu
  com criar categoria nova no dialogo,
  renomear e excluir categoria sem
  apagar busca (voltam pra Geral) e
  arrastar pela alca com a ordem
  guardada. Textos novos nos tres
  idiomas. Manga sem Feed de buscas
  salvas, nao muda. Backup ainda nao
  leva a categoria.

## INKVERSE pacote 346
- Capa larga panorama no Feed e favoritar
  em lote na busca global, proximo dele de
  2027-01-02 continuando a fila registrada
  do AniZen (339). AniZen conferido
  (Apache 2.0, credito): botao de panorama
  no Feed com capa larga 200dp 3:2 so
  quando a imagem e larga, e selecao na
  busca global segurando no resultado, com
  adicionar em lote e categorias. Aqui o
  Feed so tinha capa em pe e a busca global
  nao tinha selecao. Entrou: botao de capa
  larga no topo do Feed, escolha guardada
  nascendo desligada; segurar na busca
  global entra na selecao entre fontes,
  tocar alterna, voltar limpa antes de
  sair, barra de baixo adiciona em lote
  com categorias reusando o adicionar da
  fonte, contador so dos novos (343).
  Textos novos nos tres idiomas. Manga
  sem Feed de buscas salvas, nao muda.

## INKVERSE pacote 347
- Player: filtros de imagem, Anime4K
  adaptativo, volume ate 200%, proporcao
  personalizada e botoes configuraveis,
  proximo dele de 2027-01-02 continuando a
  fila registrada do AniZen (339). AniZen
  conferido (Apache 2.0, credito): matiz e
  nitidez nos filtros, escala adaptativa,
  boost acima do maximo do aparelho,
  proporcoes salvas e botoes por regiao.
  Aqui ja tinha brilho, contraste,
  saturacao, gama, deband, Anime4K e
  botoes extras. Entrou: matiz e nitidez;
  adaptativo desligado por padrao com o
  modo escolhido como teto; gesto de
  volume ate 150/200% se ele escolher
  (padrao 100%); proporcao 16:9, 4:3 e
  21:9; botoes HQ e Transmitir ligaveis.
  Textos novos nos tres idiomas. MPV fica
  e nada automatico nasce ligado.

## INKVERSE pacote 348
- Downloads igual ao AniZen: gerenciador
  externo, espaco antes de baixar,
  legenda junto do episodio e pre-
  carregar o proximo, proximo dele de
  2027-01-02 continuando a fila do
  AniZen (339). AniZen conferido
  (Apache 2.0, credito): 1DM/ADM com
  app preferido e handoff sem marcar
  baixado, reserva de 200 MB, legenda
  junto e pre-carregar com modos.
  Aqui ja tinha fila completa, limite
  de espaco, exportar e legenda junto
  no interno; manga ja confere espaco
  e pre-carrega capitulo. Entrou:
  externo desligado por padrao so no
  baixar manual, HLS avisado, legenda
  nao vai junto dito na tela; reserva
  de 200 MB antes de enfileirar e
  comecar, fila aguardando sem apagar;
  legenda junto ligavel sem repetida;
  pre-carregar proximo desligado por
  padrao resolvendo servidor e
  qualidade perto do fim, sem baixar
  arquivo nem marcar assistido.
  Textos novos nos tres idiomas.

## INKVERSE pacote 349
- Erro ao instalar extensao claro, com tentar
  de novo, e compatibilidade igual a do Mihon
  dele, dos prints de 2027-01-02. A identidade
  da instalacao era so o pacote: duas copias
  da mesma extensao, de lojas diferentes,
  dividiam estado, arquivo e id, as duas
  Pendente e uma cancelando a outra. Agora e
  loja + pacote no manga e loja + pacote +
  endereco no anime. O motivo saia num toast
  cortado, com arquivo ilegivel e assinatura
  errada na mesma frase; agora o APK baixado
  e conferido nos dois lados separando cada
  causa, com nome, loja, versao, esperado e
  achado, HTTP com codigo e rede, e o erro
  aparece inteiro em dialogo com Tentar de
  novo da mesma loja e Fechar, tambem na
  recusa do instalador do Android. A lib de
  manga 1.4 voltou junto da 1.6, igual ao
  Mihon que le essas extensoes, com leitura
  robusta do metadata e do catalogo; a de
  anime segue 12 a 17, conferida tambem na
  instalacao. AniZen conferido (Apache 2.0,
  credito). Https, assinatura e confirmacao
  do Android sem afrouxar.

## INKVERSE pacote 350
- Player: reordenar os botoes por regiao,
  igual ao editor do AniZen, proximo dele
  de 2027-01-02 continuando a fila
  registrada do AniZen (339). AniZen
  conferido (Apache 2.0, credito): regioes
  com ordem guardada por regiao, arrastar
  pra reordenar, menos tira, paleta
  adiciona, botao em outra regiao apagado
  e restaurar ao padrao. Aqui as regioes
  sao as duas fileiras reais do player,
  cima e baixo, com padrao exatamente
  igual ao de antes. Editor nas
  Configuracoes do Player, no grupo de
  botoes customizados e layout. Textos
  novos nos tres idiomas.

## INKVERSE pacote 351
- Personalizacao: estilos de container
  por aba e vidro fosco nas barras,
  proximo dele de 2027-01-02
  continuando a fila registrada do
  AniZen (339). AniZen conferido
  (Apache 2.0, credito): container em
  cartao arredondado surfaceContainerLow
  contra lista simples plana, nas telas
  principais. Aqui cada aba escolhe
  Padrao, Container ou Simples em
  Aparencia -> Exibicao, com Padrao
  exatamente igual ao visual de antes;
  Container poe painel arredondado com
  borda roxo/ciano e cartao na Mais em
  qualquer layout, Simples volta pra
  lista plana. Vidro fosco desligado por
  padrao: barra de baixo e lateral do
  tablet translucidas com brilho, sem
  desfoque de fundo de verdade. Preto
  absoluto e paleta de cada layout
  continuam valendo. Textos novos nos
  tres idiomas.

## INKVERSE pacote 352
- Estatisticas de habito, exportar
  diagnostico e distribuicao de
  notas, proximo dele de 2027-01-02
  fechando a fila registrada do
  AniZen (339). AniZen conferido
  (Apache 2.0, credito): Temporal
  Patterns e Score Distribution nas
  estatisticas. Aqui habitos (periodo
  preferido, ritmo por semana em 30
  dias, destaque 24h/30d) e notas
  1 a 10 em barras nos dois lados;
  anime agregado no banco sem
  migracao, manga do historico ja
  carregado e dos trackers, nota de
  anime da nota local. Diagnostico
  exporta o relatorio em .txt e o
  relatorio sai sem chave, token,
  senha, link nem titulo da
  biblioteca. Textos novos nos tres
  idiomas. Fila do AniZen fechada.

## INKVERSE pacote 353
- Capas de anime com a fonte junto
  nas outras telas, proximo dele de
  2027-01-02, fatia registrada desde
  o 340 (grade da fonte). Biblioteca
  (grade e lista), detalhes (fundo e
  capa do cabecalho, relacionados,
  miniatura do episodio, capa
  ampliada e salvar/compartilhar),
  historico e historico unificado,
  Continuar assistindo, Atualizacoes,
  Calendario, Downloads, Migrar,
  listas da Play, Quero assistir
  depois, Sortear e widget passam
  pelo CapaFonteAnime com a fonte do
  item, reusando o buscador do 340.
  Continuar do Inicio ganhou a fonte
  do item nos dois lados (sourceId no
  UnifiedProgressEntry, sem
  migracao); manga usa o modelo de
  capa dele. Capa do AniList e icone
  de loja continuam na URL crua, que
  e o certo pra elas. Sem texto novo.

## INKVERSE pacote 354
- Arquivos MPV do usuario na pasta mpv-config
  (mpv.conf e input.conf) com a mesma validacao
  dos editores: so os dois nomes, arquivo dentro
  da pasta, teto de tamanho e texto; invalido e
  ignorado com o motivo na tela, sem quebrar o
  player nem apagar o editor. Importar valida
  antes de gravar. O mpv.conf do arquivo vale
  depois do editor; botoes do input.conf somam.
  Lua/script continuam fora por seguranca.

## INKVERSE pacote 355
- Relations no menu dos detalhes do anime:
  item Relacionados no menu de tres pontos
  abrindo folha com os mesmos grupos e capas
  da secao do fim (39), sem rolar a lista de
  episodios inteira. Abrir pelo menu busca na
  hora se ainda nao buscou; carregando e fonte
  sem relacionados sao ditos na tela, com
  Tentar de novo. Manga sem equivalente: a API
  de extensao de manga nao expoe relacionados.

## INKVERSE pacote 356
- Organizacao das configuracoes, fatia 2:
  grupos avancados do Player juntados nos
  grupos base da mesma tela (Gestos,
  Imagem e decodificador, Legendas e audio),
  mesma chave, valor e comportamento, so
  onde a opcao mora. Leitor ja estava em
  grupos nomeados, sem o que juntar.

## INKVERSE pacote 357
- Organizacao das configuracoes, fatia 3:
  textos fixos em portugues da atualizacao
  automatica de animes (Biblioteca) e da
  traducao automatica (Navegar) virando
  recurso de idioma nos tres idiomas; grupos
  do Avancado avaliados: Leitor foi pra tela
  do Leitor, Extensoes pra tela do Navegar e
  Biblioteca fica no Avancado (acao tecnica).
  Mesma chave, valor e comportamento.

## INKVERSE pacote 358
- Plano 2027, item 1: estado da atualizacao
  automatica na tela (Configuracoes ->
  Biblioteca, mangas e animes: desligada, em
  andamento, agendada com proxima hora,
  aguardando condicoes, tentativa com hora e
  numero, ultima rodada concluida/falhou) e
  retry com backoff conferido: exponencial de
  10 minutos nos dois lados e falha automatica
  de mangas tentando ate 3 vezes.

## INKVERSE pacote 359
- Plano 2027, item 2: origem e assinatura
  compreensiveis no dialogo de extensao nao
  confiavel (qual extensao, de onde veio,
  assinatura como carimbo de quem fez,
  comeco do carimbo, risco claro, ate onde
  confiar vale e botao Agora nao), sem
  afrouxar nenhuma protecao.

## INKVERSE pacote 360
- Plano 2027: auditoria de acessibilidade
  das telas principais (nome, papel e
  estado nas acoes do player e dos
  detalhes, voltar/avancar com segundos,
  avatar do Inicio nomeado com alvo de
  48dp, chips como aba, expandir grupo
  nomeado nas Atualizacoes dos dois lados
  e rotulo inativo dos detalhes legivel),
  sem mudar o visual de quem nao usa
  acessibilidade.

## INKVERSE pacote 361
- Versao propria pra Windows, fatia W0: plano
  registrado (extensao APK nao roda no Windows;
  nasce lendo o backup .tachibk, leitor e player
  proprios, fontes depois por loja cadastrada
  com regras declarativas, sem fonte embutida)
  e pasta desktop/ fora do build Android, sem
  mudar nada do app. Kotlin com Compose
  Multiplatform no desktop, fatias W0 a W7.

## INKVERSE pacote 362
- Correcao do Montar vermelho de
  2027-01-02: 23 erros de codigo em 4
  arquivos da leva recente. Habitos
  (352) usando agregado do SQL
  anulavel sem tratar o nulo; capa do
  cabecalho dos detalhes (353) anulavel
  no modelo que pede texto; combine com
  6 fluxos nas extensoes (349) perdendo
  o tipo de cada um; remember sem import
  nas Atualizacoes (344). Correcao nos
  quatro lugares, nada muda na tela e
  nenhuma funcao sai. Varredura da leva
  sem outro caso igual; lint e R8 ainda
  nao rodaram atras dos erros.

## INKVERSE pacote 363
- Extensao de anime pra atualizar aparecendo
  (print dele de 2027-01-02 10:28). A secao de
  pendentes ja existia (199), mas o catalogo
  era lido uma vez por abertura do app, a
  comparacao era so pelo nome da versao e o
  selo do Explorar contava so manga. Agora
  abrir a aba relê as lojas se a leitura esta
  velha ou falhou, a comparacao usa nome ou
  codigo da versao igual ao AniZen, pendente
  nao some pelo filtro 18+ e o selo soma
  manga + anime.

## INKVERSE pacote 364
- Crash ao selecionar na Biblioteca de Animes
  (arquivo do erro dele de 2027-01-02 10:37,
  PDF do log na 0.7.8):
  IllegalFormatConversionException em
  BibliotecaAnimesContent. O texto
  ink_selecionados_contagem estava duplicado
  nos tres idiomas, %1$s e %1$d, e Biblioteca
  e Detalhes passavam a contagem como texto.
  Agora uma definicao so pedindo numero e as
  tres telas passando numero; os outros
  quatro duplicados identicos tambem ficam
  um so.

## INKVERSE pacote 365
- Biblioteca de animes vazia igual ao manga
  (print dele de 2027-01-02 10:45): carinha,
  information_empty_library e Guia de
  introducao abrindo GETTING_STARTED_URL, a
  mesma EmptyScreen do manga. Antes era so
  um texto simples. Filtro sem resultado
  continua com o aviso e Limpar filtros.

## INKVERSE pacote 366
- Plano 2027, medicoes antes/depois: registro
  local leve (MedicoesDesempenho) do toque ate
  o video comecar, da primeira abertura de
  cada aba e da rodada de atualizacao dos
  dois lados. Primeira medicao vira o antes
  congelado; Diagnostico mostra antes, agora
  (mediana), ultima e amostras, no relatorio
  tambem, com apagar pra comecar antes novo.
  Sem rede, sem titulo, nada liga sozinho.

## INKVERSE pacote 367
- Plano 2027, validacao no aparelho: checklist
  completo em portugues simples pro celular
  principal, cobrindo a leva recente, os itens
  do plano e a matriz de estados do PDF (app
  aberto, minimizado, tela bloqueada, reinicio,
  economia de bateria, rede caindo). Doc novo
  INKVERSE-PLANO-2027-CHECKLIST-367.md. Sem
  codigo e sem NOVIDADES: quem valida e o
  aparelho dele, e o que falhar vira correcao
  numerada.

## INKVERSE pacote 368
- Referencias/Hikari, IPTV por lista
  cadastrada na Play: secao IPTV em Minhas
  listas, adicionar pelo nome e endereco
  colado (M3U), canais com nome, logo e
  grupo, busca e contagem, toque abrindo
  no player MPV. Nenhuma lista embutida,
  nada raspado de site especifico, listas
  so no aparelho, com recarregar e remover.
  Hikari GPLv3: so comportamento, codigo
  proprio; Media3 dele nao entra.
