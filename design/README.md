# Menu designs

The backgrounds, buttons and menu templates are written by these scripts. Change
the script, not the files it writes, and run it again:

    python3 design/make_backgrounds.py [name...]   # backgrounds/*.jpg, needs rsvg-convert and ffmpeg
    python3 design/make_buttons.py                 # buttons/*.xml, buttons.lst, objects/photo.xml
    python3 design/make_templates.py               # templates/*/*.dvdt

DVDStyler shows `templates/*/<name>.png` in the template dialog and makes this
preview itself if it is missing: after changing a template, delete its `.png`,
open the dialog (File > New) for 16:9 and for 4:3, and commit the new files.

- Backgrounds are 16:9. 4:3 menus show the middle of the same picture.
- Files that projects of older versions use are in the `deprecated` folders of
  `backgrounds` and `buttons`. They are found when such a project is opened, but
  not offered any more. Don't reuse their names.
