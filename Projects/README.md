# Ignore files for whole projects

GitHub's templates each cover one language. These cover a project: its languages, the three
operating systems, and [House.gitignore](House.gitignore), which has the last word. It hides every
hidden file and note that is not named as shared, passwords and keys, and brings back folders of
source code that a template would hide, such as `src/lib/`.

| File | Made of |
| --- | --- |
| `Python.gitignore` | Python |
| `Rust.gitignore` | Rust |
| `Python-Rust.gitignore` | Python, Rust |
| `Web.gitignore` | Node, Sass |
| `Java.gitignore` | Java, Maven, Gradle |
| `C-C++.gitignore` | C, C++, CMake |

Put one in a project:

```sh
gh api -H 'Accept: application/vnd.github.raw' \
  repos/alexios-angel/gitignore/contents/Projects/Python.gitignore > .gitignore
```

Take in GitHub's changes, and build the files again:

```sh
git fetch upstream && git merge upstream/main
Projects/compose.py && Projects/test_compose.py
```

The `.gitignore` at the root of this repository is the Python one, and is built with the others.
