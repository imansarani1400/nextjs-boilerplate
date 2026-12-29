# Vice City Fieldnotes

**An unofficial, local-only, spoiler-aware playthrough journal for GTA VI fans.** Keep personal goals, notes, regions, and completion status on your own device. The tool ships with no missions, map data, images, game files, or plot summaries; you create your own entries.

Rockstar Games announced GTA VI as available worldwide for PlayStation 5 and Xbox Series X|S on November 19, 2026: [official Newswire announcement](https://www.rockstargames.com/newswire/article/39akk424a9oo53). This companion is not affiliated with or endorsed by Rockstar Games. It uses no Rockstar logos, artwork, or other game assets.

## Quick start

Requires Python 3.10+. No third-party packages or network access are required.

```bash
cd vice-city-fieldnotes
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -e .
vice-notes add "Explore the coast" --category exploration --region "Player note" --note "My own reminder"
vice-notes list
```

You can also run `python -m vice_city_fieldnotes` instead of installing the command.

## Commands

```text
vice-notes add "title" [--category story|side|exploration|collection|custom] [--region TEXT] [--note TEXT] [--spoiler]
vice-notes list [--show-spoilers]
vice-notes done ENTRY_ID
vice-notes delete ENTRY_ID
vice-notes stats
vice-notes export backup.json
```

Spoiler-tagged entries are hidden by default. Use `list --show-spoilers` only when you want to reveal them. The default journal is `~/.vice-city-fieldnotes.json`; override it with `--data-file /path/to/journal.json` before the subcommand. Data stays local. On POSIX systems the journal is written with owner-only permissions where supported. Exported backups may contain spoilers, so store them carefully.

## Privacy and scope

- The app makes no network requests and does not send notes anywhere.
- It does not inspect game files, capture gameplay, or contain copyrighted maps, art, mission text, or story details.
- It is a personal organizer, not an official guide or an official Rockstar product.
- Keep spoilers and exported backups private if you want to avoid revealing story details.

## Development

```bash
python -m unittest discover -s tests -v
```
