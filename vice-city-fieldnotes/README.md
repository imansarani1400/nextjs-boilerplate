# Vice City Fieldnotes

**An unofficial, local-only, spoiler-aware playthrough journal for GTA VI fans.** Keep personal goals, notes, tags, priorities, progress, and play sessions on your own device. The tool ships with no missions, map data, images, game files, or plot summaries; you create your own entries.

Rockstar Games announced GTA VI as available worldwide for PlayStation 5 and Xbox Series X|S on November 19, 2026: [official Newswire announcement](https://www.rockstargames.com/newswire/article/39akk424a9oo53). This companion is not affiliated with or endorsed by Rockstar Games. It uses no Rockstar logos, artwork, or other game assets.

## Quick start

Requires Python 3.10+. No third-party packages or network access are required.

```bash
cd vice-city-fieldnotes
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -e .
vice-notes add "Explore the coast" --category exploration --priority 1 --tags coast,photo --note "My own reminder"
vice-notes list
vice-notes focus
```

You can also run `python -m vice_city_fieldnotes` instead of installing the command.

## Commands

`--data-file PATH` is a global option and goes before the command. The default file is `~/.vice-city-fieldnotes.json`.

```text
vice-notes add "title" [--category story|side|exploration|collection|custom] [--region TEXT] [--note TEXT] [--priority 1|2|3] [--tags a,b] [--spoiler]
vice-notes list [--show-spoilers] [--status planned|in-progress|done] [--category CAT] [--region TEXT] [--tag TAG] [--search TEXT] [--sort priority|recent]
vice-notes edit ID [--title TEXT] [--region TEXT] [--note TEXT] [--priority 1|2|3] [--tags a,b] [--spoiler|--no-spoiler]
vice-notes status ID planned|in-progress|done
vice-notes focus
vice-notes delete ID
vice-notes log-session --minutes N [--note TEXT] [--spoiler]
vice-notes sessions [--show-spoilers] [--limit N]
vice-notes stats
vice-notes export backup.json
vice-notes import-backup backup.json
```

Priority `1` is highest and `3` is lowest. `focus` suggests an in-progress goal first, then the highest-priority planned goal; it never reveals a spoiler-tagged entry. Spoilers are hidden from goal and session lists by default. Import merges only unseen IDs and never overwrites existing notes. Schema v1 journals migrate automatically the next time a write occurs.

## Privacy and scope

- The app makes no network requests and does not send notes anywhere.
- The journal is JSON on your device; writes are atomic and use owner-only permissions on POSIX systems where supported.
- It does not inspect game files, capture gameplay, or contain copyrighted maps, art, mission text, or story details.
- Exported backups can contain spoilers; store them carefully.
- This is a fan-made personal organizer, not an official guide or an official Rockstar product.

## Development

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the tests when this project changes.
