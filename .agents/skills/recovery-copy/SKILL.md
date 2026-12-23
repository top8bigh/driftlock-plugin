---
name: recovery-copy
description: "Keep, check or restore a local recovery copy of project files. Use before a change that could break something that works, when someone worries about losing work or asks to go back. Keeping needs the owner's yes. A recovered version goes in a new folder and never replaces working files by itself. Never upload, delete or touch Git history."
---

# Recovery copy

Follow "Going back safely" in the project's `AIPOS.md`. This page adds how to use the
`recover.py` beside it, with an installed Python 3.10+ that the person allows. Without Python,
do the same steps by hand as that section describes and say so.

- `python -I -B -S recover.py keep <project folder> <file> <file>` copies the named files into
  a new numbered folder inside the sibling folder ending in `-recovery`. With no file named it
  copies every ordinary project file. Use that only when the person asks for the whole project.
- `... verify <project folder> <point>` says INTACT or DAMAGED. Intact is about the copy only.
  Give it a `restored-` folder's name and the point the owner chose to check a recovered folder
  against its own list and that point: INTACT, DAMAGED, or UNCONFIRMED when the point is gone
  or damaged. Anything but INTACT means the recovered folder is not used.
- `... covers <project folder> <point> <file> <file>` says whether the point holds the current
  version of each file the next change will touch: COVERS or DOES NOT COVER.
- `... preview <project folder> <point>` lists, in full, how the copy differs from the project
  now, and prints a short code. The code records the project's location, the point and its saved
  contents. It does not freeze the project's current files. It changes nothing.
- `... restore <project folder> <point> <code>` puts the previewed copy in a new `restored-`
  folder inside the `-recovery` folder. A refused code means something changed: preview again
  and ask again. The code records what was shown. It is never the owner's yes.
- The tool is written never to write, replace or delete anything inside the project. It refuses
  a path containing `..`, a project inside another project or repository, and a `-recovery`
  folder that is not recorded as this project's. Never do by hand what it refused.
- A refusal and a stop partway are different. When it refuses before writing, it says nothing
  was written: say so plainly. When it stops partway, repeat what it says was, or may have been,
  created and where. Its own warning comes before any general reassurance: never say nothing
  changed when it says something may have been created.
- `... adopt <project folder>` records an existing `-recovery` folder as this project's. Run it
  only after the owner says those earlier copies belong to this project, for example after the
  project was renamed or moved. It refuses a folder that holds anything but sound recovery points.
  It looks only beside the project, for the folder named after the project folder's current name.
  After a rename or move the earlier copies are still under the old name, in the old place. The
  tool never moves or renames that folder, and neither do you without a yes. Explain it in a
  sentence, ask whether to bring that folder alongside under the new name, and only then run
  `adopt`. If more than one folder could be it, ask which. After a no, leave everything as it is.
- The tool takes no options. A file name that starts with a hyphen goes after a lone `--`.

Keep a copy only after the owner's yes. Run `verify` and then `covers` straight after `keep` and
report both results. Run `restore` only after showing the preview and getting a clear yes.
Putting a recovered file back into the project is a separate change. Follow the eight steps in
the project's rules, in their order. The first is asking the person to save and close the affected
files. `verify` on the `restored-` folder, with the point they chose, is the second, and anything
but INTACT ends the put-back there. If a safe copy of the current version cannot be kept and
verified, leave the working files alone.

- Say what was left out, and say when the copy is not the whole project. Files named by the
  project's ignore lists, and files whose contents look like a password or key, are never copied.
  That screening can miss one. Never call a copy free of private details.
- DAMAGED means do not rely on that point. STOPPED means tell the person the lines above it.
- A question about going back is only a question. Explain, and wait.
