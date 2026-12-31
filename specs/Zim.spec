Name:           Zim
Version:        0.77.2
Release:        %autorelease
Summary:        Desktop wiki & notekeeper

# Most source code is GPL-2.0-or-later
# ./zim/plugins/pageindex/generictreemodel,.py is LGPL-2.1-or-later
# Some icons are MIT
License:        GPL-2.0-or-later AND LGPL-2.1-or-later AND MIT
URL:            http://zim-wiki.org/
Source0:        http://www.zim-wiki.org/downloads/zim-%{version}.tar.gz

# enable the fs.testFunctions test, which now passes without problems.
Patch1:         Zim-enable-fs-testFunctions.patch

# see: https://github.com/zim-desktop-wiki/zim-desktop-wiki/issues/3141
Patch2:         Zim-disable-pageview-test.patch

BuildArch:      noarch

BuildRequires:  desktop-file-utils
BuildRequires:  python3-devel
BuildRequires:  python3-gobject
BuildRequires:  gtk3, python3-pyxdg
BuildRequires:  gobject-introspection 

# for tests
BuildRequires:  /usr/bin/xvfb-run
BuildRequires:  glibc-langpack-en
BuildRequires:  python3-pillow
BuildRequires:  gspell gtkspell
# this one seems not available yet: python3-pygtkspellcheck

# needed to run the vcs integration tests
BuildRequires:  git mercurial breezy
# dont add fossil yet. The testing fails for that one.

# needed to run the equationeditor plugin (for LaTeX integration) tests
#BuildRequires: texlive-latex texlive-dvipng
# this gives errors at the moment

# needed to test the diagrameditor
BuildRequires: graphviz

# needed to run the gnu_r_ploteditor tests
BuildRequires: R

# needed to run the gnuplot_ploteditor tests
BuildRequires: gnuplot

# needed to run the (music) score editor tests
BuildRequires: lilypond

# needed to run the ditaaeditor tests (for converting ASCII art)
BuildRequires: ditaa

# note: seqdiag is no longer packaged for fedora since f39
# so testing of the sequencediagrameditor plugin is not possible

Requires:       python3-gobject, gobject-introspection 
Requires:       gtk3, python3-pyxdg
Recommends:     libappindicator-gtk3

%description
Zim is a WYSIWYG text editor written in Python which aims to bring the
concept of a wiki to your desktop. Every page is saved as a text file with
wiki markup. Pages can contain links to other pages, and are saved
automatically. Creating a new page is as easy as linking to a non-existing
page. Pages are ordered in a hierarchical structure that gives it the look
and feel of an outliner. This tool is intended to keep track of TODO lists
or to serve as a personal scratch book.

%prep
%autosetup -p1 -n zim-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l zim

%find_lang zim
cat zim.lang >> %{pyproject_files}

desktop-file-validate %{buildroot}%{_datadir}/applications/org.zim_wiki.Zim.desktop

%check

# this is needed to allow the vcs/git integration test to pass
# since it executes "git commit" 
git config --global user.email "you@example.com"
git config --global user.name "Your Name"
# for some unknown reason setting these env variables does not have
# the expected effect:
#GIT_COMMITTER_NAME=test \
#GIT_COMMITTER_EMAIL=test@test.com \

LANG=en_US.UTF-8 \
xvfb-run ./test.py

%files -f %{pyproject_files}
%doc *.md contrib/
%{_mandir}/man[13]/*.[13]*
%{_bindir}/*
%{_datadir}/zim/
%{_datadir}/applications/*
%{_datadir}/mime/packages/org.zim_wiki.Zim.xml
%{_datadir}/icons/hicolor/*/apps/*
%{_datadir}/icons/hicolor/*/mimetypes/*
# No package in Fedora provides such directories
%{_datadir}/icons/ubuntu-mono-*/
%{_datadir}/metainfo/*

%changelog
%autochangelog
