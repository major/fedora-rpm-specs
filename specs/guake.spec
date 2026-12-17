Name:           guake
Version:        3.10.1
Release:        %autorelease
Summary:        Drop-down terminal for GNOME

License:        GPL-2.0-or-later
URL:            http://guake-project.org/
Source0:        https://github.com/guake/guake/archive/%{version}/%{name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  desktop-file-utils
BuildRequires:  gettext
BuildRequires:  glib2
BuildRequires:  gobject-introspection
BuildRequires:  make
BuildRequires:  python3-cairo
BuildRequires:  python3-dbus
BuildRequires:  python3-devel
BuildRequires:  python3-gobject
BuildRequires:  python3-pip
# Provides the pyproject wheel/install macros
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3-pyfakefs
BuildRequires:  python3-pytest
BuildRequires:  python3-pytest-mock
BuildRequires:  python3-setuptools
%if 0%{?fedora}
BuildRequires:  python3-setuptools-scm
%else
BuildRequires:  python3-setuptools_scm
%endif
BuildRequires:  python3-yaml
BuildRequires:  keybinder3
BuildRequires:  libnotify
BuildRequires:  libwnck3
BuildRequires:  vte291
# Xvfb is only available on Fedora; the test suite needs a display
%if 0%{?fedora}
BuildRequires:  xorg-x11-server-Xvfb
%endif

Requires:       python3 >= 3.8
Requires:       python3-cairo
Requires:       python3-dbus
Requires:       python3-gobject
Requires:       python3-yaml
Requires:       keybinder3
Requires:       libwnck3
Requires:       libnotify
Requires:       vte291 >= 0.42

Recommends:     libutempter

%description
Guake is a dropdown terminal made for the GNOME desktop environment. Guake's
style of window is based on an FPS game, and one of its goals is to be easy to
reach.

%prep
%autosetup

%build
# Generate guake/paths.py with the install paths (same substitutions as the
# upstream Makefile install-guake target); the wheel ships this file
# (MANIFEST.in includes guake/paths.py)
cp -f guake/paths.py.in guake/paths.py
sed -i -e 's|{{ LOCALE_DIR }}|"%{_datadir}/locale"|g' \
       -e 's|{{ IMAGE_DIR }}|"%{_datadir}/%{name}/pixmaps"|g' \
       -e 's|{{ GLADE_DIR }}|"%{_datadir}/%{name}"|g' \
       -e 's|{{ GUAKE_THEME_DIR }}|"%{_datadir}/%{name}/guake"|g' \
       -e 's|{{ SCHEMA_DIR }}|"%{_datadir}/glib-2.0/schemas"|g' \
       -e 's|{{ LOGIN_DESTOP_PATH }}|"%{_datadir}/%{name}"|g' \
       -e 's|{{ AUTOSTART_FOLDER }}|"~/.config/autostart"|g' guake/paths.py

# The tarball has no git metadata, pin the setuptools_scm version
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%pyproject_wheel

%install
%pyproject_install

# Desktop files (translated from the templates, as the upstream Makefile does)
install -d %{buildroot}%{_datadir}/applications
msgfmt --desktop --template=guake/data/guake.template.desktop \
       -d po -o %{buildroot}%{_datadir}/applications/%{name}.desktop
msgfmt --desktop --template=guake/data/guake-prefs.template.desktop \
       -d po -o %{buildroot}%{_datadir}/applications/%{name}-prefs.desktop

# App data
install -d %{buildroot}%{_datadir}/%{name}/pixmaps
install -m644 guake/data/*.glade guake/data/autostart-guake.desktop \
       %{buildroot}%{_datadir}/%{name}/
install -m644 guake/data/pixmaps/* %{buildroot}%{_datadir}/%{name}/pixmaps/
install -d %{buildroot}%{_datadir}/pixmaps
install -m644 guake/data/pixmaps/%{name}.png %{buildroot}%{_datadir}/pixmaps/

# Metainfo
install -d %{buildroot}%{_datadir}/metainfo
install -m644 guake/data/%{name}.desktop.metainfo.xml \
       %{buildroot}%{_datadir}/metainfo/

# GSettings schema
install -d %{buildroot}%{_datadir}/glib-2.0/schemas
install -m644 guake/data/org.guake.gschema.xml \
       %{buildroot}%{_datadir}/glib-2.0/schemas/
glib-compile-schemas %{buildroot}%{_datadir}/glib-2.0/schemas/
rm %{buildroot}%{_datadir}/glib-2.0/schemas/gschemas.compiled

# Translations
for f in $(find po -iname "*.po"); do
    l="${f%%.*}"
    lb=$(basename "$l")
    msgfmt "$f" -o "$l.mo"
    install -Dm644 "$l.mo" %{buildroot}%{_datadir}/locale/$lb/LC_MESSAGES/%{name}.mo
done

desktop-file-validate %{buildroot}/%{_datadir}/applications/%{name}.desktop
desktop-file-validate %{buildroot}/%{_datadir}/applications/%{name}-prefs.desktop

%find_lang %{name}

%check
# Upstream test suite (pytest + pyfakefs + pytest-mock). The tests run from
# the source tree, so use the dev-mode paths (upstream `make generate-paths`)
# and compile the gsettings schema in-tree (upstream `compile-glib-schemas-dev`).
# xvfb provides a display for the GTK widgets; no network sockets are used.
# Skipped on EPEL: xorg-x11-server-Xvfb is not available there.
%if 0%{?fedora}
make generate-paths
glib-compile-schemas --strict guake/data
xvfb-run -a python3 -m pytest guake/tests
%endif

%files -f %{name}.lang
%doc README.rst NEWS.rst
%license COPYING
%{python3_sitelib}/%{name}
%{python3_sitelib}/%{name}-%{version}.dist-info/
%{_bindir}/%{name}
%{_bindir}/%{name}-toggle
%{_datadir}/applications/%{name}-prefs.desktop
%{_datadir}/applications/%{name}.desktop
%{_datadir}/glib-2.0/schemas/org.guake.gschema.xml
%{_datadir}/metainfo/%{name}.desktop.metainfo.xml
%{_datadir}/pixmaps/%{name}.png
%{_datadir}/%{name}/

%changelog
%autochangelog
