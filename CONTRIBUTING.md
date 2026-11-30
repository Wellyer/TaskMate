# Contributing to TaskMate

Thank you for helping make TaskMate better, for students everywhere.
Every contribution is welcome: bug reports, ideas, code, documentation and translations.

## Ways to help

- **Report a bug** – use the *Bug report* template.
- **Suggest a feature** – use the *Feature request* template. Keep TaskMate simple: it is a student project that uses only the Python standard library.
- **Translate** – add a language or improve an existing one (see below).
- **Test on your computer** – run the app on Windows, macOS or Linux and tell us what you find.

## Development setup

You need Python 3.9 or newer. No packages need to be installed.

```bash
git clone https://github.com/Wellyer/TaskMate.git
cd TaskMate
python main.py                          # run the app
python -m unittest discover -s tests -v # run the tests
```

## Project rules

1. **Standard library only.** Do not add third-party packages.
2. **Keep the layers separate.**
   - `task_manager.py`: task rules, no Tkinter.
   - `storage.py`: reading and writing files, no Tkinter.
   - `main.py`: windows, buttons and events only.
   - `i18n.py`: all visible text.
3. **No text in the code that the user sees.** Put it in `i18n.py` under the same key in *every* language.
4. **Stored data stays in English keys.** For example `"priority": "High"` is saved in the file, and only the display is translated.
5. **Add tests** for any new rule, storage behaviour or translation key.
6. **Keep the code readable.** Use meaningful names and short comments that explain *why*.

## Adding or improving a translation

All text lives in the `TRANSLATIONS` dictionary in `i18n.py`.

1. Copy the whole `"en"` block and paste it as a new block with your language code, for example `"fr"`.
2. Translate each value. Keep placeholders such as `{title}`, `{count}` and `{path}` exactly as they are.
3. Add the language to `LANGUAGES`, using the language's own name, for example `"fr": "Français"`.
4. For a right-to-left language, add its code to `RIGHT_TO_LEFT_LANGUAGES` in `i18n.py`. The layout then mirrors automatically.
5. Run the tests. `test_arabic_and_english_have_same_keys` and `test_every_error_key_is_translated` check that no key is missing.

## Pull request checklist

- [ ] The tests pass: `python -m unittest discover -s tests -v`
- [ ] New or changed text is translated in every language
- [ ] The README or CHANGELOG is updated when behaviour changes
- [ ] The change is small and focused on one thing

Continuous integration runs the tests on Windows and Linux and opens the Tkinter
window on Windows. A pull request should pass all checks before it is merged.

## Code of conduct

Be kind, patient and respectful. Students of every background and level are welcome here.
